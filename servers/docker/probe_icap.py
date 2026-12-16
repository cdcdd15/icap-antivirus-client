import argparse
import re
import socket
import sys
from pathlib import Path


class ResponseTimeout(Exception):
    """The ICAP server did not send a status line within the read timeout."""


def status_code(line, protocol):
    fields = line.split()
    if (len(fields) < 2 or not fields[0].startswith(protocol)
            or not re.fullmatch(rb"[1-5][0-9]{2}", fields[1])):
        raise ValueError(f"Invalid {protocol.decode()} status line: {line!r}")
    return int(fields[1])


def read_headers(stream, status):
    lines = [status]
    while True:
        line = stream.readline()
        if line == b"\r\n":
            break
        if not line:
            raise EOFError("Incomplete header block")
        lines.append(line)
    print(b"".join(lines).decode("ascii", errors="replace"), end="")
    return lines


def read_icap_response(stream):
    try:
        status = stream.readline()
    except socket.timeout as exc:
        raise ResponseTimeout("No ICAP status within the 10-second read timeout") from exc
    return status_code(status, b"ICAP/1.0"), status


def chunk(data):
    if not data:
        return b""
    return f"{len(data):x}\r\n".encode("ascii") + data + b"\r\n"


def probe(port, service, body, preview):
    http = (
        "POST /upload HTTP/1.1\r\nHost: example.invalid\r\n"
        "Content-Type: application/octet-stream\r\n"
        f"Content-Length: {len(body)}\r\n\r\n"
    ).encode("ascii")
    endpoint = f"127.0.0.1:{port}"
    headers = [
        f"REQMOD icap://{endpoint}/{service} ICAP/1.0",
        f"Host: {endpoint}",
        "Allow: 204",
        "Connection: close",
        f"Encapsulated: req-hdr=0, req-body={len(http)}",
    ]
    if preview is not None:
        headers.append(f"Preview: {preview}")

    with socket.create_connection(("127.0.0.1", port), timeout=10) as conn:
        with conn.makefile("rb") as stream:
            conn.sendall(("\r\n".join(headers) + "\r\n\r\n").encode("ascii") + http)
            prefix = body if preview is None else body[:preview]
            complete_preview = preview is not None and len(prefix) == len(body)
            terminator = b"0; ieof\r\n\r\n" if complete_preview else b"0\r\n\r\n"
            conn.sendall(chunk(prefix) + terminator)
            code, status = read_icap_response(stream)
            response = read_headers(stream, status)
            continued = code == 100
            if continued:
                if preview is None or complete_preview:
                    raise ValueError("Unexpected 100 Continue")
                conn.sendall(chunk(body[len(prefix):]) + b"0\r\n\r\n")
                code, status = read_icap_response(stream)
                response = read_headers(stream, status)
                if code == 100:
                    raise ValueError("Repeated 100 Continue")

            http_code = None
            for line in response[1:]:
                name, separator, value = line.lower().partition(b":")
                if name != b"encapsulated" or not separator:
                    continue
                section = value.split(b",", 1)[0].strip()
                if section == b"res-hdr=0":
                    http_status = stream.readline()
                    http_code = status_code(http_status, b"HTTP/")
                    read_headers(stream, http_status)
                elif section == b"req-hdr=0":
                    read_headers(stream, stream.readline())
                break
            return code, http_code, continued


def check_previews(port, service, body):
    cases = (
        ("zero-byte", 0, True),
        ("three-byte", 3, True),
        ("exact fit", len(body), False),
        ("larger than file", len(body) + 3, False),
    )
    failed = False
    for label, size, expect_continue in cases:
        case = f"{label} preview ({size} bytes)"
        try:
            code, _, continued = probe(port, service, body, size)
            if code != 204 or continued != expect_continue:
                expected_interim = "one ICAP 100" if expect_continue else "no ICAP 100"
                actual_interim = "one ICAP 100" if continued else "no ICAP 100"
                raise ValueError(
                    f"expected ICAP 204 and {expected_interim}, got ICAP {code} and {actual_interim}"
                )
        except (ResponseTimeout, OSError, EOFError, ValueError) as exc:
            print(f"FAIL {case}: {exc}", file=sys.stderr)
            failed = True
        else:
            print(f"PASS {case}: ICAP 204" + (" after ICAP 100" if continued else ""))
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description="Probe ICAP REQMOD over loopback.")
    parser.add_argument("port", type=int)
    parser.add_argument("service")
    parser.add_argument("file", type=Path)
    parser.add_argument("preview", type=int, nargs="?", help="preview size in bytes")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--expect", choices=("clean", "eicar", "unavailable"))
    mode.add_argument("--preview-suite", action="store_true", help="check four previews of a clean file")
    args = parser.parse_args()
    if args.preview is not None and args.preview < 0:
        parser.error("preview size must be nonnegative")
    if args.preview_suite and args.preview is not None:
        parser.error("--preview-suite chooses the preview sizes")

    try:
        body = args.file.read_bytes()
        if args.preview_suite:
            if len(body) <= 3:
                parser.error("--preview-suite requires a clean file larger than 3 bytes")
            return check_previews(args.port, args.service, body)
        code, http_code, _ = probe(args.port, args.service, body, args.preview)
    except ResponseTimeout as exc:
        if args.expect == "unavailable":
            print(f"PASS unavailable: {exc}")
            return 0
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except (OSError, EOFError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if args.expect is None:
        return 0

    expected_icap, expected_http = {
        "clean": (204, None),
        "eicar": (200, 403),
        "unavailable": (500, None),
    }[args.expect]
    actual = f"ICAP {code}"
    if http_code is not None:
        actual += f" + HTTP {http_code}"
    if code == expected_icap and (expected_http is None or http_code == expected_http):
        print(f"PASS {args.expect}: {actual}")
        return 0

    expected = f"ICAP {expected_icap}"
    if expected_http is not None:
        expected += f" + HTTP {expected_http}"
    elif args.expect == "unavailable":
        expected += " or an ICAP response read timeout"
    print(f"FAIL {args.expect}: expected {expected}, got {actual}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
