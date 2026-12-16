# Docker ICAP server roadmap

Build an independent local ICAP endpoint using c-icap and ClamAV. Verify it by sending REQMOD directly to the running server over loopback. The standalone mock and the project's Java client are outside this server's build and validation path. See the [Docker implementation guide](../../09-standalone-mock-and-docker-server.md#docker-icap-server-with-clamav).

## Implementation focus by step

**Done** means the step's deliverable is in the repository. **Validated** means its check was executed successfully and the result was recorded.

| Step | Deliverable | Validation | Done | Validated |
| --- | --- | --- | :---: | :---: |
| 1. [Select the stack](stack.md) | Pin compatible c-icap, antivirus module, and ClamAV versions. Document image digests and supported CPU architectures. | Build or pull the pinned images and confirm that c-icap loads the selected scanner module. | ✅ | ✅ |
| 2. Configure Compose | Define the ICAP endpoint, private scanner, signature volume, limits, and bounded health checks. | Validate the Compose configuration and confirm that both services become healthy and only ICAP is published on host loopback. | ✅ | ✅ |
| 3. [Verify scan responses](#step-3-scan-results) | Record real server responses for benign data, a harmless antivirus test fixture, and scanner failure. | Send full-body REQMOD directly and compare ICAP responses with the c-icap and ClamAV logs. | ✅ | ✅ |
| 4. [Document reproduction and teardown](windows.md) | Document prerequisites, startup, direct probes, expected results, troubleshooting, and shutdown. | Follow the documented procedure from a clean checkout and confirm that teardown releases the port and preserves signatures. | ✅ | ✅ |

## Client and server artifacts by step

The client column tracks the tools that send ICAP requests during validation. Each cell lists what exists and the verification still due.

| Step | Client | Server |
| --- | --- | --- |
| 1. Select the stack | ✅ `c-icap-client` from the Debian package confirmed that `/avscan` advertises REQMOD. | ✅ The Dockerfile and `stack.env` pin the images and packages. Module loading and the ClamAV connection passed on ARM64. [Stack selection](stack.md) |
| 2. Configure Compose | ✅ The in-container health check uses `c-icap-client` to send OPTIONS. It passed, and Docker confirmed the host binding at `127.0.0.1:11344`. | ✅ Compose starts c-icap and ClamAV with health checks, shared spool access, and a signature volume. Both services became healthy and only ICAP had a host port binding. [compose.yaml](../../../servers/docker/compose.yaml) |
| 3. Verify scan responses | ✅ The Python REQMOD probe verified the benign, EICAR, and scanner-unavailable cases. [Direct REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) | ✅ The `/avscan` replies and scanner results are recorded. [Scan results](#step-3-scan-results) |
| 4. Document reproduction and teardown | ✅ The Windows runbook includes prerequisites, direct probe commands, expected replies, and troubleshooting. [PowerShell runbook](windows.md) | ✅ Shutdown released the port, and restart reused the signature volume. The benign probe passed again after restart. |

## Step details

1. **Select the stack.** Check compatibility between the c-icap release, its `virus_scan` service, and the `clamd_mod` backend. Confirm support for REQMOD uploads. See the [pinned stack and ARM64 validation results](stack.md) before writing verdict expectations.
2. **Configure Compose.** Place `compose.yaml`, the Dockerfile, and version-matched configuration under `servers/docker/`. Publish `127.0.0.1:11344` for `/avscan` and keep ClamAV on the private Compose network. Start ICAP after ClamAV loads its signatures and answers its readiness check. If the selected backend hands off files by path, give both containers access to the same spool path and verify permissions.
3. **Verify scan responses.** Use the [direct REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) with preview disabled. Record ICAP status, relevant headers, encapsulated HTTP status, and scanner outcome for each fixture. For the scanner-unavailable case, verify that the endpoint cannot report a clean scan.
4. **Document reproduction and teardown.** Include Windows PowerShell instructions for Docker Compose and the direct probe. Record the host platform and image versions used to validate the commands. Verify that a normal shutdown preserves the signature volume and that the endpoint can start again.

## Step 2 validation

On Docker Desktop with Linux ARM64 containers, `docker compose config --quiet` and `docker compose up -d --build --wait --wait-timeout 120` passed using `servers/docker/stack.env`. Both services became healthy. Docker reported `127.0.0.1:11344 -> 1344/tcp` for ICAP and zero host port bindings for ClamAV.

ClamAV stores signatures in a named volume. Its read-only spool mount uses the same path as the writable spool in c-icap. A file written as the c-icap service user with group-readable permissions was readable as the ClamAV service user. The ICAP antivirus service sets a 5 MiB scan limit, a 30-second ICAP timeout, and blocks on scanner errors. Step 3 validated scanner-unavailable behavior. Outcomes for uploads outside the scan limits remain unverified. [c-icap module reference](https://c-icap.sourceforge.net/c-icap-modules.conf-0.5.x.html)

Compose health checks use `clamdscan`, a shell TCP PING to ClamAV, and an ICAP OPTIONS request. Python is only used for the optional [host-side REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) that sends actual scan requests in Step 3.

## Step 3 scan results

Validated on Docker Desktop with Linux ARM64 containers on December 16, 2026. The test used the [pinned stack](stack.md), c-icap 0.5.10, ClamAV 1.4.7, and daily signature database 28213. Requests went to `icap://127.0.0.1:11344/avscan` over plain TCP using full-body REQMOD with `Allow: 204` and preview disabled.

| Scenario | ICAP reply | Encapsulated HTTP | Corroboration |
| --- | --- | --- | --- |
| Benign binary fixture with a NUL and a non-ASCII byte | `204 Unmodified`, with server and `ISTag` headers | None | c-icap recorded `REQMOD ... 204` while ClamAV was healthy. The scanner did not emit a per-file clean log with its default logging. |
| Official harmless EICAR fixture | `200 OK`, `X-Infection-Found` naming `Eicar-Test-Signature`, `X-Violations-Found: 1`, and `Encapsulated: res-hdr=0, res-body=108` | `HTTP/1.0 403 Forbidden` | c-icap recorded `REQMOD ... 200` and ClamAV logged `Eicar-Test-Signature FOUND` for the shared spool file. |
| ClamAV container stopped, c-icap still running | The probe timed out after 10 seconds. c-icap later recorded `500`. | None received | Docker confirmed the scanner container had stopped. |
| clamd process stopped, scanner container still reachable | `500 Server error` | None | A clamd PING failed and c-icap recorded `REQMOD ... 500`. |

For the tested benign upload, `204` reports an unmodified request. The positive detection used both the encapsulated `403` and the ICAP infection header. Treat ICAP `500` and a read timeout as technical failures. These results cover the tested uploads and scanner outage.

## Reproduce the checks

- [macOS and Linux](macos-linux.md)
- [Windows PowerShell](windows.md)

## Step 4 validation

On December 16, 2026, a clean temporary copy of the Docker stack files and Python probe passed the lifecycle walkthrough on macOS with Docker Engine 28.0.1, Compose v2.33.1-desktop.1, and Linux ARM64 containers. The build used the pinned c-icap 0.5.10 and ClamAV 1.4.7 stack and the local Docker image cache. Both services became healthy. The direct probes reproduced the benign ICAP `204` and the EICAR detection with encapsulated HTTP `403`. [Pinned stack](stack.md) · [Scan results](#step-3-scan-results)

Normal Compose shutdown released TCP port 11344. Restart reused the same signature volume with an identical `main.cvd` SHA-256 digest. The restarted stack returned ICAP `204` for the benign fixture. The Windows runbook has equivalent PowerShell commands. Git attributes preserve LF endings in the two Linux container scripts when checking out on Windows. The commands remain unverified on Windows. [PowerShell runbook](windows.md)
