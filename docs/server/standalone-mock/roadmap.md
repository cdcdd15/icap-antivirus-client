# Standalone Java ICAP mock server roadmap

Build an executable Java 17 server that accepts REQMOD over loopback TCP and returns scripted antivirus responses. The independent server and direct verification script can run today. Share the core after the embedded fixture in [P3.S7](../../roadmap/P3.S7-embedded-server-and-integration-tests.md) is available. See the [server guide](../../09-standalone-mock-and-docker-server.md#standalone-java-mock) for build, launch, and probe commands.

## Implementation focus by step

![Standalone mock implementation focus by step, with files, verification, development targets, and Done and Validated statuses](../../assets/svg/standalone-mock-implementation-focus.svg)

Steps 2–4 passed direct verification in source and packaged JAR modes. Step 1 remains open for shared embedded-fixture reuse.

## 1. Share the server core

- Extract the listener, independent request decoder, response writer, and scenario selection from the embedded fixture. Keep the fixture and the executable on the same core through a Maven-managed build dependency or shared-source layout.
- Keep server code independent of the production client codecs. Verify that a clean checkout can build the server and that the embedded fixture still starts on an OS-assigned port.

## 2. Implement REQMOD and scripted responses

- Validate the service path, ICAP framing, encapsulated offsets, and chunk lengths. Decode the binary body unchanged. Bound headers, uploads, and socket waits.
- Add explicit `clean`, `infected`, and `unavailable` scenarios. For clean, consume the full body before returning `204` when allowed. For infected, return ICAP `200` with encapsulated HTTP `403` and a synthetic `X-Virus-ID`. Return `503` for unavailable. Follow the [scripted verdict contract](../../roadmap/P3.S6-antivirus-scan-orchestration.md#scripted-verdict-contract).
- Support partial preview followed by `100 Continue`, complete preview with `ieof`, and an early infected final response. Verify that continuation preserves the binary body exactly and that the early response leaves the remainder unsent.

## 3. Package and manage the process

- Add a Java 17 entry point under `servers/standalone-mock/`. Package `target/icap-mock-server.jar` with an executable manifest.
- Default to `127.0.0.1:1344/avscan` and the clean scenario. Accept `--bind`, `--port`, `--service`, and `--scenario`. Support port `0` and print the allocated endpoint only after binding.
- Exit nonzero on invalid arguments or bind failure. Close listener and accepted sockets and finish workers within a bound on shutdown. Log status, scenario, and decoded byte count without logging upload contents.

## 4. Verify the standalone server directly

### Automated smoke checks

From the repository root, confirm that `java -version` and `javac -version` report JDK 17 or newer. Run the [verification script](../../../servers/standalone-mock/verify.py) with Python 3. It uses only the standard library.

```bash
python3 servers/standalone-mock/verify.py
```

The script compiles for Java 17 into a temporary directory, starts each scenario on an OS-assigned loopback port, sends REQMOD directly over TCP, and stops its child processes. A passing run exits with status 0 and prints:

```text
PASS clean
PASS infected
PASS unavailable
PASS lifecycle
```

- [x] A full-body binary upload returns ICAP `204` in the clean scenario. The server reports the expected byte count and SHA-256 digest.
- [x] The infected scenario returns ICAP `200` with encapsulated HTTP `403` and the synthetic virus marker. The unavailable scenario returns ICAP `503`.
- [x] Zero-byte and partial previews get `100 Continue` and upload the rest of the file without changing the digest. A complete preview and an early infected response both receive a final response without continuation.

To run the same checks against the packaged executable, build it with Maven and pass its path to the script:

```bash
mvn -f servers/standalone-mock/pom.xml clean package
python3 servers/standalone-mock/verify.py --jar servers/standalone-mock/target/icap-mock-server.jar
```

The smoke checks passed in both launch modes on JDK 24 with `javac --release 17`. Running on JDK 17 itself remains unverified.

### Windows PowerShell reproduction

Follow the [Windows commands](windows.md) for prerequisites, startup, direct probes, shutdown, and executable JAR verification.

### Manual server checks

Start the server directly and wait for `READY 1344`.

```text
mvn -f servers/standalone-mock/pom.xml clean package
java -jar servers/standalone-mock/target/icap-mock-server.jar --port 1344 --scenario clean
```

From another terminal, run the [direct REQMOD probe](../../09-standalone-mock-and-docker-server.md#direct-reqmod-probe) against `127.0.0.1:1344/avscan`. Compare the wire response with the scenario above. For an additional lifecycle check, try a second server on the same port, then stop the first server and start it again.

- [x] Invalid arguments and a port collision exit with an error.
- [x] Stopping the server releases the port so it can be rebound.

Shared embedded-server reuse remains follow-up work.
