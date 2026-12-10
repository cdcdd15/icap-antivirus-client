# ICAP — Client–Server Communication & Testing

There are two important distinctions in this architecture:

- **Integration tests vs infrastructure:** integration tests are executable test scenarios, while mock servers and Docker containers provide the infrastructure against which those scenarios execute.
- **ICAP vs HTTP:** ICAP is an independent application-layer protocol running over TCP (optionally secured with TLS). It does not require an HTTP connection, but it can carry encapsulated HTTP messages.

## 1. Client–server communication

Regardless of the testing environment, the Java ICAP client communicates with an ICAP server using actual network sockets.

![Client–server communication](assets/svg/01-client-server.svg)

From the client's perspective, the server could be:

| Server | Location | Antivirus inspection |
|---|---|---|
| Embedded Java mock server | Same JVM | Simulated |
| Standalone Java mock server | Separate JVM, local or remote machine | Simulated |
| Docker ICAP server | Local or remote container | Actual, with an antivirus engine |
| Enterprise ICAP server | Company infrastructure | Actual |

The client uses the same communication mechanism in every case. Only the endpoint configuration and potentially the vendor-specific verdict interpretation change.

## 2. Standalone Java mock server

The mock server is a real, running Java server that accepts TCP connections and exchanges ICAP messages. However, it **simulates antivirus behavior** instead of performing actual malware detection.

It can be executed in two ways.

### 2.1. Embedded mock server

![Embedded mock server](assets/svg/02-embedded-mock.svg)

The integration test starts the server, allocates a local port, invokes the production client, verifies the result and stops the server.

Both components run inside the same JVM, potentially in different threads, but communication still occurs through real network sockets.

This is the recommended default for automated integration tests.

### 2.2. Standalone mock server

![Standalone mock server](assets/svg/03-standalone-mock.svg)

The mock server runs as a separate Java process, independently of the client and integration tests.

You could have two terminals:

**Terminal 1 — Start the mock server:**

```bash
java -jar icap-mock-server.jar
```

**Terminal 2 — Execute the client integration tests:**

```bash
mvn verify -Pexternal-mock-it
```

These are proposed execution commands that will require corresponding Maven packaging and profile configuration.

This approach is closer to enterprise deployment because the client and server have independent process lifecycles. Nevertheless, neither Docker nor a real antivirus engine is required.

The same mock server implementation should support both embedded and standalone execution.

## 3. Integration tests vs full containers/instances

An integration test is **not an alternative to a container or a running server instance**. They serve different purposes.

- **Integration test:** executes the client, sends content, receives a response and verifies the expected behavior.
- **Server instance:** provides the endpoint with which the client communicates.
- **Docker container:** provides an isolated execution environment in which a server instance can run.

### 3.1. Integration tests with a real Docker environment

![Docker integration](assets/svg/04-docker-integration.svg)

The integration tests and Java client can still run directly on your laptop. Only the server-side infrastructure needs to be containerized.

You do not need to create a Docker container for the Java client itself.

### 3.2. Comparison of execution environments

| Characteristic | Embedded mock | Standalone mock | Docker |
|---|---|---|---|
| Production client | Yes | Yes | Yes |
| JUnit integration tests | Yes | Yes | Yes |
| Actual TCP communication | Yes | Yes | Yes |
| Actual TLS communication | Supported | Supported | Depends on setup |
| Running server instance | Yes | Yes | Yes |
| Independent server process | No | Yes | Yes |
| Separate JVM | No | Yes | Not necessarily Java |
| Container isolation | No | No | Yes |
| Real ICAP server product | No | No | Yes |
| Real antivirus engine | No | No | Yes |
| Deterministic responses | Yes | Yes | Limited |
| Malformed response simulation | Yes | Yes | Difficult |
| All ICAP error codes | Testable | Testable | Difficult |
| Docker required | No | No | Yes |
| Enterprise deployment similarity | Moderate | High | Higher |

### 3.3. Why the Docker suite does not replace the mock suite

Consider the following scenarios:

| Test scenario | Mock server | Real antivirus server |
|---|---|---|
| Return ICAP 400 | Scripted | Requires triggering an invalid request |
| Return ICAP 503 | Scripted | Requires triggering service unavailability |
| Delay response by 10 seconds | Scripted | Difficult to control |
| Send malformed headers | Scripted | Normally not possible |
| Disconnect halfway through a response | Scripted | Requires failure injection |
| Return an infected verdict | Simulated | Actual antivirus inspection |
| Detect the EICAR test file | Simulated only | Actual detection |
| Validate vendor compatibility | Limited | Actual interoperability |

The mock server is better for **controllable, repeatable testing of client behavior**.

The Docker environment is better for **validating interoperability with a real ICAP implementation and antivirus engine**.

Both are integration testing environments.

---

## 4. ICAP vs HTTP — is this an HTTP-free connection?

**Yes at the communication level, but not entirely at the message-format level.**

[RFC 3507, section 4.1](https://www.rfc-editor.org/rfc/rfc3507#section-4.1), explicitly states:

> ICAP is not HTTP, nor is it an application protocol that runs over HTTP.

ICAP uses TCP/IP directly, with port 1344 as its standard default.

### 4.1. Protocol stack comparison

![Protocol stack comparison](assets/svg/05-protocol-stacks.svg)

For our project:

| Technology | Required? |
|---|---|
| TCP/IP | Yes |
| ICAP protocol | Yes |
| TLS | Configurable |
| HTTP connection | No |
| HTTPS connection | No |
| HTTP client library | No |
| HTTP server | No |
| REST API | No |
| Servlet container / Tomcat | No |
| Spring MVC | No |
| HTTP message encapsulation | Yes, for standard content-bearing REQMOD/RESPMOD messages |

The standard Java networking and TLS APIs are sufficient for the connection.

## 5. Why is HTTP encapsulation required?

ICAP was originally designed to delegate content inspection and modification from HTTP intermediaries to external services.

Antivirus scanning is one such service.

### 5.1. Traditional ICAP use case

![Traditional ICAP use case](assets/svg/06-traditional-icap.svg)

The proxy intercepts HTTP content and forwards an encapsulated representation of it to the ICAP server for inspection.

### 5.2. Our use case — direct file scanning

We do not necessarily have an HTTP request to intercept. We simply have a file that needs scanning.

![Direct file scanning](assets/svg/07-direct-file-scanning.svg)

The Java client constructs an artificial HTTP message containing the file content. This message is then carried inside the ICAP request.

The HTTP message is a data structure, not an independently transmitted HTTP request.

## 6. What is actually transmitted over TCP?

Consider a simplified REQMOD request containing a five-byte text file.

![Illustrative wire message](assets/svg/08-wire-message.svg)

| Section | Purpose |
|---|---|
| A — ICAP headers | Identify the ICAP operation and service |
| B — HTTP headers | Describe the encapsulated content |
| C — Body | Carry the actual file bytes |

All three sections are transmitted over **one ICAP TCP connection**.

The `POST /scan HTTP/1.1` line does not trigger an HTTP request to another server. It is part of the encapsulated data.

HTTP encapsulation is defined in [RFC 3507, section 4.4](https://www.rfc-editor.org/rfc/rfc3507#section-4.4).

---

## 7. Updated architectural assumptions

### Part 1 — What is used

- ICAP as the application-layer communication protocol.
- TCP/IP as the underlying network transport.
- Configurable TLS directly over TCP.
- Standard Java socket and JSSE APIs.
- HTTP message construction and encapsulation as part of the ICAP protocol.
- Embedded Java mock server for automated integration tests.
- Standalone Java mock server for independent process testing.
- Optional Docker environment for real antivirus interoperability testing.

### Part 2 — What is not used or required

- No HTTP or HTTPS connection between the ICAP client and server.
- No HTTP client framework.
- No REST endpoints.
- No HTTP server, Tomcat or servlet container.
- No HTTP proxy.
- No external HTTP origin server.
- No Docker dependency for mandatory tests.
- No real antivirus engine for mock integration tests.
- No mTLS implementation in the initial scope.

## 8. Recommended implementation order

| Phase | Client | Server environment | Tests |
|---|---|---|---|
| P1 | Project baseline | None | Basic unit |
| P2 | ICAP protocol | None | Protocol unit |
| P3 | Plain TCP client | Embedded + standalone mock | Basic integration |
| P4 | Responses and exceptions | Mock | Complete negative scenarios |
| P5 | TLS support | TLS mock endpoint | TLS tests |
| P6 | Complete communication | Embedded + standalone mock | TCP/TLS regression |
| P7 | Enterprise readiness | Mock | Advanced integration |
| P8 | Real interoperability | Docker ICAP + antivirus | Real-server integration |

**My recommendation is to prioritize embedded mock integration tests and provide standalone execution using the same server implementation.** This avoids duplicating test infrastructure while allowing both automated and independent client–server testing without Docker.

The separate executable JAR, Maven profiles and exact Docker stack are proposed implementation decisions. The actual antivirus vendor contract must still be established.
