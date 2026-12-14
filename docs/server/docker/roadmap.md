# Docker ICAP server roadmap

Build an independent local ICAP endpoint using c-icap and ClamAV. Verify it by sending REQMOD directly to the running server over loopback. The standalone mock and the project's Java client are outside this server's build and validation path. See the [Docker implementation guide](../../09-standalone-mock-and-docker-server.md#docker-icap-server-with-clamav).

## Implementation focus by step

**Done** means the step's deliverable is in the repository. **Validated** means its check was executed successfully and the result was recorded.

| Step | Deliverable | Validation | Done | Validated |
| --- | --- | --- | :---: | :---: |
| 1. [Select the stack](stack.md) | Pin compatible c-icap, antivirus module, and ClamAV versions. Document image digests and supported CPU architectures. | Build or pull the pinned images and confirm that c-icap loads the selected scanner module. | ✅ | ✅ |
| 2. Configure Compose | Define the ICAP endpoint, private scanner, signature volume, limits, and bounded health checks. | Validate the Compose configuration and confirm that both services become healthy and only ICAP is published on host loopback. | ⏳ | ⏳ |
| 3. Establish the scan contract | Record real server responses for benign data, a harmless antivirus test fixture, and scanner failure. | Send full-body REQMOD directly and compare ICAP responses with the c-icap and ClamAV logs. | ⏳ | ⏳ |
| 4. Document reproduction and teardown | Document prerequisites, startup, direct probes, expected results, troubleshooting, and shutdown. | Follow the documented procedure from a clean checkout and confirm that teardown releases the port and preserves signatures. | ⏳ | ⏳ |

## Step details

1. **Select the stack.** Check compatibility between the c-icap release, its `virus_scan` service, and the `clamd_mod` backend. Confirm support for REQMOD uploads. See the [pinned stack and ARM64 validation results](stack.md) before writing verdict expectations.
2. **Configure Compose.** Place `compose.yaml`, the Dockerfile, and version-matched configuration under `servers/docker/`. Publish `127.0.0.1:11344` for `/avscan` and keep ClamAV on the private Compose network. Start ICAP after ClamAV loads its signatures and answers its readiness check. If the selected backend hands off files by path, give both containers access to the same spool path and verify permissions.
3. **Establish the scan contract.** Use the [direct REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) with preview disabled. Record ICAP status, relevant headers, encapsulated HTTP status, and scanner outcome for each fixture. For the scanner-unavailable case, verify that the endpoint cannot report a clean scan.
4. **Document reproduction and teardown.** Include Windows PowerShell instructions for Docker Compose and the direct probe. Record the host platform and image versions used to validate the commands. Verify that a normal shutdown preserves the signature volume and that the endpoint can start again.
