# ICAP Antivirus Client — Three-Layer Architecture

## 1. Introduction — Why we separate the architecture

The ICAP antivirus client involves three distinct technical domains:

- **Business layer:** What do we want to achieve?
- **Protocol layer:** How do the client and server exchange and interpret messages?
- **Transport layer:** How are these messages physically transmitted between the client and server?

We separate both the implementation plan and the associated knowledge into these three domains because each has different responsibilities, standards, dependencies, failure scenarios and testing requirements.

This separation follows the **Separation of Concerns (SoC)** and **Single Responsibility Principle (SRP)**. It reduces coupling, simplifies troubleshooting and allows individual components to evolve independently.

For example, introducing TLS should not require changing the ICAP message format or the antivirus business logic. Changing the antivirus vendor should not necessarily require changing the underlying TCP implementation.

![Three-layer architecture](assets/svg/01-three-layer-architecture.svg)

---

## 2. Business layer

**Focus: antivirus functionality**

### 2.1. Theory

The business layer represents the actual purpose of the application: submitting content for antivirus inspection and determining whether that content is acceptable.

It should operate with business concepts rather than network or protocol details.

Its responsibilities include:

- Accepting content for scanning.
- Orchestrating the scan operation.
- Interpreting antivirus-specific response information.
- Distinguishing clean, infected, blocked and inconclusive results.
- Applying the fail-closed acceptance policy.
- Exposing the result to the consumer application.

An ICAP response code of `200` represents successful protocol processing but does not necessarily indicate that the content is clean. Interpreting this distinction belongs to the business layer.

### 2.2. Where it should be implemented

```text
src/main/java/.../icap/
└── scan/
    ├── AntivirusScanService.java
    ├── ScanResult.java
    ├── ScanVerdict.java
    └── ScanVerdictMapper.java
```

| Roadmap phase | Responsibility |
|---|---|
| P3 | Scan orchestration |
| P4 | Verdict interpretation and acceptance policy |
| P7 | Enterprise integration contract |

The business layer delegates ICAP communication to the underlying client without directly manipulating sockets or protocol messages.

### 2.3. Why it is important

Different antivirus vendors may represent their scanning results differently, even when they use the same ICAP protocol.

Separating the business layer allows us to change the vendor-specific interpretation without rewriting the protocol or transport implementation.

It also provides a simple interface for the consumer application, which should not need to understand ICAP response codes, HTTP encapsulation or TLS certificates.

**Knowledge domain:** antivirus functionality, vendor contracts, business rules and content acceptance policies.

---

## 3. Protocol layer

**Focus: ICAP communication rules**

### 3.1. Theory

The protocol layer implements the communication rules defined primarily by RFC 3507.

It determines how information is represented, transmitted and interpreted as ICAP messages, independently of whether the underlying connection is encrypted.

Its responsibilities include:

- ICAP methods: OPTIONS, REQMOD and RESPMOD.
- Request and response structures.
- ICAP headers and status codes.
- HTTP message encapsulation.
- Encapsulation byte offsets.
- Chunked content encoding and decoding.
- Preview negotiation.
- Response parsing and protocol validation.
- Protocol exception handling.

![Structure of a content-bearing ICAP request](assets/svg/02-icap-request-structure.svg)

HTTP encapsulation is a message-format requirement, not a separate HTTP connection.

### 3.2. Where it should be implemented

```text
src/main/java/.../icap/
├── client/
│   ├── IcapClient.java
│   └── DefaultIcapClient.java
└── protocol/
    ├── IcapMethod.java
    ├── IcapRequest.java
    ├── IcapResponse.java
    ├── IcapStatusCode.java
    ├── IcapCapabilities.java
    ├── IcapRequestEncoder.java
    ├── IcapResponseParser.java
    ├── EncapsulatedHttpMessage.java
    ├── ChunkedBodyCodec.java
    └── PreviewHandler.java
```

| Roadmap phase | Responsibility |
|---|---|
| P2 | Core protocol implementation |
| P3 | Request–response orchestration |
| P4 | Response codes and protocol exceptions |
| P6 | Protocol integration testing |
| P8 | Real-server interoperability |

The `client/` package orchestrates the protocol exchange using the underlying transport.

### 3.3. Why it is important

Even with a perfectly functioning TCP connection, an incorrectly formatted ICAP message may be rejected by the server.

Incorrect encapsulation offsets, chunk sizes or preview handling can result in incomplete scans, invalid responses or communication failures.

Separating the protocol layer also allows most protocol functionality to be tested through unit tests using byte fixtures, without starting a server.

The same protocol implementation must work over both ICAP and ICAPS.

**Knowledge domain:** RFC 3507, message serialization, HTTP encapsulation, binary streaming, protocol state and response handling.

---

## 4. Transport layer

**Focus: network communication and security**

### 4.1. Theory

The transport layer establishes and manages the underlying connection between the client and server.

It is responsible for transmitting and receiving bytes, without interpreting their antivirus or ICAP-specific meaning.

Its responsibilities include:

- TCP connection establishment.
- Socket creation and management.
- Input and output streams.
- Connection and read timeouts.
- Connection termination and resource cleanup.
- Configurable TLS communication.
- TLS handshake and certificate validation.
- Server hostname verification.
- Network and TLS exception handling.

![ICAP and ICAPS transport stacks](assets/svg/03-transport-stacks.svg)

Technically, our project's transport layer is an abstraction covering TCP and TLS communication, rather than strictly the OSI transport layer.

### 4.2. Where it should be implemented

```text
src/main/java/.../icap/
├── transport/
│   ├── IcapConnectionFactory.java
│   ├── PlainSocketFactory.java
│   ├── TlsSocketFactory.java
│   └── SslContextFactory.java
└── config/
    ├── IcapClientConfig.java
    └── TlsConfig.java
```

| Roadmap phase | Responsibility |
|---|---|
| P3 | Plain TCP communication |
| P5 | Configurable TLS communication |
| P6 | Network and TLS integration tests |
| P7 | Timeouts, resource management and resilience |

The implementation uses standard Java networking and JSSE security APIs.

mTLS remains a future architectural assumption, not an implementation requirement.

### 4.3. Why it is important

Network communication introduces failures that are independent of ICAP and antivirus functionality.

For example, a connection refusal, expired certificate or socket timeout does not mean that a file is infected. It means that the scan could not be completed successfully.

Separating the transport layer allows us to introduce TLS without modifying the protocol implementation, and to communicate with different server instances through external configuration.

**Knowledge domain:** TCP/IP, Java sockets, TLS, X.509 certificates, truststores, JSSE and network lifecycle management.

---

## 5. Comparison of the three layers

| Responsibility | Business | Protocol | Transport |
|---|:---:|:---:|:---:|
| Antivirus scan orchestration | Yes | — | — |
| Content acceptance policy | Yes | — | — |
| Vendor verdict interpretation | Yes | — | — |
| ICAP methods | — | Yes | — |
| ICAP response codes | — | Yes | — |
| HTTP encapsulation | — | Yes | — |
| Chunk encoding | — | Yes | — |
| TCP connections | — | — | Yes |
| TLS and certificates | — | — | Yes |
| Socket timeouts | — | — | Yes |

## 6. Failure separation

Understanding which layer has failed is particularly important for enterprise troubleshooting.

| Scenario | Responsible layer |
|---|---|
| Antivirus detects infected content | Business |
| Scan verdict cannot be established | Business |
| ICAP server returns 503 | Protocol |
| Invalid encapsulation offsets | Protocol |
| Malformed ICAP response | Protocol |
| Unexpected 100 Continue | Protocol |
| Connection refused | Transport |
| Socket read timeout | Transport |
| Untrusted server certificate | Transport |
| TLS handshake failure | Transport |

All three categories must prevent content acceptance when a clean verdict cannot be established, but they must remain distinguishable for logging, troubleshooting and exception handling.

## 7. Relationship with the implementation roadmap

P1–P4 are expanded into the previously established implementation steps. P5–P8 remain at phase level.

![Primary architectural focus by phase](assets/svg/04-primary-architectural-focus.svg)

### Architectural focus summary

| Phase | Primary focus | Steps |
|---|---|---:|
| P1 | Cross-cutting project foundation | 5 |
| P2 | Protocol | 7 |
| P3 | Transport, protocol and business integration | 7 |
| P4 | Protocol and business, with cross-layer exception handling | 6 |
| P5 | Transport | — |
| P6 | All three layers | — |
| P7 | All three layers | — |
| P8 | All three layers — optional | — |

**Part 1 contains 25 implementation steps across four phases.**

All previously established implementation steps and their ordering are preserved. The architectural layer assignments represent the proposed responsibility or primary involvement of each layer, not necessarily a requirement to modify production code in every marked layer. P1, for example, establishes foundations applicable to all three layers.

We therefore have three complementary ways of organizing the project:

| Dimension | Purpose |
|---|---|
| Three architectural layers | Separation of technical responsibilities and knowledge |
| P1–P8 | Sequential implementation roadmap |
| R1–R8 | Codex requirements and deliverables |

The three-layer architecture is a logical separation within the proposed single-module Maven project. It does not imply three Maven modules or three independently deployed applications.

This structure should also be reflected in the future architecture documentation, unit tests, integration test scenarios and Codex implementation directives.


## 8. Testing strategy per architectural layer

The three-layer separation should also determine how we organize unit tests and integration tests.

| Test scope | Business | Protocol | Transport |
|---|---|---|---|
| Unit tests | Verdict interpretation, acceptance policy | Encoding, parsing, chunking, response codes | Configuration, TLS initialization |
| Mock integration tests | Simulated antivirus verdicts | Actual ICAP exchanges | Actual TCP/TLS connections |
| Docker integration tests | Actual antivirus verdicts | Real-server interoperability | Actual network communication |

Unit tests validate individual responsibilities independently. Integration tests validate the collaboration between layers through an actual client–server connection.

The optional Docker suite additionally validates interoperability with a real ICAP server and antivirus engine.

## 9. Complete execution flow across the three layers

![Complete execution flow across the three layers](assets/svg/05-complete-execution-flow.svg)

The request travels down through the three layers, while the response travels back up through them.

## 10. Cross-cutting responsibilities

Certain responsibilities affect multiple layers but do not require a separate architectural layer.

| Responsibility | Application |
|---|---|
| Configuration | Endpoint, protocol capabilities, TLS, limits |
| Exception handling | Layer-specific failures and propagation |
| Logging | Scan results, protocol exchanges, connection failures |
| Resource management | Streams, sockets, memory |
| Testing | Individual layers and their collaboration |
| Security | Encrypted communication and fail-closed policy |

These responsibilities should be implemented incrementally throughout P1–P7.

## 11. Knowledge organization

The three architectural layers provide a useful structure for organizing the project's technical knowledge, independently of the chronological implementation roadmap.

| Knowledge domain | Main reference | Nature |
|---|---|---|
| Business | Antivirus vendor contract | Application-specific |
| Protocol | RFC 3507 | Standardized |
| Transport | TCP/IP, TLS, Java networking and JSSE | Standardized |

This distinction is particularly important because the three layers have different sources of truth.

- The business layer depends on the antivirus service contract.
- The protocol layer depends primarily on the ICAP specification.
- The transport layer depends on networking and security standards.

This allows us to distinguish **standard requirements from vendor-specific requirements and our own architectural decisions**.

## 12. Consolidated project organization

| Organizational dimension | Answers the question |
|---|---|
| Business, Protocol, Transport | How is the architecture structured? |
| P1–P8 | In what order is it implemented? |
| R1–R8 | What must Codex deliver? |
| Architecture assumptions | What technologies and constraints are established? |
| Open architectural decisions | What remains to be decided? |
| External dependencies | What is required from the environment? |
| Unit, mock and Docker tests | How is the implementation validated? |

These seven dimensions should form the foundation of the eventual Codex kickoff prompt and project documentation.

The three-layer separation remains logical, within a single Maven project. No additional Maven modules, detailed learning materials or mTLS implementation are being introduced at this stage.
