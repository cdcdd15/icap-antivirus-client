# Run and validate the standalone mock server on Windows

Use a JDK 17 or newer and Python 3 on your PATH. Maven is needed only for the JAR build. From the repository root, confirm the tools are available:

```powershell
java -version
javac -version
python --version
```

## What the self-contained smoke test covers

The [verification script](../../../servers/standalone-mock/verify.py) compiles the mock for Java 17 into a temporary directory, starts each scenario on an OS-assigned loopback port, sends REQMOD requests directly over TCP, and stops its child processes. In JAR mode it uses the supplied executable. The binary fixture is built into the script.

| Output | What the script verifies |
| --- | --- |
| `PASS clean` | Full-body upload, zero-byte preview, three-byte preview, and complete preview all end in ICAP `204`. The two partial previews receive `100 Continue`. The server reports the expected byte count and SHA-256 digest for all four uploads. |
| `PASS infected` | Full-body and early-preview requests return ICAP `200` with encapsulated HTTP `403` and the synthetic `X-Virus-ID`. The server reports the digest of just the three preview bytes for the early response. |
| `PASS unavailable` | The scripted unavailable scenario returns ICAP `503`. |
| `PASS lifecycle` | An invalid scenario and a port collision both fail to start. After shutdown, a new process can bind the released port. |

## Run the automated smoke test

```powershell
python .\servers\standalone-mock\verify.py
```

Expect `PASS clean`, `PASS infected`, `PASS unavailable`, and `PASS lifecycle`.

## Probe a running server manually

Start the source server from the repository root in one PowerShell window:

```powershell
java .\servers\standalone-mock\src\main\java\MockServer.java --bind 127.0.0.1 --port 1344 --scenario clean
```

Wait for `READY 1344`. Save the [direct REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) as `probe_icap.py` in the repository root. Open a second PowerShell window at the same location and run:

```powershell
$fixture = Join-Path (Get-Location).Path 'benign.bin'
[IO.File]::WriteAllBytes($fixture, [byte[]](97, 98, 99, 0, 120, 121, 122))
python .\probe_icap.py 1344 avscan $fixture
python .\probe_icap.py 1344 avscan $fixture 3
python .\probe_icap.py 1344 avscan $fixture 7
```

Expect a final `204` in all three exchanges and a preceding `100 Continue` only for the three-byte preview. Press Ctrl+C in the server window to stop it.

To build and validate the JAR on Windows, run:

```powershell
mvn -version
mvn -f .\servers\standalone-mock\pom.xml clean package
python .\servers\standalone-mock\verify.py --jar .\servers\standalone-mock\target\icap-mock-server.jar
```

You can launch that JAR manually with `java -jar .\servers\standalone-mock\target\icap-mock-server.jar --port 1344 --scenario clean` and repeat the same probe. These instructions have not been run on a Windows machine.
