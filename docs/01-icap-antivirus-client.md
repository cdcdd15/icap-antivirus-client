# ICAP Antivirus Client

The objective is to develop a standalone **Java/Maven ICAP antivirus client**, suitable for eventual integration into an enterprise Java application, with configurable TLS, explicit response handling and reproducible automated tests.

The project should be fully functional and testable **without Docker**. Docker-based integration with a real antivirus engine will be a separate, optional phase.

## 1. Technical scope

| Component | Proposed approach |
|---|---|
| Java | Java 17 |
| Build | Maven |
| Protocol | ICAP — RFC 3507 |
| Operations | OPTIONS, REQMOD, RESPMOD |
| Transport | TCP / TLS, configurable |
| TLS trust | JVM truststore or dedicated truststore |
| Client authentication | Optional mTLS |
| Antivirus server | External ICAP service |
| Unit tests | JUnit 5, Mockito where appropriate |
| Integration tests | Standalone Java ICAP mock server |
| Real antivirus tests | Optional Docker environment |
| Documentation | Markdown, diagrams, configuration and reproduction steps |

I would initially keep the client independent of Spring Boot, allowing it to be reused in both Spring and non-Spring applications.

## 2. Architecture

![Architecture](assets/svg/01-architecture.svg)

An important architectural aspect is the separation of three responsibilities:

- **Transport:** TCP connection, TLS, certificates, timeouts.
- **Protocol:** ICAP messages, encapsulated HTTP messages, chunk encoding, response codes.
- **Business:** antivirus verdict interpretation, file acceptance or rejection.

ICAP is not HTTP, despite having similar message structures. The implementation should use Java sockets rather than a conventional HTTP client.

## 3. Proposed Java classes

| Package | Class | Responsibility |
|---|---|---|
| `config` | `IcapClientConfig` | Host, port, service, timeouts |
| `config` | `TlsConfig` | TLS mode, truststore, keystore |
| `transport` | `IcapConnectionFactory` | Connection creation |
| `transport` | `PlainSocketFactory` | Non-TLS connections |
| `transport` | `TlsSocketFactory` | Secure connections |
| `transport` | `SslContextFactory` | SSLContext initialization |
| `client` | `IcapClient` | Public client interface |
| `client` | `DefaultIcapClient` | Protocol orchestration |
| `protocol` | `IcapMethod` | OPTIONS, REQMOD, RESPMOD |
| `protocol` | `IcapRequest` | Request representation |
| `protocol` | `IcapResponse` | Response representation |
| `protocol` | `IcapStatusCode` | Known ICAP response codes |
| `protocol` | `IcapCapabilities` | OPTIONS response information |
| `protocol` | `IcapRequestEncoder` | Request serialization |
| `protocol` | `IcapResponseParser` | Response deserialization |
| `protocol` | `ChunkedBodyCodec` | Chunk encoding and decoding |
| `protocol` | `EncapsulatedHttpMessage` | Embedded HTTP content |
| `protocol` | `PreviewHandler` | Preview negotiation |
| `scan` | `AntivirusScanService` | High-level scanning API |
| `scan` | `ScanResult` | Scan result and metadata |
| `scan` | `ScanVerdict` | Business-level verdict |
| `scan` | `ScanVerdictMapper` | Vendor-specific interpretation |
| `exception` | `IcapException` | Base exception |

The public API should remain simple:

```java
IcapCapabilities options();

ScanResult scan(Path file);

ScanResult scan(InputStream content, String filename);
```

## 4. ICAP response codes

The following covers the explicitly defined ICAP response codes in RFC 3507, including a fallback for other received codes.

| Code | Meaning | Client handling |
|---|---|---|
| 100 | Continue | Transmit remaining content after preview |
| 200 | OK | Parse and interpret response |
| 204 | No adaptation required | Interpret according to service contract |
| 400 | Invalid request | Request exception |
| 404 | Unknown service | Service not found exception |
| 405 | Disallowed method | Method exception |
| 408 | Server request timeout | Timeout exception |
| 500 | Internal failure | Server exception |
| 501 | Unsupported implementation | Unsupported operation exception |
| 502 | Gateway failure | Gateway exception |
| 503 | Service unavailable or overloaded | Service unavailable exception |
| 505 | Unsupported ICAP version | Version exception |
| Other | Additional or unknown code | Preserve raw code and reject ambiguous scan results |

### 4.1. Antivirus verdicts

![Antivirus verdicts](assets/svg/02-verdicts.svg)

**ICAP 200 does not necessarily mean CLEAN. ICAP 204 does not universally guarantee CLEAN either.**

The antivirus vendor may communicate its verdict through additional headers, such as `X-Virus-ID`, encapsulated HTTP status codes or response content. These rules must be isolated inside `ScanVerdictMapper`.

The default application policy should be **fail-closed**: only explicitly confirmed clean files are accepted.

## 5. Exception hierarchy

```text
IcapException
├── IcapConfigurationException
├── IcapTransportException
│   ├── IcapConnectionException
│   ├── IcapTimeoutException
│   ├── IcapConnectionClosedException
│   └── IcapTlsException
│       ├── IcapTlsHandshakeException
│       ├── IcapCertificateException
│       └── IcapHostnameMismatchException
├── IcapProtocolException
│   ├── IcapMalformedResponseException
│   ├── IcapUnsupportedVersionException
│   ├── IcapUnexpectedStatusException
│   ├── IcapInvalidChunkException
│   └── IcapInvalidEncapsulationException
├── IcapResponseException
│   ├── IcapBadRequestException
│   ├── IcapServiceNotFoundException
│   ├── IcapMethodNotAllowedException
│   ├── IcapServerTimeoutException
│   ├── IcapServerException
│   ├── IcapNotImplementedException
│   ├── IcapBadGatewayException
│   └── IcapServiceUnavailableException
└── IcapContentException
    ├── IcapFileReadException
    ├── IcapFileSizeLimitException
    └── IcapIncompleteScanException
```

An infected file is a valid antivirus result, not a technical exception.

Underlying Java exceptions should be preserved as causes, together with the original ICAP status code when available.

## 6. Configurable TLS

Three supported transport configurations:

![TLS modes](assets/svg/03-tls-modes.svg)

*Port 11344 is a commonly used secure ICAP port, not a requirement of RFC 3507. The actual port must be configurable.*

Example configuration:

```properties
icap.host=localhost
icap.port=1344
icap.service=avscan
icap.method=REQMOD

icap.connect-timeout-ms=5000
icap.read-timeout-ms=30000
icap.preview.enabled=true
icap.preview.size=1024
icap.max-file-size-bytes=104857600

icap.tls.mode=NONE
icap.tls.truststore.path=
icap.tls.truststore.password=
icap.tls.keystore.path=
icap.tls.keystore.password=
```

Supported TLS modes: `NONE`, `TLS`, `MTLS`.

TLS must include certificate-chain validation, hostname verification, TLS 1.2/1.3 and no automatic fallback to unencrypted TCP. Passwords must be supplied externally rather than committed to Git.

## 7. Unit tests

| Test class | Coverage |
|---|---|
| `IcapRequestEncoderTest` | Headers, CRLF, methods, byte offsets |
| `IcapResponseParserTest` | All response codes, malformed responses |
| `ChunkedBodyCodecTest` | Binary content, chunk boundaries, termination |
| `PreviewHandlerTest` | 100, 200, 204, `ieof`, remaining content |
| `ScanVerdictMapperTest` | Clean, infected, blocked, unknown |
| `IcapExceptionMapperTest` | Every supported error status |
| `IcapClientConfigTest` | Valid and invalid configurations |
| `SslContextFactoryTest` | Truststore and keystore loading |
| `AntivirusScanServiceTest` | Business behavior, fail-closed policy |
| `ContentValidationTest` | Empty files, size limits, read failures |

All response codes should be tested using parameterized JUnit tests.

## 8. Integration tests — without Docker

Implement an independent, scriptable Java mock ICAP server under `src/test/java`.

```text
mock/
├── MockIcapServer.java
├── MockTlsIcapServer.java
├── MockIcapScenario.java
└── MockIcapResponseFactory.java
```

The mock server should use `ServerSocket` and `SSLServerSocket`, dynamically allocated ports and configurable response scenarios. It should not reuse the production client encoder/parser, to avoid both implementations sharing the same protocol bugs.

| Integration test | Scenario |
|---|---|
| `IcapOptionsIT` | Discover server capabilities |
| `IcapReqmodIT` | Upload and scan content |
| `IcapRespmodIT` | Scan HTTP response content |
| `IcapPreviewIT` | Preview negotiation and early response |
| `IcapResponseCodesIT` | All documented response codes |
| `IcapScanVerdictIT` | All business verdicts |
| `IcapTimeoutIT` | Delayed server response |
| `IcapConnectionFailureIT` | Connection refused, DNS failure, disconnect |
| `IcapMalformedResponseIT` | Invalid protocol messages |
| `IcapTlsIT` | Trusted TLS connection |
| `IcapMtlsIT` | Mutual authentication |
| `IcapTlsFailureIT` | Expired/untrusted certificate, hostname mismatch, missing client certificate |
| `IcapLargeFileIT` | Streaming and memory consumption |
| `IcapBinaryContentIT` | Binary data integrity |
| `IcapConcurrencyIT` | Parallel scans |

The mock server should also simulate infected files using the harmless EICAR antivirus test file or scripted responses.

**Limitation:** a mock server verifies the client implementation, not the malware detection capabilities of a real antivirus engine.

## 9. Integration tests — optional Docker

This phase should be completely independent of the preceding implementation.

![Docker architecture](assets/svg/04-docker.svg)

Proposed environment:

- c-icap server with a compatible antivirus service module.
- ClamAV antivirus engine.
- Docker Compose, pinned dependencies and health checks.
- Clean, EICAR, binary, large-file and antivirus-unavailable scenarios.
- Secure ICAP endpoint, where supported, or a separately documented TLS termination component.
- Complete startup, certificate generation, execution, troubleshooting and shutdown instructions.

Docker tests must not be executed by the default Maven lifecycle.

## 10. Maven project structure

```text
icap-antivirus-client/
├── pom.xml
├── README.md
├── AGENTS.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── CURRENT-STATE.md
├── docs/
│   ├── roadmap/
│   │   ├── P1-project-baseline.md
│   │   ├── P2-icap-protocol.md
│   │   ├── P3-antivirus-client.md
│   │   ├── P4-response-exception-handling.md
│   │   ├── P5-tls-mtls.md
│   │   ├── P6-mock-integration-tests.md
│   │   ├── P7-enterprise-readiness.md
│   │   └── P8-docker-integration.md
│   ├── learning/
│   ├── diagrams/
│   ├── testing/
│   └── configuration/
├── src/
│   ├── main/
│   │   ├── java/
│   │   └── resources/
│   └── test/
│       ├── java/
│       └── resources/
├── scripts/
│   ├── certificates/
│   └── testing/
└── docker/
    ├── compose.yml
    ├── icap/
    └── clamav/
```

The `docker/` implementation is deferred until P8.

## 11. Implementation roadmap

| Phase | Scope | Docker |
|---|---|---|
| P1 | Maven baseline and documentation | No |
| P2 | ICAP protocol implementation | No |
| P3 | Plain TCP antivirus client | No |
| P4 | Response codes, verdicts and exceptions | No |
| P5 | TLS, mTLS and certificate provisioning | No |
| P6 | Full mock-server integration tests | No |
| P7 | Streaming, resilience, logging, enterprise readiness | No |
| P8 | Real antivirus integration environment | Optional |

Each phase should be divided into small, independently executable implementation steps, with acceptance criteria and corresponding tests.

## 12. Test execution strategy

The following will be the expected Maven commands once the project is implemented.

**Unit tests only:**

```bash
mvn clean test
```

**Unit and Java mock integration tests:**

```bash
mvn clean verify
```

**One integration test class:**

```bash
mvn verify -Dit.test=IcapTlsIT
```

**Docker integration tests — optional:**

```bash
docker compose -f docker/compose.yml up -d

mvn clean verify -Pdocker-it

docker compose -f docker/compose.yml down
```

Use Maven Surefire for `*Test.java` and Maven Failsafe for `*IT.java`. Real antivirus tests should have a dedicated Maven profile and naming convention.

## 13. Open architectural decisions and dependencies

Before enterprise integration, the following must be established:

| Decision | Proposed initial approach |
|---|---|
| Antivirus vendor | Vendor-neutral client, configurable verdict mapper |
| ICAP service URL | External configuration |
| REQMOD vs RESPMOD | Support both; implement REQMOD first |
| Connection management | One connection per scan initially |
| Preview support | Configurable, respect OPTIONS capabilities |
| Retry policy | Disabled initially; bounded retries for replayable content only |
| Certificate provisioning | JVM or dedicated truststore |
| Client certificate | Required only for mTLS |
| File acceptance policy | Fail-closed |
| Spring integration | Deferred, standalone Java first |
| Docker permission | Not required for P1–P7 |

## 14. Future Codex prompt requirements

The eventual Codex prompt should instruct the agent to create:

- The complete Maven project and phased implementation roadmap.
- Production Java classes and corresponding unit/integration tests.
- A standalone mock ICAP server requiring no external infrastructure.
- Certificate-generation scripts for Windows PowerShell and macOS/Linux.
- Detailed learning documentation explaining each class, protocol message, TLS flow and test scenario.
- Reproduction instructions that do not require administrator privileges for P1–P7, assuming Java and Maven are available.
- A separate optional Docker implementation phase.
- `AGENTS.md` instructions requiring incremental implementation, test execution and documentation synchronization after every step.

**Proposed milestone:** P1–P7 should deliver an enterprise-integration candidate, fully testable on the company laptop without Docker, subject to dependency access and local socket permissions.

The remaining unknown is the actual enterprise antivirus vendor and its ICAP contract. Real-server interoperability and antivirus verdict mapping cannot be fully validated until that information or an accessible server is available.
