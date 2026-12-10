# ICAP Antivirus Client — Architecture & Implementation Roadmap

The project will be organized into **three implementation parts**, with a clear separation between the core ICAP functionality, secure enterprise integration and optional Docker infrastructure.

- **Part 1 — Core ICAP client:** P1–P4, including standalone mock-server testing.
- **Part 2 — Secure and enterprise-ready client:** P5–P7, including TLS, mTLS and complete learning documentation.
- **Part 3 — Real antivirus infrastructure:** P8, optional Docker-based integration.

Part 1 and Part 2 must be executable without Docker, without a real antivirus server and, where environment permissions allow, without administrator privileges.

# 1. Architecture diagrams

## 1.1. Component and dependency architecture

The protocol, transport and antivirus business layers should remain independently testable. The introduction of TLS in Part 2 should not require changes to the ICAP protocol implementation developed in Part 1.

![Component and dependency architecture](assets/svg/01-component-architecture.svg)

Both transport implementations must be able to connect to either a compatible mock or real server. The choice of transport is independent of the choice of server.

## 1.2. ICAP request and response lifecycle

The following diagram illustrates a file scan using REQMOD with preview enabled. RESPMOD follows a similar lifecycle but uses different encapsulated HTTP content.

![ICAP request and response lifecycle](assets/svg/02-request-response-lifecycle.svg)

```mermaid
sequenceDiagram
    participant A as Application
    participant S as AntivirusScanService
    participant C as DefaultIcapClient
    participant E as RequestEncoder
    participant T as Transport
    participant V as ICAP Server

    A->>S: scan(file)
    S->>C: Execute scan
    C->>T: Open connection
    T->>V: TCP or TLS connection
    opt Capability discovery
        C->>V: OPTIONS
        V-->>C: 200 + capabilities
    end
    C->>E: Build REQMOD request
    E-->>C: Headers + encapsulated HTTP
    C->>V: REQMOD + preview content
    alt 100 Continue
        V-->>C: 100 Continue
        C->>V: Stream remaining content
        V-->>C: Final ICAP response
    else Early final response
        V-->>C: 200 / 204 / error
    end
    C->>C: Parse and validate response
    C->>T: Close connection
    C-->>S: IcapResponse or exception
    S->>S: Map antivirus verdict
    S-->>A: ScanResult or exception
```

OPTIONS may be executed separately and cached. The client must respect the server's advertised methods, preview capabilities and connection behavior.

## 1.3. Response, verdict and exception architecture

Protocol success, antivirus success and transport success are three separate concepts.

![Response, verdict and exception architecture](assets/svg/03-response-verdict-exception.svg)

*Final-response processing after any 100 Continue negotiation. Only explicitly confirmed clean content is accepted.*

The `IcapResponse` should preserve the original ICAP status, headers, encapsulated HTTP status and relevant response content. The business layer is responsible for translating these into an antivirus verdict.

## 1.4. Configuration and TLS architecture

The transport selection should be based entirely on external configuration. The protocol and business layers should not know whether the underlying connection is encrypted.

![Configuration and TLS architecture](assets/svg/04-configuration-tls.svg)

| Component | Responsibility | Part |
|---|---|---|
| `IcapClientConfig` | Endpoint and transport selection | 1 |
| `IcapConnectionFactory` | Common connection abstraction | 1 |
| `PlainSocketFactory` | TCP connections | 1 |
| `TlsConfig` | TLS-specific configuration | 2 |
| `TlsSocketFactory` | Secure socket creation | 2 |
| `SslContextFactory` | Trust and key material initialization | 2 |
| `TrustManager` | Server certificate validation | 2 |
| `KeyManager` | Client authentication for mTLS | 2 |
| `SSLContext` | TLS context | 2 |
| `SSLSocket` | TLS handshake and encrypted communication | 2 |

The final four components are standard Java security APIs, not custom cryptographic implementations.

## 1.5. Testing architecture

![Testing architecture](assets/svg/05-testing-architecture.svg)

*The default Maven lifecycle never depends on Docker. TLS tests extend the existing mock-server test suite.*

The mock server will have two execution modes: embedded in the JUnit integration tests and independently executable for manual testing.

## 1.6. Mock-server internal architecture

The mock server should be treated as an independent test-support application, not simply as a Mockito mock of `IcapClient`.

![Mock-server internal architecture](assets/svg/06-mock-server-architecture.svg)

```mermaid
flowchart TD
    A[JUnit integration test] --> B[MockIcapServer]
    A --> C[DefaultIcapClient]
    B --> D[Scenario Registry]
    B --> E[ServerSocket / SSLServerSocket]
    C <-->|Actual ICAP traffic| E
    E --> F[Independent Request Reader]
    F --> G[Scenario Dispatcher]
    D --> G
    G --> H[Mock Response Factory]
    H --> I[Response Writer]
    I --> E
    F --> J[Captured Requests]
    J --> K[Test Assertions]
    A --> K
```

| Mock-server class | Responsibility |
|---|---|
| `MockIcapServer` | Server lifecycle and socket management |
| `MockTlsIcapServer` | TLS-enabled mock endpoint |
| `MockIcapScenario` | Defines expected request and scripted behavior |
| `MockScenarioRegistry` | Registers available scenarios |
| `MockIcapRequestReader` | Independently reads incoming requests |
| `MockIcapResponseFactory` | Produces valid and invalid responses |
| `MockScenarioDispatcher` | Selects appropriate response |
| `CapturedIcapRequest` | Records incoming data for assertions |
| `MockIcapServerMain` | Allows independent manual execution |

A scenario must be able to return a specific status code, simulate malware detection, delay a response, terminate a connection, send malformed data or participate in preview negotiation.

This allows us to reproduce almost every relevant client failure without external infrastructure.

---

# 2. Implementation roadmap

Docker is an independently executable, optional final phase.

| Roadmap part | Phase | Scope |
|---|---|---|
| 1 — Core implementation | P1 | Project baseline |
| 1 — Core implementation | P2 | ICAP protocol implementation |
| 1 — Core implementation | P3 | Plain TCP antivirus client |
| 1 — Core implementation | P4 | Response codes, verdicts and exceptions |
| 2 — Secure transport and enterprise readiness | P5 | TLS and mTLS |
| 2 — Secure transport and enterprise readiness | P6 | Complete mock integration environment |
| 2 — Secure transport and enterprise readiness | P7 | Enterprise readiness |
| 2 — Secure transport and enterprise readiness | P8 | Real antivirus integration (Optional) |

## Acceptance criteria

These criteria cover the mandatory phases (P1–P7).

- [ ] Maven project compiles and packages successfully.
- [ ] OPTIONS, REQMOD and RESPMOD work against the Java mock server.
- [ ] All RFC 3507 response codes have explicit handling and tests.
- [ ] Unknown status codes and inconclusive scan results are rejected.
- [ ] All planned transport and protocol failure categories are covered by plain-TCP tests.
- [ ] Mock server can run independently from JUnit.
- [ ] mvn clean verify passes without Docker or external antivirus services.
- [ ] NONE, TLS and MTLS are selectable through configuration.
- [ ] No protocol implementation is duplicated for TLS.
- [ ] Trusted certificates and hostname verification work correctly.
- [ ] Untrusted, expired and hostname-mismatched certificates are rejected.
- [ ] mTLS rejects missing or untrusted client certificates.
- [ ] Common protocol tests pass over all supported transport modes.
- [ ] Windows-compatible certificate generation and test instructions are available.
- [ ] Complete learning and enterprise integration documentation is available.
- [ ] All mandatory tests pass without Docker.

---

# 3. Test coverage matrix

The test suite should grow incrementally rather than being implemented only during P6.

| Test category | Part 1 | Part 2 | P8 Docker |
|---|:---:|:---:|:---:|
| Request encoding | ✓ | Regression | Regression |
| Response parsing | ✓ | Regression | Regression |
| All ICAP status codes | ✓ | Regression | Subset |
| Exception mapping | ✓ | Extended | Subset |
| OPTIONS | ✓ | ✓ | ✓ |
| REQMOD | ✓ | ✓ | If supported |
| RESPMOD | ✓ | ✓ | If supported |
| Preview negotiation | ✓ | ✓ | If supported |
| Plain TCP | ✓ | ✓ | ✓ |
| TLS | — | ✓ | Planned |
| mTLS | — | ✓ | If supported |
| Certificate failures | — | ✓ | Optional |
| Simulated malware verdict | ✓ | ✓ | — |
| Real malware detection (EICAR) | — | — | ✓ |
| Binary integrity | Basic | Extended | ✓ |
| Large-file streaming | Basic | Extended | ✓ |
| Concurrent requests | — | ✓ | Optional |
| Antivirus engine unavailable | Simulated | Simulated | Actual |
| Vendor interoperability | — | — | Selected server |

Real servers may not allow deterministic reproduction of every ICAP error code. This is one of the reasons to maintain the independent Java mock server even after implementing Docker integration.

# 4. Consolidated project milestones

| Milestone | Scope | Validation and notes |
|---|---|---|
| **M1 — Core ICAP client** | P1–P4 · Plain TCP · All response codes | Java mock server · Unit and integration tests |
| **M2 — Secure ICAP client** | P5–P6 · TLS and mTLS · Certificates | Full transport regression testing |
| **M3 — Enterprise integration candidate** | P7 · Resilience · Configuration · Logging | Learning and reproduction documentation |
| **M4 — Real antivirus validation** | P8 · Docker · c-icap · ClamAV | Optional, subject to company permissions |

# 5. Open architectural decisions and assumptions

| Decision | Current proposal |
|---|---|
| ICAP library vs custom implementation | Custom Java implementation for learning and protocol control |
| Java version | Java 17 |
| Spring Boot dependency | None initially |
| Maven organization | Single module initially |
| Mock-server packaging | Test-support code with independently executable entry point |
| Scan method | REQMOD first, RESPMOD second |
| Connection management | One connection per scan initially |
| Default security policy | Fail-closed |
| Default transport | Explicitly configured |
| TLS implementation | Standard Java JSSE |
| Antivirus vendor contract | To be established |
| Docker implementation | Deferred until permission is confirmed |
