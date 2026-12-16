# Docker ICAP server on Windows

## 1. Start the Docker containers

Open PowerShell and change to the root of your checkout. Replace the example path with your checkout path.

```powershell
Set-Location 'C:\path\to\icap-antivirus-client'
Test-Path .\servers\docker\compose.yaml
```

Expect `True` from `Test-Path`. Start Docker Desktop in Linux container mode. Install Python 3 for the direct REQMOD checks. The probe uses the Python standard library.

```powershell
docker version
docker compose version
docker info --format '{{.OSType}}/{{.Architecture}}'
python --version
```

Expect Docker to report `linux` as its container OS. If Python 3 is available through the Windows launcher, use `py -3` in place of `python`. The two [pinned image manifests](stack.md) cover Linux AMD64 and ARM64.

Use a dedicated Compose project for the walkthrough. Run these commands in the same PowerShell window:

```powershell
$composeArgs = @('-p', 'icap-scan-check', '--env-file', '.\servers\docker\stack.env', '-f', '.\servers\docker\compose.yaml')
docker compose @composeArgs config --quiet
docker compose @composeArgs up -d --build --wait --wait-timeout 180
docker compose @composeArgs ps
```

Both services should be healthy. The ICAP endpoint is `icap://127.0.0.1:11344/avscan`. Docker should show `127.0.0.1:11344->1344/tcp` for c-icap.

## 2. Run the Python scan checks

The `--expect` option prints `PASS` and exits with status 0 when the expected response matches. A mismatch or other probe failure exits with status 1. The unavailable check accepts ICAP `500` or a timeout while waiting for the ICAP status after sending the request. The verdict commands below use full-body REQMOD.

Keep the containers running and use the same PowerShell window. The probe takes a port, service name, and file path. Create a benign binary fixture and send it to the `avscan` service:

```powershell
$fixture = Join-Path (Get-Location).Path 'clean-test-file.bin'
[IO.File]::WriteAllBytes($fixture, [byte[]](97, 98, 99, 0, 255, 120, 121, 122))
python .\servers\docker\probe_icap.py 11344 avscan $fixture --expect clean
```

Expect ICAP `204 Unmodified`. Save the official harmless test file as `eicar.com.txt` at the repository root for the positive detection check. [Official EICAR fixture](https://www.eicar.org/download-anti-malware-testfile/)

```powershell
python .\servers\docker\probe_icap.py 11344 avscan .\eicar.com.txt --expect eicar
docker compose @composeArgs logs --tail 40 clamav
docker compose @composeArgs exec -T icap tail -n 20 /var/log/c-icap/access.log
docker compose @composeArgs exec -T clamav clamd --version
```

Expect ICAP `200` with `X-Infection-Found`, encapsulated HTTP `403`, and `Eicar-Test-Signature FOUND` in ClamAV's log. For a scanner outage check, stop only ClamAV and repeat the benign-file probe. Expect ICAP `500` or a read timeout. Restore both services before checking signature persistence. [Observed scan results](roadmap.md#step-3-scan-results)

```powershell
docker compose @composeArgs stop clamav
python .\servers\docker\probe_icap.py 11344 avscan $fixture --expect unavailable
docker compose @composeArgs up -d --wait --wait-timeout 180
```

### Run all four preview checks

Run this with the stack healthy and a clean fixture larger than three bytes. The suite derives the exact-fit size from the file length and uses three more bytes for the larger case.

```powershell
python .\servers\docker\probe_icap.py 11344 avscan $fixture --preview-suite
```

The `0`- and `3`-byte previews must receive `100 Continue` before the final `204`. The exact-fit and larger previews must receive `204` without continuation. The suite prints a result for each case and exits with status 1 if any case fails.

## 3. Stop the containers and verify teardown

Run ordinary shutdown in the same PowerShell window:

```powershell
docker compose @composeArgs down
docker compose @composeArgs ps -a
Test-NetConnection 127.0.0.1 -Port 11344 -InformationLevel Quiet
```

Expect no project containers in `ps -a` and `False` from the TCP check. The named signature volume persists across ordinary shutdown.

To verify signature persistence and restart, bring the stack back up, then record the volume creation time and database checksum before repeating the shutdown cycle:

```powershell
docker compose @composeArgs up -d --wait --wait-timeout 180
```

```powershell
$volume = 'icap-scan-check_signatures'
$beforeVolume = docker volume inspect --format '{{.CreatedAt}}' $volume
$beforeMain = docker compose @composeArgs exec -T clamav sha256sum /var/lib/clamav/main.cvd
docker compose @composeArgs down
Test-NetConnection 127.0.0.1 -Port 11344 -InformationLevel Quiet
docker compose @composeArgs up -d --wait --wait-timeout 180
$afterVolume = docker volume inspect --format '{{.CreatedAt}}' $volume
$afterMain = docker compose @composeArgs exec -T clamav sha256sum /var/lib/clamav/main.cvd
$beforeVolume -eq $afterVolume
$beforeMain -eq $afterMain
python .\servers\docker\probe_icap.py 11344 avscan $fixture --expect clean
docker compose @composeArgs down
```

Expect the TCP test after shutdown to return `False`, both comparisons to return `True`, and the final benign probe to return `204`. FreshClam can legitimately update the database during the run. If the hash changes while the volume creation time stays the same, check the ClamAV logs for an update. Ordinary shutdown retains the signature volume.

### Troubleshooting

| Symptom | Check |
| --- | --- |
| Docker reports a connection error or uses Windows containers | Start Docker Desktop and check its active container mode with `docker info`. |
| c-icap cannot bind port 11344 | Check which process owns it with `Get-NetTCPConnection -LocalPort 11344 -State Listen`. |
| Compose times out waiting for health | Run `docker compose @composeArgs ps` and `docker compose @composeArgs logs --tail 60 icap clamav`. Check signature loading and scanner reachability. |
| A scan gives an unexpected response | Check the ICAP headers printed by the probe, the c-icap access log, and the ClamAV log for the same scan. |

The lifecycle validation was executed on macOS with Linux ARM64 containers. The PowerShell commands remain unverified on Windows.
