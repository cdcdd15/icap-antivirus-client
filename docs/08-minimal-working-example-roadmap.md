# ICAP Antivirus Client — Minimal Working Example Roadmap

Build a Java 17 Maven client that sends a file to an embedded Java ICAP mock server over loopback TCP and returns the server's scripted scan result. Run the example through JUnit with `mvn clean verify`.

Step IDs follow the [revised implementation roadmap](03-revised-architecture-and-roadmap.md#4-implementation-roadmap--part-1).

## Implementation focus by step

![Roadmap steps grouped by phase, with the file type, unit-test relevance, and development target for each step](assets/svg/05-minimal-working-example-focus.svg)

**Unit tests** shows where the step configures the test lifecycle (**Run**), provides behavior suited to unit coverage (**Relevant**), or adds unit tests (**Write**). A dash indicates no direct unit-test work for that step. **ITs** are integration tests. P3.S7 adds the embedded server and the integration tests that exercise the client over TCP.

## P1 — Project baseline

- **[P1.S1 — Maven project initialization](roadmap/P1.S1-maven-project-initialization.md).** Create a single Java 17 Maven module with standard source and test directories.
- **[P1.S2 — Dependencies and test lifecycle](roadmap/P1.S2-dependencies-and-test-lifecycle.md).** Add JUnit 5. Run protocol unit tests with Maven Surefire and embedded-server integration tests with Maven Failsafe.
- **[P1.S5 — Basic external configuration](roadmap/P1.S5-basic-external-configuration.md).** Configure the ICAP host, port, service path, connect timeout, read timeout, and preview flag and size. Default to sending the full body with preview disabled. Add configuration unit tests.

## P2 — ICAP protocol implementation

Each P2 step adds its own permanent JUnit 5 unit tests using the Surefire naming convention from P1.S2. Use in-memory streams and synthetic byte fixtures. Build expected wire bytes independently of production encoders. P3.S7 covers loopback TCP and the embedded server.

- **[P2.S1 — Request and response models](roadmap/P2.S1-request-and-response-models.md).** Model the fields needed for one REQMOD file upload and its ICAP response, including status, headers, and encapsulated sections.
- **[P2.S2 — Request encoding and response parsing](roadmap/P2.S2-request-encoding-and-response-parsing.md).** Serialize the ICAP request and parse the response status, headers, and body when present.
- **[P2.S3 — HTTP encapsulation and byte offsets](roadmap/P2.S3-http-encapsulation-and-byte-offsets.md).** Encapsulate an HTTP upload request and compute the `Encapsulated` offsets from the serialized byte lengths.
- **[P2.S4 — Chunked body encoding and decoding](roadmap/P2.S4-chunked-body-encoding-and-decoding.md).** Send the binary file as ICAP chunks and decode chunked encapsulated response bodies.
- **[P2.S6 — Preview negotiation](roadmap/P2.S6-preview-negotiation.md).** When preview is enabled, send the preview and wait for the server's reply. Send the remaining bytes on `100 Continue` or finish on a final response. Mark the preview with `ieof` when it contains the entire file.

## P3 — ICAP client and basic integration

- **P3.S1 — Transport abstraction.** Define the connection interface used by the protocol client to exchange bytes.
- **[P3.S2 — Plain TCP communication](roadmap/P3.S2-plain-tcp-communication.md).** Implement the connection with a Java socket, apply connect and read timeouts, and close it after each scan.
- **[P3.S3 — REQMOD execution](roadmap/P3.S3-reqmod-execution.md).** Send the file as the body of an encapsulated HTTP upload request and read the final ICAP response. REQMOD is the single scan method for this example and follows the [project's REQMOD-first implementation order](01-icap-antivirus-client.md).
- **[P3.S6 — Antivirus scan orchestration](roadmap/P3.S6-antivirus-scan-orchestration.md).** Expose a single `Path`-based scan operation that returns a recognized clean or infected verdict. Surface file, transport, and protocol failures separately. Add unit tests for verdict mapping and failure propagation.
- **P3.S7 — Embedded Java mock server and end-to-end integration tests.** Start a Java socket server from JUnit on a dynamically assigned loopback port and close it during test teardown. Have it independently read the REQMOD upload, capture the decoded file bytes, and return a scripted response. Run the production scan entry point against it with a real temporary binary file for clean and infected outcomes. Assert that the captured bytes match the source file and exercise the configured preview continuation path. Verify that socket failures propagate as technical failures and that connections close.

## Completion criteria

- `mvn clean verify` passes with the embedded Java server started and stopped by the integration tests.
- The production client sends a real REQMOD request over loopback TCP, and the server receives the original binary file bytes.
- The scan entry point returns the expected clean and infected results for the server's scripted responses.
