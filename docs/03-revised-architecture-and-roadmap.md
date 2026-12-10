# ICAP Antivirus Client — Revised Architecture & Roadmap

## 1. Project scope

Develop a standalone Java/Maven ICAP antivirus client, with configurable secure and non-secure transport, comprehensive response handling, unit tests and reproducible integration tests.

The project has two roadmap parts and three Codex requirements priority groups.

| Component | Scope |
|---|---|
| Java | Java 17 |
| Build | Maven |
| Protocol | ICAP, RFC 3507 |
| Operations | OPTIONS, REQMOD, RESPMOD |
| Transport | Plain TCP / TLS |
| TLS trust | JVM truststore or dedicated truststore |
| Unit tests | JUnit 5 |
| Integration tests | Standalone Java ICAP mock server |
| Real antivirus integration | Optional Docker environment |
| Documentation | Architecture, configuration, implementation and reproduction steps |

**Out of scope for now:** detailed learning material and mTLS implementation. mTLS remains a possible future architectural requirement.

## 2. Detailed architecture

### 2.1. Complete system architecture

The ICAP client and ICAP server are separate components, communicating through an actual network connection. The antivirus engine is a server-side responsibility and is not part of the Java client.

![Complete system architecture](assets/svg/01-system-architecture.svg)

The client should be independent of the actual antivirus vendor. Only the endpoint configuration and antivirus verdict interpretation should depend on the selected server contract.

### 2.2. Request and response lifecycle

![Request and response lifecycle](assets/svg/02-request-response-lifecycle-prompt-03.svg)

```mermaid
sequenceDiagram
    participant A as Application
    participant C as ICAP Client
    participant S as ICAP Server
    participant V as Antivirus Engine
    A->>C: Scan file / input stream
    C->>S: Open TCP or TLS connection
    opt Capability discovery
        C->>S: OPTIONS
        S-->>C: Methods and capabilities
    end
    C->>S: REQMOD / RESPMOD + encapsulated HTTP
    alt Preview enabled
        C->>S: Preview bytes
        alt 100 Continue
            S-->>C: 100 Continue
            C->>S: Remaining content
        else Early final response
            Note over C,S: No further content transmission
        end
    else Preview disabled
        C->>S: Full chunked content
    end
    opt Further inspection required
        S->>V: Inspect available content
        V-->>S: Antivirus verdict
    end
    S-->>C: Final ICAP response
    C->>C: Validate and interpret response
    C->>S: Close connection
    C-->>A: Scan result or exception
```

OPTIONS capability discovery may be performed using a separate connection and cached according to the server's advertised capabilities.

### 2.3. Response processing and antivirus verdict

![Response processing](assets/svg/03-response-verdict.svg)

A successful ICAP exchange does not automatically mean that the file is clean. Transport success, protocol success and antivirus verdict must remain separate concepts.

Malformed responses, transport failures and incomplete scans must never result in a clean verdict.

### 2.4. Integration testing architecture

Three different test levels, with progressively more infrastructure dependencies.

![Integration testing architecture](assets/svg/04-testing-architecture.svg)

| Level | Purpose | External dependencies |
|---|---|---|
| L1 | Validate individual components | None beyond Maven dependencies |
| L2 | Validate the complete ICAP communication flow | Local Java mock server |
| L3 | Validate real antivirus inspection and interoperability | Docker or accessible real ICAP server |

L1 and L2 are mandatory. L3 is optional and independently executable.

---

## 3. Project structure

Proposed compact Maven project structure. This is the intended target structure, not an instruction to generate every file during the first implementation step.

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
│   │   ├── part-1/
│   │   │   ├── P1-project-baseline.md
│   │   │   ├── P2-icap-protocol.md
│   │   │   ├── P3-icap-client.md
│   │   │   └── P4-response-exceptions.md
│   │   └── part-2/
│   │       ├── P5-tls.md
│   │       ├── P6-integration-tests.md
│   │       ├── P7-enterprise-readiness.md
│   │       └── P8-docker.md
│   ├── architecture/
│   │   ├── assumptions.md
│   │   ├── decisions.md
│   │   └── dependencies.md
│   ├── diagrams/
│   ├── configuration/
│   └── testing/
├── src/
│   ├── main/
│   │   ├── java/.../icap/
│   │   │   ├── config/
│   │   │   │   ├── IcapClientConfig.java
│   │   │   │   └── TlsConfig.java
│   │   │   ├── client/
│   │   │   │   ├── IcapClient.java
│   │   │   │   └── DefaultIcapClient.java
│   │   │   ├── transport/
│   │   │   │   ├── IcapConnectionFactory.java
│   │   │   │   ├── PlainSocketFactory.java
│   │   │   │   ├── TlsSocketFactory.java
│   │   │   │   └── SslContextFactory.java
│   │   │   ├── protocol/
│   │   │   │   ├── IcapMethod.java
│   │   │   │   ├── IcapRequest.java
│   │   │   │   ├── IcapResponse.java
│   │   │   │   ├── IcapStatusCode.java
│   │   │   │   ├── IcapCapabilities.java
│   │   │   │   ├── IcapRequestEncoder.java
│   │   │   │   ├── IcapResponseParser.java
│   │   │   │   ├── EncapsulatedHttpMessage.java
│   │   │   │   ├── ChunkedBodyCodec.java
│   │   │   │   └── PreviewHandler.java
│   │   │   ├── scan/
│   │   │   │   ├── AntivirusScanService.java
│   │   │   │   ├── ScanResult.java
│   │   │   │   ├── ScanVerdict.java
│   │   │   │   └── ScanVerdictMapper.java
│   │   │   └── exception/
│   │   │       ├── IcapException.java
│   │   │       ├── IcapTransportException.java
│   │   │       ├── IcapProtocolException.java
│   │   │       ├── IcapResponseException.java
│   │   │       ├── IcapConfigurationException.java
│   │   │       └── IcapContentException.java
│   │   └── resources/
│   │       └── icap.properties
│   └── test/
│       ├── java/.../icap/
│       │   ├── unit/
│       │   ├── integration/
│       │   ├── mock/
│       │   └── docker/
│       └── resources/
│           ├── fixtures/
│           ├── scenarios/
│           └── certificates/
├── scripts/
│   ├── certificates/
│   └── testing/
└── docker/
    ├── compose.yml
    ├── icap/
    └── clamav/
```

TLS-specific files belong to P5 onward. The Docker directory and Docker integration tests are deferred until P8.

---

## 4. Implementation roadmap — Part 1

**Objective:** complete, functional ICAP antivirus client using plain TCP, including unit tests and mock integration tests.

### P1 — Project baseline

- P1.S1 — Maven project initialization
- P1.S2 — Dependencies and test lifecycle
- P1.S3 — Architecture and roadmap documentation
- P1.S4 — Codex implementation directives
- P1.S5 — Basic external configuration

### P2 — ICAP protocol implementation

- P2.S1 — Request and response models
- P2.S2 — Request encoding and response parsing
- P2.S3 — HTTP encapsulation and byte offsets
- P2.S4 — Chunked body encoding and decoding
- P2.S5 — OPTIONS and capability discovery
- P2.S6 — Preview negotiation
- P2.S7 — Protocol unit tests

### P3 — ICAP client and basic integration

- P3.S1 — Transport abstraction
- P3.S2 — Plain TCP communication
- P3.S3 — REQMOD execution
- P3.S4 — RESPMOD execution
- P3.S5 — Standalone mock ICAP server
- P3.S6 — Antivirus scan orchestration
- P3.S7 — Basic end-to-end integration tests

### P4 — Response codes, verdicts and exceptions

- P4.S1 — All RFC-defined response codes
- P4.S2 — Exception hierarchy and mapping
- P4.S3 — Antivirus verdict interpretation
- P4.S4 — Fail-closed acceptance policy
- P4.S5 — Mock-server negative scenarios
- P4.S6 — Complete response and exception tests

### Part 1 — Acceptance criteria

- [ ] Maven project compiles and packages.
- [ ] All three ICAP methods are implemented.
- [ ] Plain TCP communication works.
- [ ] Standalone Java mock server is available.
- [ ] All RFC-defined response codes are handled and tested.
- [ ] Protocol and transport exception scenarios are covered.
- [ ] Antivirus verdicts are correctly interpreted against the mock contract.
- [ ] Unit and integration tests pass without Docker.

---

## 5. Implementation roadmap — Part 2

**Objective:** configurable TLS, complete integration testing and enterprise readiness, followed by optional real antivirus integration.

### P5 — TLS implementation

- P5.S1 — Configurable TLS / non-TLS transport
- P5.S2 — JVM and dedicated truststore support
- P5.S3 — Secure socket communication
- P5.S4 — Certificate and hostname validation
- P5.S5 — Test certificate generation scripts
- P5.S6 — TLS unit tests

### P6 — Complete mock integration testing

- P6.S1 — Extend mock server with TLS
- P6.S2 — Reuse ICAP scenarios across transports
- P6.S3 — Negative certificate and handshake tests
- P6.S4 — Binary content and large-file scenarios
- P6.S5 — Concurrent requests and connection lifecycle
- P6.S6 — Manual test reproduction steps

### P7 — Enterprise readiness

- P7.S1 — External configuration validation
- P7.S2 — Streaming, timeouts and resource limits
- P7.S3 — Retry policy and content replayability
- P7.S4 — Structured logging and correlation IDs
- P7.S5 — Vendor integration contract
- P7.S6 — Configuration and reproduction documentation
- P7.S7 — Final regression tests

### P8 — Real antivirus integration (Optional)

- P8.S1 — Docker environment and dependency selection
- P8.S2 — ICAP server and antivirus engine configuration
- P8.S3 — Real antivirus integration tests
- P8.S4 — Secure ICAP endpoint configuration
- P8.S5 — Dedicated Maven integration profile
- P8.S6 — Complete Docker reproduction steps

### Part 2 — Acceptance criteria

- [ ] TLS and non-TLS are configurable without protocol changes.
- [ ] Server certificates and hostnames are validated.
- [ ] Invalid TLS configurations and certificates are rejected.
- [ ] No automatic downgrade from TLS to plain TCP.
- [ ] Common mock scenarios pass over both transports.
- [ ] Large-file, timeout and concurrent-request scenarios are covered.
- [ ] Certificate generation and reproduction scripts are available.
- [ ] All mandatory tests pass without Docker.
- [ ] Optional Docker integration passes if P8 is authorized and implemented.

---

## 6. Response codes and exceptions

### 6.1. ICAP response codes

| Code | Description | Handling |
|---|---|---|
| 100 | Continue | Continue content transmission during valid preview negotiation |
| 200 | OK | Parse and interpret final response |
| 204 | No adaptation required | Interpret using server contract |
| 400 | Bad request | Request exception |
| 404 | Service not found | Service exception |
| 405 | Method not allowed | Method exception |
| 408 | Request timeout | Server timeout exception |
| 500 | Internal server error | Server exception |
| 501 | Not implemented | Unsupported operation exception |
| 502 | Bad gateway | Gateway exception |
| 503 | Service unavailable | Availability exception |
| 505 | Version not supported | Version exception |
| Other | Unknown or additional status | Preserve raw status and fail safely |

All RFC-defined codes must have explicit handling and parameterized tests. Unknown and vendor-specific codes must also be handled safely.

Reference: [RFC 3507 — Internet Content Adaptation Protocol](https://www.rfc-editor.org/rfc/rfc3507).

### 6.2. Exception coverage

| Category | Scenarios | Phase |
|---|---|---|
| Configuration | Invalid host, port, service, timeout | P1–P4 |
| Connection | DNS failure, connection refused, reset, unexpected closure | P3–P4 |
| Timeout | Connection timeout, read timeout, incomplete exchange | P3–P4 |
| Protocol | Invalid headers, malformed response, unsupported version | P2–P4 |
| Encapsulation | Invalid offsets, malformed HTTP content | P2–P4 |
| Chunking | Invalid chunk length, incomplete body | P2–P4 |
| Preview | Invalid or unexpected continuation | P2–P4 |
| Response | All error codes and unknown codes | P4 |
| Content | File read failure, incomplete stream, size exceeded | P3–P7 |
| TLS | Handshake failure, expired or untrusted certificate | P5–P6 |
| TLS identity | Hostname mismatch | P5–P6 |
| TLS configuration | Missing or invalid truststore, incorrect password | P5–P6 |
| Resources | Connection exhaustion, resource limits | P7 |

Infected content is a valid antivirus result, not a technical exception.

---

## 7. Testing strategy

### 7.1. Test coverage matrix

| Scenario | Unit | Java mock IT | Docker IT |
|---|:---:|:---:|:---:|
| Request encoding | Yes | Yes | Indirect |
| Response parsing | Yes | Yes | Indirect |
| OPTIONS | Yes | Yes | Yes |
| REQMOD | Yes | Yes | If supported |
| RESPMOD | Yes | Yes | If supported |
| All ICAP response codes | Yes | Yes | Subset |
| Unknown response codes | Yes | Yes | — |
| HTTP encapsulation | Yes | Yes | Yes |
| Chunked content | Yes | Yes | Yes |
| Preview negotiation | Yes | Yes | If supported |
| Clean content | Yes | Simulated | Actual |
| Infected content | Yes | Simulated | EICAR |
| Blocked content | Yes | Simulated | If supported |
| Inconclusive verdict | Yes | Simulated | If reproducible |
| Malformed responses | Yes | Yes | — |
| Connection failure | Limited | Yes | Yes |
| Timeouts | Limited | Yes | Yes |
| Binary content integrity | Yes | Yes | Yes |
| Large-file streaming | Limited | Yes | Yes |
| Concurrent scans | Limited | Yes | Optional |
| Trusted TLS | Limited | Yes | Planned |
| Untrusted certificate | Limited | Yes | Optional |
| Expired certificate | Limited | Yes | Optional |
| Hostname mismatch | Limited | Yes | Optional |
| Antivirus engine unavailable | — | Simulated | Actual |

The Docker suite does not replace the mock integration suite. Real servers cannot necessarily reproduce all error conditions deterministically.

### 7.2. Expected Maven execution commands

Unit tests:

```bash
mvn clean test
```

All mandatory unit and mock integration tests:

```bash
mvn clean verify
```

Integration-test lifecycle while skipping unit-test execution:

```bash
mvn verify -DskipUnitTests=true
```

Optional real antivirus tests:

```bash
mvn clean verify -Pdocker-it
```

The `skipUnitTests` property and `docker-it` profile must be explicitly configured in Maven during implementation.

---

## 8. Mock ICAP server — scope and dependencies

### 8.1. When is the mock server needed?

![Mock server implementation timing](assets/svg/05-mock-server-timing.svg)

| Phase | Scope | Description |
|---|---|---|
| P1 | No mock server | Maven and configuration baseline |
| P2 | No running mock server required | Protocol unit tests using static byte fixtures |
| P3 | First mock-server implementation | Plain TCP and end-to-end communication |
| P4 | Extend mock scenarios | All response codes and negative scenarios |
| P5 | TLS implementation | Secure endpoint may be introduced for early testing |
| P6 | Complete TLS mock support | Certificate failures and transport regression |
| P7 | Advanced mock scenarios | Resilience, streaming and concurrent requests |
| P8 | Real antivirus environment | Separate from the mock server |

**P3.S5 is the first mandatory mock-server implementation step.** P2 can be completed using unit tests and protocol fixtures alone.

### 8.2. Mock-server internal architecture

The detailed internal architecture will be designed in a separate dedicated prompt.

For now, the server must be independent of the production ICAP client implementation, communicate through actual sockets, support configurable scenarios and expose received content for test assertions.

It must support embedded execution during integration tests and standalone execution for manual reproduction.

### 8.3. Summary for a future dedicated mock-server prompt

#### Future prompt — Java ICAP Mock Server

Design a standalone Java 17 ICAP mock server as test infrastructure for the icap-antivirus-client Maven project.

**Functional requirements**

- OPTIONS, REQMOD and RESPMOD.
- Plain TCP initially, configurable TLS subsequently.
- All RFC 3507 response codes.
- Configurable clean, infected, blocked and unknown verdicts.
- HTTP encapsulation, chunking and preview negotiation.
- Scripted delays, malformed responses and connection failures.
- Binary content capture and verification.
- Configurable endpoints and dynamically allocated test ports.

**Testing and execution requirements**

- Embedded JUnit integration mode.
- Independently executable standalone mode.
- Deterministic test scenarios and automatic cleanup.
- Unit tests for mock-server functionality.
- Full integration with the ICAP client test suite.
- Windows-compatible reproduction steps.
- No Docker, external antivirus engine or administrator privileges required, subject to local permissions.

**Implementation timing**

Initial implementation in P3, negative scenarios in P4, TLS extensions in P5–P6 and advanced scenarios in P7.

**Copy future prompt** (original button text):

> Design a standalone Java 17 ICAP mock server as test infrastructure for the icap-antivirus-client Maven project. Provide detailed internal architecture, compact project structure, implementation roadmap, acceptance criteria and reproduction steps. Support OPTIONS, REQMOD, RESPMOD, plain TCP initially and configurable TLS subsequently, all RFC 3507 response codes, scripted antivirus verdicts, HTTP encapsulation, chunking, preview negotiation, delays, malformed responses, connection failures and binary content capture. Support embedded JUnit and independently executable standalone modes, deterministic scenarios, dynamic test ports, automatic cleanup and Windows-compatible execution. Keep the server implementation independent of production client protocol components. No Docker or external antivirus dependencies. Introduce the server in P3, extend negative scenarios in P4, TLS in P5–P6 and advanced scenarios in P7. Include unit and client integration tests.

---

## 9. Docker integration — P8

Docker provides the real antivirus validation environment, separate from the Java mock server.

### 9.1. Proposed Docker architecture

![Docker architecture](assets/svg/06-docker-architecture.svg)

### 9.2. Docker deliverables

| Deliverable | Description |
|---|---|
| Compose configuration | ICAP server and antivirus engine |
| Server configuration | Service paths, ports, scanning rules |
| Antivirus configuration | Signature initialization and scanning limits |
| TLS configuration | Native secure endpoint or separate TLS termination |
| Health checks | Server readiness and antivirus availability |
| Maven profile | Isolated real-server integration tests |
| Reproduction documentation | Build, startup, test, troubleshoot, shutdown |

The exact Docker images, server module, versions and TLS capabilities must be validated during P8.

---

## 10. Open architectural decisions and assumptions

### 10.1. Architecture assumptions — Part 1: What is used

| ID | Assumption |
|---|---|
| A01 | Java 17 is available on the target machine. |
| A02 | Maven is available and approved for use. |
| A03 | Required dependencies can be resolved through Maven repositories. |
| A04 | ICAP 1.0, according to RFC 3507, is the protocol baseline. |
| A05 | Standard Java networking APIs are used for TCP communication. |
| A06 | Standard Java JSSE APIs are used for TLS in P5 onward. |
| A07 | TLS server certificate trust is established through the JVM or a dedicated truststore. |
| A08 | ICAP host, port, service path and transport mode are externally configurable. |
| A09 | HTTP encapsulation and chunked data transmission are supported. |
| A10 | Content is streamed rather than loaded entirely into memory. |
| A11 | ICAP response interpretation is separated from antivirus verdict interpretation. |
| A12 | Unit and integration tests use JUnit 5, Surefire and Failsafe. |
| A13 | Integration tests may open local TCP sockets on non-privileged ports. |
| A14 | A Java mock server is available for deterministic integration testing from P3. |
| A15 | The application follows a fail-closed acceptance policy. |

### 10.2. Architecture assumptions — Part 2: What is not used or required

| ID | Assumption |
|---|---|
| A16 | No Spring Boot dependency is required initially. |
| A17 | No application server or servlet container is required. |
| A18 | No database or persistent application state is required. |
| A19 | No HTTP client framework is required for ICAP communication. |
| A20 | No real antivirus engine is embedded in the Java client. |
| A21 | No real antivirus server is required for P1–P7. |
| A22 | No Docker dependency is required for P1–P7. |
| A23 | No administrator privileges should be required for mandatory phases, subject to environment restrictions. |
| A24 | No automatic downgrade from TLS to plain TCP is permitted. |
| A25 | No custom cryptographic implementation is required. |
| A26 | No client-side certificate or mTLS implementation is required for the initial scope. mTLS may become a future requirement. |
| A27 | No connection pooling is required initially. |
| A28 | No detailed learning material is required at this stage. |

### 10.3. Open architectural decisions

| ID | Decision | Current proposal |
|---|---|---|
| D01 | Custom ICAP implementation vs existing library | Custom implementation initially |
| D02 | Maven module organization | Single module initially |
| D03 | Primary antivirus scan method | REQMOD first |
| D04 | OPTIONS discovery strategy | Configurable discovery and caching |
| D05 | Preview strategy | Configurable according to server capabilities |
| D06 | Connection lifecycle | One connection per scan initially |
| D07 | Retry policy | Disabled initially |
| D08 | Timeout strategy | Configurable connection and response limits |
| D09 | Truststore strategy | JVM default or dedicated PKCS12 truststore |
| D10 | Antivirus verdict contract | Depends on selected vendor |
| D11 | Response size and file size limits | Configurable |
| D12 | Mock-server packaging | Test-support code with standalone execution |
| D13 | Docker antivirus stack | c-icap and ClamAV candidate |
| D14 | Docker execution permission | Pending company authorization |

### 10.4. External architectural dependencies

| Dependency | Required from | Purpose |
|---|---|---|
| JDK and Maven | P1 | Build and execution |
| Maven repository access | P1 | Dependency resolution |
| Local TCP socket permission | P3 | Mock integration tests |
| Test CA and server certificate | P5 | TLS integration testing |
| Enterprise ICAP endpoint | Actual deployment | Real antivirus communication |
| Enterprise CA certificates | Secure deployment | Server trust establishment |
| Vendor ICAP service contract | Actual deployment | Verdict and response interpretation |
| Docker execution permission | P8 only | Real local antivirus testing |
| Container image and signature access | P8 only | Antivirus infrastructure initialization |

---

## 11. Future Codex prompt requirements — prioritized

The original requirement numbering is preserved.

### Part 1 — Primary implementation requirements

**R1, R2, R3, R8**

| ID | Requirement |
|---|---|
| R1 | Complete Maven project structure and phased implementation roadmap |
| R2 | Production implementation and corresponding unit and integration tests |
| R3 | Standalone Java mock ICAP server without external infrastructure |
| R8 | AGENTS.md directives for incremental implementation, testing and documentation synchronization |

R8 is now part of the initial priority group and must be established during P1, before the substantive implementation begins.

![Codex workflow](assets/svg/07-codex-workflow.svg)

```mermaid
flowchart TD
    A[Read architecture and roadmap] --> B[Select one implementation step]
    B --> C[Implement bounded functionality]
    C --> D[Execute relevant tests]
    D --> E{Acceptance criteria met?}
    E -->|No| C
    E -->|Yes| F[Update project documentation]
    F --> G[Record current state]
    G --> B
```

### Part 2 — Configuration and reproduction requirements

**R4, R5, R6**

| ID | Requirement |
|---|---|
| R4 | Certificate-generation scripts for Windows PowerShell and macOS/Linux |
| R5 | Essential architecture, configuration and implementation documentation |
| R6 | Complete test reproduction instructions without administrator privileges where possible |

R5 has been reduced in scope. It no longer requires detailed learning documentation explaining every implementation component or line of code.

### Part 3 — Optional infrastructure

**R7**

| ID | Requirement |
|---|---|
| R7 | Separate optional Docker implementation phase, real antivirus integration tests and reproduction steps |

P8 must be explicitly authorized before implementation. The mandatory project lifecycle must never implicitly start Docker.

---

## 12. Consolidated implementation priorities

![Implementation priorities](assets/svg/08-implementation-priorities.svg)

**Milestone 1 — Core ICAP client**

P1–P4 · Plain TCP · All response codes  
Mandatory unit and mock integration tests

**Milestone 2 — Secure ICAP client**

P5–P6 · TLS · Truststore · Certificates  
Secure mock integration tests

**Milestone 3 — Enterprise readiness**

P7 · Configuration · Resilience · Logging  
Complete reproduction instructions

**Milestone 4 — Real antivirus integration**

P8 · Docker · Real antivirus engine  
Optional and independently executable

| Scope | Part 1 | Part 2 | Part 3 |
|---|---|---|---|
| Implementation roadmap | P1–P4 | P5–P8 | — |
| Codex requirements | R1, R2, R3, R8 | R4, R5, R6 | R7 |
| Plain TCP | Yes | Regression | Regression |
| TLS | — | Yes | Real-server validation |
| Mock server | Initial + negative scenarios | Extended | — |
| Docker | — | Optional P8 | Implementation priority |
| Detailed learning material | — | — | — |

**Decisions made in this revision:** single-module Maven structure, custom ICAP implementation, mock server introduced at P3.S5, TLS implementation beginning at P5, and Docker isolated at P8. These are proposed decisions, not validated implementation results. The enterprise vendor contract, company execution permissions and exact Docker stack remain open dependencies.
