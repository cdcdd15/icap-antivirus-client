# Run and verify the Docker ICAP server on macOS and Linux

Run these commands from the repository root. You need Docker Compose and Python 3. The [REQMOD probe](../../../servers/docker/probe_icap.py) uses the Python standard library. The recorded run used macOS with ARM64 Docker containers.

## 1. Start a dedicated stack

Use the same project name for every Compose command in this procedure.

```bash
docker compose version
python3 --version
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml config --quiet
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml up -d --build --wait --wait-timeout 180
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml ps
```

Expect both services to be healthy and ICAP to be published at `127.0.0.1:11344`.

## 2. Run the benign and EICAR probes

The `--expect` option prints `PASS` and exits with status 0 when the expected response matches. A mismatch or other probe failure exits with status 1. The unavailable check accepts ICAP `500` or a timeout while waiting for the ICAP status after sending the request. The verdict commands below use full-body REQMOD.

Create the benign binary fixture.

```bash
python3 -c "from pathlib import Path; Path('clean-test-file.bin').write_bytes(b'Hello from the ICAP smoke test\x00\xff\n')"
```

Save the official 68-byte EICAR test file as `eicar.com.txt` in the repository root. [Official EICAR fixture](https://www.eicar.org/download-anti-malware-testfile/)

```bash
python3 servers/docker/probe_icap.py 11344 avscan clean-test-file.bin --expect clean
python3 servers/docker/probe_icap.py 11344 avscan eicar.com.txt --expect eicar
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml exec -T icap tail -n 20 /var/log/c-icap/access.log
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml logs --tail 40 clamav
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml exec -T clamav clamd --version
```

Expect ICAP `204` for the benign fixture. For EICAR, expect ICAP `200`, an `X-Infection-Found` header, encapsulated HTTP `403`, and `Eicar-Test-Signature FOUND` in the ClamAV logs. Omitting the optional fourth argument keeps preview disabled.

### Run all four preview checks

Run this with the stack healthy and a clean fixture larger than three bytes. The suite derives the exact-fit size from the file length and uses three more bytes for the larger case.

```bash
python3 servers/docker/probe_icap.py 11344 avscan clean-test-file.bin --preview-suite
```

The `0`- and `3`-byte previews must receive `100 Continue` before the final `204`. The exact-fit and larger previews must receive `204` without continuation. The suite prints a result for each case and exits with status 1 if any case fails.

## 3. Verify scanner outage and stop the stack

Stop only ClamAV and repeat the benign-file probe. Expect an ICAP `500` or a read timeout. If the probe times out, allow time for the backend connection attempt to finish and inspect the c-icap access log again.

```bash
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml stop clamav
python3 servers/docker/probe_icap.py 11344 avscan clean-test-file.bin --expect unavailable
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml exec -T icap tail -n 20 /var/log/c-icap/access.log
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml down
```

Normal shutdown retains the signature volume. Remove the local fixtures when you finish.

## 4. Verify signature persistence and restart

After the outage check's normal shutdown, inspect the retained signature volume and confirm the ICAP port is closed. Restart with the same project name and repeat the benign scan.

```bash
docker volume inspect --format '{{.CreatedAt}}' icap-scan-check_signatures
python3 -c "import socket; s = socket.socket(); s.settimeout(2); assert s.connect_ex(('127.0.0.1', 11344)) != 0, 'ICAP port is still listening'"
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml up -d --wait --wait-timeout 180
docker volume inspect --format '{{.CreatedAt}}' icap-scan-check_signatures
python3 servers/docker/probe_icap.py 11344 avscan clean-test-file.bin --expect clean
docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml down
```

Expect the same volume creation time and ICAP `204` after restart. If startup fails, check `docker compose -p icap-scan-check --env-file servers/docker/stack.env -f servers/docker/compose.yaml logs icap clamav` for port binding, scanner readiness, and spool permission errors.

See the [observed scan results](roadmap.md#step-3-scan-results).
