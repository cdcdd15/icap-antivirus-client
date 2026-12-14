"""Compile the mock and verify it directly over loopback TCP."""
import argparse
import hashlib
from pathlib import Path
import socket
import subprocess
import tempfile
import time

BODY = b"abc\0\xff\r\nxyz"
SOURCE = Path(__file__).parent / "src/main/java/MockServer.java"


def chunk(data):
    return f"{len(data):x}\r\n".encode() + data + b"\r\n"


def response(stream, code):
    status = stream.readline()
    assert status.startswith(f"ICAP/1.0 {code} ".encode()), status
    return stream.read() if code != 100 else read_interim_headers(stream)


def read_interim_headers(stream):
    while True:
        line = stream.readline()
        if line == b"\r\n":
            return b""
        assert line, "Truncated interim headers"


def exchange(port, expected, preview=None, continue_upload=False):
    http = b"POST /upload HTTP/1.1\r\nHost: example.invalid\r\n\r\n"
    preview_header = f"Preview: {preview}\r\n" if preview is not None else ""
    head = (f"REQMOD icap://127.0.0.1:{port}/avscan ICAP/1.0\r\n"
            f"Host: 127.0.0.1:{port}\r\nAllow: 204\r\n{preview_header}"
            f"Encapsulated: req-hdr=0, req-body={len(http)}\r\n\r\n").encode()
    prefix = BODY if preview is None else BODY[:preview]
    end = b"0; ieof\r\n\r\n" if preview is not None and prefix == BODY else b"0\r\n\r\n"
    with socket.create_connection(("127.0.0.1", port), timeout=5) as conn:
        with conn.makefile("rb") as stream:
            conn.sendall(head + http + (chunk(prefix) if prefix else b"") + end)
            if continue_upload:
                response(stream, 100)
                conn.sendall(chunk(BODY[len(prefix):]) + b"0\r\n\r\n")
            final = response(stream, expected)
    if expected == 200:
        headers, payload = final.split(b"\r\n\r\n", 1)
        assert f"res-hdr=0, null-body={len(payload)}".encode() in headers
        assert payload.startswith(b"HTTP/1.1 403 ")
        assert b"X-Virus-ID: Synthetic.Mock\r\n" in payload


def wait_ready(log, process):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        lines = log.read_text().splitlines()
        if lines and lines[0].startswith("READY "):
            return int(lines[0].split()[1])
        if process.poll() is not None:
            break
        time.sleep(0.05)
    raise RuntimeError(f"Server did not start:\n{log.read_text()}")


def must_fail(command, *args):
    result = subprocess.run([*command, *args], capture_output=True, timeout=5)
    assert result.returncode != 0 and b"READY" not in result.stdout, result


def confirm_rebind(command, port, log):
    with log.open("wb") as output:
        with subprocess.Popen(
            [*command, "--port", str(port)], stdout=output, stderr=subprocess.STDOUT
        ) as process:
            try:
                assert wait_ready(log, process) == port
            finally:
                stop(process)


def stop(process):
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", type=Path, help="verify the packaged executable")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        if args.jar:
            command = ["java", "-jar", str(args.jar.resolve(strict=True))]
        else:
            subprocess.run(["javac", "--release", "17", "-d", work, str(SOURCE)], check=True)
            command = ["java", "-cp", work, "MockServer"]
        must_fail(command, "--scenario", "invalid")
        for scenario, code in (("clean", 204), ("infected", 200), ("unavailable", 503)):
            log = Path(work) / f"{scenario}.log"
            with log.open("wb") as output:
                with subprocess.Popen(
                    [*command, "--port", "0", "--scenario", scenario],
                    stdout=output, stderr=subprocess.STDOUT,
                ) as process:
                    try:
                        port = wait_ready(log, process)
                        if scenario == "clean":
                            must_fail(command, "--port", str(port))
                        exchange(port, code)
                        if scenario == "clean":
                            exchange(port, code, preview=0, continue_upload=True)
                            exchange(port, code, preview=3, continue_upload=True)
                            exchange(port, code, preview=len(BODY))
                        elif scenario == "infected":
                            exchange(port, code, preview=3)
                        expected = BODY[:3] if scenario == "infected" else BODY
                        digest = hashlib.sha256(expected).hexdigest()
                        expected_count = 4 if scenario == "clean" else 1
                        marker = f"RESULT {scenario} {code} bytes={len(expected)} sha256={digest}"
                        deadline = time.monotonic() + 2
                        while log.read_text().count(marker) < expected_count:
                            if time.monotonic() >= deadline:
                                raise AssertionError(log.read_text())
                            time.sleep(0.02)
                    except (AssertionError, OSError) as exc:
                        raise RuntimeError(log.read_text()) from exc
                    finally:
                        stop(process)
            print(f"PASS {scenario}")
        confirm_rebind(command, port, Path(work) / "rebind.log")
        print("PASS lifecycle")


if __name__ == "__main__":
    main()
