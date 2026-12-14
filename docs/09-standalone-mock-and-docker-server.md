# Standalone mock and Docker ICAP servers

Use the [standalone Java mock](server/standalone-mock/roadmap.md) for deterministic scripted responses and the [Docker server](server/docker/roadmap.md) for scans through c-icap and ClamAV. Both are optional additions after the [embedded-server minimal working example](08-minimal-working-example-roadmap.md).

| Environment | Suggested local endpoint |
| --- | --- |
| Standalone Java mock | `icap://127.0.0.1:1344/avscan` |
| Docker with c-icap and ClamAV | `icap://127.0.0.1:11344/avscan` |

## Direct REQMOD probe

Save the following as `probe_icap.py`. It uses Python 3's standard library to send one ICAP request directly over loopback. The optional fourth argument enables preview and sets its size. The probe prints the ICAP headers and any encapsulated HTTP headers. Wire format reference. [RFC 3507](https://www.rfc-editor.org/rfc/rfc3507)

```python
import socket
import sys
from pathlib import Path

port, service, filename = sys.argv[1:4]
preview = int(sys.argv[4]) if len(sys.argv) > 4 else None
if preview is not None and preview < 0:
    raise SystemExit("Preview size must be nonnegative")
body = Path(filename).read_bytes()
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

def read_headers(stream):
    lines = []
    while True:
        line = stream.readline()
        if line == b"\r\n":
            break
        if not line:
            raise EOFError("Incomplete header block")
        lines.append(line)
    print(b"".join(lines).decode("ascii", errors="replace"), end="")
    return lines

def chunk(data):
    if not data:
        return b""
    return f"{len(data):x}\r\n".encode("ascii") + data + b"\r\n"

with socket.create_connection(("127.0.0.1", int(port)), timeout=10) as conn:
    with conn.makefile("rb") as stream:
        conn.sendall(("\r\n".join(headers) + "\r\n\r\n").encode("ascii") + http)
        prefix = body if preview is None else body[:preview]
        complete_preview = preview is not None and len(prefix) == len(body)
        terminator = b"0; ieof\r\n\r\n" if complete_preview else b"0\r\n\r\n"
        conn.sendall(chunk(prefix) + terminator)
        response = read_headers(stream)
        if response[0].split()[1] == b"100":
            if preview is None or complete_preview:
                raise RuntimeError("Unexpected 100 Continue")
            conn.sendall(chunk(body[len(prefix):]) + b"0\r\n\r\n")
            response = read_headers(stream)
            if response[0].split()[1] == b"100":
                raise RuntimeError("Repeated 100 Continue")
        if any(line.lower().startswith(b"encapsulated:") and
               (b"req-hdr=0" in line or b"res-hdr=0" in line)
               for line in response):
            read_headers(stream)
```

## Standalone Java mock

### Run the current standalone server

Use JDK 17 or newer. From the repository root, start the mock directly from its Java source:

```text
java servers/standalone-mock/src/main/java/MockServer.java --port 1344 --scenario clean
```

With Python 3 installed, run the automated smoke checks from a separate terminal:

```text
python3 servers/standalone-mock/verify.py
```

On Windows PowerShell, use `python .\servers\standalone-mock\verify.py`. The script compiles for Java 17 into a temporary directory, starts and stops its own mock processes on OS-assigned loopback ports, and checks scripted replies and binary content. It uses Python's standard library.

The executable JAR is also available through the independent Maven build below. Shared embedded-fixture reuse remains follow-up work.

### Build the executable

1. Extract the listener, request decoder, scripted response writer, and scenario selection from the embedded fixture in [P3.S7](roadmap/P3.S7-embedded-server-and-integration-tests.md). Keep this code independent of the production ICAP client codecs. Wire JUnit and the standalone process to the same server core.
2. Keep the executable in a separate server build under `servers/standalone-mock/`. Give it a Java 17 entry point and package it as `target/icap-mock-server.jar` with a main-class manifest. Keep the embedded tests on the default client build path. Document the shared source or artifact dependency so a clean checkout can build both modes without manual copying.
3. Accept `--bind`, `--port`, `--service`, and `--scenario`. Default to loopback, port 1344, service `avscan`, and scenario `clean`. Support port 0 for automated launches. Print the actual endpoint after binding. Exit nonzero on invalid arguments or startup failure. On shutdown, close the listener and accepted sockets and join workers within a bound.

### Implement the scripted exchange

- Read one ICAP/1.0 REQMOD per connection. Validate the service path, CRLF framing, encapsulation offsets, and chunk lengths. Decode binary bytes unchanged and bound headers, total body size, and socket waits.
- For `clean`, consume the complete upload and return `204` when the request permits it. For `infected`, return ICAP `200` with encapsulated HTTP `403` and a synthetic nonempty `X-Virus-ID`. Include the required ICAP headers and compute offsets from serialized bytes. Follow the [scripted verdict contract](roadmap/P3.S6-antivirus-scan-orchestration.md#scripted-verdict-contract).
- Support partial preview followed by `100 Continue`, complete preview terminated by `ieof`, and a scripted early infected response. Keep scenario selection explicit so identical inputs can exercise different responses. Provide bounded delay and a scripted `unavailable` scenario returning `503` for direct failure checks.
- Use synthetic binary fixtures. Assert received bytes via the shared embedded fixture or process tests. Log the scenario, status, and byte count without logging file contents. [RFC 3507](https://www.rfc-editor.org/rfc/rfc3507)

### Run and verify

From the repository root, build and launch in one terminal:

```bash
mvn -f servers/standalone-mock/pom.xml clean package
java -jar servers/standalone-mock/target/icap-mock-server.jar --bind 127.0.0.1 --port 1344 --service avscan --scenario clean
```

In another terminal, create a small binary fixture and probe the running server:

```bash
printf 'abc\000xyz' > benign.bin
python3 probe_icap.py 1344 avscan benign.bin
python3 probe_icap.py 1344 avscan benign.bin 3
python3 probe_icap.py 1344 avscan benign.bin 7
```

Expect a final `204` in the clean scenario. The second probe should print `100 Continue` before the final response. The third should receive the final response immediately because the entire seven-byte file fits the preview. Check the server's decoded byte count. Restart with the infected scenario and repeat the full-body probe. Expect ICAP `200`, encapsulated HTTP `403`, and the synthetic virus marker. Repeat with the scripted `unavailable` scenario. Verify shutdown with Ctrl+C and confirm the port can be rebound.

## Docker ICAP server with ClamAV

### Build and configure the stack

1. Add `servers/docker/compose.yaml`, a c-icap Dockerfile, and version-matched c-icap configuration. Pin the base image, compatible c-icap and c-icap-modules releases, and the official ClamAV image. Record the supported CPU architectures, exact versions, and image digests once verified. [c-icap releases](https://c-icap.sourceforge.net/download.html) · [ClamAV Docker images](https://docs.clamav.net/manual/Installing/Docker.html)
2. Configure two services, `icap` and `clamav`. Load the `virus_scan` service and its `clamd_mod` backend. Expose `/avscan` and verify that the selected service handles REQMOD uploads. Configure the backend to reach `clamd` over the private Compose network with host `clamav` and TCP port 3310. Check the selected module's file handoff. If it passes file paths to `clamd`, share the spool at the same absolute path in both containers and set permissions so `clamd` can read files created by c-icap. [c-icap module configuration reference](https://c-icap.sourceforge.net/c-icap-modules.conf-0.5.x.html)
3. Publish only ICAP on the host using `127.0.0.1:11344:1344`. Keep ClamAV private. Persist signatures in a named volume at `/var/lib/clamav` and use the image's supported FreshClam setup. Align upload, scan, and timeout limits. Check that scanner errors and skipped scans fail the server check instead of being accepted as clean. [Compose networking](https://docs.docker.com/compose/how-tos/networking/) · [ClamAV Docker configuration](https://docs.clamav.net/manual/Installing/Docker.html)
4. Give ClamAV a bounded readiness check that confirms its daemon can answer after loading signatures. Start c-icap after ClamAV is healthy. Add a bounded probe for the configured ICAP service and a scan smoke test before probing verdicts. A TCP connection alone does not demonstrate scanner readiness. [Compose startup ordering](https://docs.docker.com/compose/how-tos/startup-order/)

### Establish the real-server contract

Start with full-body REQMOD and preview disabled. Scan a benign binary fixture and an official harmless antivirus test fixture. Record the observed ICAP status, relevant headers, encapsulated HTTP status, server-side scan outcome, and engine and signature versions. Use that evidence to define the Docker test expectations. Keep the synthetic Java mock mapping scoped to the mock. Include a scanner-unavailable case and verify that it cannot produce a clean verdict.

### Run and verify

From the repository root:

```bash
docker compose -f servers/docker/compose.yaml config
docker compose -f servers/docker/compose.yaml up -d --build --wait --wait-timeout 180
python3 probe_icap.py 11344 avscan benign.bin
python3 probe_icap.py 11344 avscan /path/to/harmless-antivirus-test-fixture
docker compose -f servers/docker/compose.yaml down
```

Use the same benign binary fixture from the mock check. Compare both probe responses with the c-icap and ClamAV logs before recording the verdict contract.

If startup or a scan fails, inspect `docker compose -f servers/docker/compose.yaml ps` and `docker compose -f servers/docker/compose.yaml logs icap clamav`. Check signature readiness, service loading, scanner connectivity and spool permissions. Run teardown after failures as well. Keep the named signature volume across ordinary shutdowns.
