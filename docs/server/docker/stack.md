# Docker ICAP stack selection

The ICAP image builds from the [pinned Dockerfile](../../../servers/docker/Dockerfile). The scanner image reference is in [stack.env](../../../servers/docker/stack.env) for the future Compose configuration.

| Component | Selected version |
| --- | --- |
| Debian base | `debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0` |
| c-icap | Debian `c-icap=1:0.5.10-6.1+b2` |
| Antivirus service and backend | Debian `libc-icap-mod-virus-scan=1:0.5.7-1` |
| ClamAV daemon | `clamav/clamav:1.4.7-debian@sha256:820a710efecbc22404406e28aea80f032d202cae1df40d3b3c95f5ca38a4b476` |

Both image indexes advertise `linux/amd64` and `linux/arm64`. Debian publishes both ICAP packages for those architectures. These are Linux container targets, including when Docker Desktop is used on Windows. [Debian packages](https://packages.debian.org/search?keywords=c-icap&suite=trixie) · [ClamAV images](https://hub.docker.com/r/clamav/clamav/tags)

Use the `virus_scan` service with `clamd_mod` for the separate scanner container. The selected module's configuration supports a remote clamd TCP endpoint. In Step 2, verify whether the backend also passes local spool paths and, if so, mount the same path in both containers with compatible permissions. [c-icap module reference](https://c-icap.sourceforge.net/c-icap-modules.conf-0.5.x.html#clamd_mod.ClamdPort)

## Step 1 validation

On Docker Desktop with `linux/arm64` containers, the pinned Debian image built successfully and Docker pulled the pinned ClamAV image. The scanner reported ClamAV 1.4.7. In a temporary private Docker network, `clamdscan --ping=25:1` returned `PONG` before c-icap started. With the scanner's resolved IPv4 address and TCP port 3310 configured, c-icap loaded `virus_scan.so` and `clamd_mod.so` and logged `Setting antivirus default engine: clamd`. An ICAP OPTIONS probe to `/avscan` returned `200 OK` with `Methods: RESPMOD, REQMOD`. The temporary containers and network were removed.

An earlier attempt returned OPTIONS successfully even though the scanner connection failed. Step 2 must check actual clamd readiness and resolve the service name at startup if needed. The package's sample `avscan` alias disables the size limit, so Step 2 must define its own bounded configuration. Full-body scanning, scanner-failure behavior, and runtime validation on `linux/amd64` remain unverified.
