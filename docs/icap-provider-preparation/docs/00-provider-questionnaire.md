# ICAP Client — External Dependencies & Provider Questionnaire

## 1. Objective

Before integrating our Java ICAP client with an enterprise antivirus provider, we need to establish the **external dependency contract** between the two systems.

The questions should clarify what the provider supports, what our client must implement and what infrastructure must be provisioned.

![External dependency contract](reference/diagrams/01-external-dependency-contract.svg)

## 2. Transport layer dependencies

### D1 — Endpoint and network connectivity

- What antivirus product and version are we integrating with?
- What are the available FQDNs, ports and service paths?
- Are separate DEV, QA, UAT and PROD endpoints available?
- Does the provider support ICAP, ICAPS or both?
- Are firewall rules, IP allowlisting or specific network routes required?
- Is communication direct or through a load balancer?

**Expected deliverables:** endpoint configuration per environment and network connectivity requirements.

### D2 — TLS and authentication

- Is TLS mandatory?
- Which TLS versions are supported?
- Where is TLS terminated: load balancer or ICAP server?
- Which CA signs the server certificate?
- Will the provider supply the required CA certificate chain?
- Does the provider require mTLS or another client authentication mechanism?
- How are certificate expiration and rotation managed?
- Are there specific SNI or hostname verification requirements?

**Expected deliverables:** TLS configuration, certificate chain and authentication contract.

mTLS remains an architectural dependency to clarify, not an assumption that it must be implemented.

---

## 3. Protocol layer dependencies

### D3 — ICAP capabilities

- Is the implementation compliant with RFC 3507?
- Is REQMOD supported for direct file scanning?
- Is RESPMOD supported or required instead?
- Is OPTIONS supported?
- Is OPTIONS execution required before scanning?
- Is `Allow: 204` supported?
- Are vendor-specific ICAP extensions mandatory?

**Expected deliverables:** provider protocol specification and a raw OPTIONS request/response example.

OPTIONS can provide service-specific capabilities, including supported methods, preview size and connection limits. [RFC 3507](https://www.rfc-editor.org/rfc/rfc3507).

### D4 — Request format and content transmission

- What is the expected REQMOD request format?
- Are there mandatory ICAP headers?
- Are there mandatory encapsulated HTTP headers?
- Is a synthetic HTTP POST message acceptable for direct file scanning?
- Is `Content-Length` required?
- Is chunked binary transmission supported?
- Is the original filename required?
- Is the MIME type required?
- Are any custom identification or correlation headers required?

**Expected deliverables:** a complete, valid ICAP scan request example, preferably including raw wire-format content.

### D5 — Preview negotiation

- Is preview supported, optional or mandatory?
- What preview size should the client use?
- Can the client transmit the complete file without preview?
- Does the server return `100 Continue` to request remaining content?
- Under which circumstances does the server return an early final response?
- Are there specific rules depending on file type?

**Expected deliverables:** preview configuration and example request–response exchanges.

For our reduced MWE, preview is configurable and OPTIONS discovery is deferred. We therefore need the provider to confirm which statically configured capabilities are acceptable.

### D6 — Response codes and errors

- Which standard ICAP response codes can the provider return?
- Are there additional vendor-specific response codes?
- What are the circumstances under which the server returns `200` and `204`?
- Which errors are considered temporary?
- Which errors are permanent?
- How is antivirus engine unavailability communicated?
- Can the provider close the connection without returning a final response?
- Which failures are safe to retry?

**Expected deliverables:** complete response-code matrix, error semantics and representative raw responses.

---

## 4. Business layer dependencies

### D7 — Antivirus verdict contract

**This is the most important business dependency.**

- How is a clean file identified?
- How is an infected file identified?
- Are antivirus verdicts represented through ICAP headers, encapsulated HTTP headers, HTTP status codes or response bodies?
- Is `X-Virus-ID` or an equivalent vendor-specific header returned?
- Does ICAP `204` guarantee that the complete file was successfully scanned?
- Can `200` represent both clean and infected content?
- How is blocked content distinguished from infected content?
- How are incomplete or inconclusive scans represented?
- Can content be skipped without actual antivirus inspection?
- Does the provider operate in fail-open or fail-closed mode when the antivirus engine is unavailable?

**Expected deliverables:** an authoritative antivirus verdict mapping.

| Scenario | ICAP status | Additional headers/body | Provider confirmation |
|---|---|---|---|
| Clean | TBD | TBD | Required |
| Infected | TBD | TBD | Required |
| Blocked | TBD | TBD | Required |
| Scan skipped | TBD | TBD | Required |
| Scan incomplete | TBD | TBD | Required |
| Engine unavailable | TBD | TBD | Required |

The synthetic contract used by our Java mock server must not be assumed to match the actual provider contract.

### D8 — Content restrictions and scanning policy

- What is the maximum supported file size?
- Are there unsupported file types?
- Are ZIP archives and nested archives scanned?
- How are password-protected or encrypted files handled?
- What happens when scanning limits are exceeded?
- Does the provider modify, disinfect or only inspect content?
- Are submitted files retained by the provider?

**Expected deliverables:** antivirus scanning policy and content limitations.

---

## 5. Operational dependencies

### D9 — Performance and connection management

- What are the recommended connection and read timeouts?
- What is the maximum expected scanning duration?
- What are the maximum concurrent connections?
- Are persistent TCP connections supported?
- Is one connection per scan acceptable?
- Are there request-rate or throughput limits?
- How does the provider handle overload?
- Are specific retry intervals recommended?

**Expected deliverables:** operational limits and recommended client configuration.

### D10 — Testing and validation

- Is a dedicated non-production ICAP endpoint available?
- Is EICAR testing authorized?
- Can the provider supply representative clean and infected responses?
- Can server errors and timeout scenarios be reproduced?
- Is an existing reference client or integration example available?
- Can provider-side logs be accessed during integration testing?
- Is there a technical contact responsible for interoperability issues?

**Expected deliverables:** testing endpoint, test scenarios, reference messages and technical support contact.

---

## 6. Dependency priorities

| ID | Dependency | Architectural layer | Roadmap | Priority |
|---|---|---|---|---|
| D1 | Endpoint and connectivity | Transport | P1, P3 | Critical |
| D2 | TLS and authentication | Transport | P5 | Critical for ICAPS |
| D3 | ICAP capabilities | Protocol | P2 | Critical |
| D4 | Request format | Protocol | P2 | Critical |
| D5 | Preview negotiation | Protocol | P2.S6 | High |
| D6 | Response codes and errors | Protocol | P2, P4 | Critical |
| D7 | Antivirus verdict contract | Business | P3.S6, P4 | Critical |
| D8 | Content restrictions | Business | P3, P7 | High |
| D9 | Performance and connections | Transport / Protocol | P7 | High |
| D10 | Testing environment | All layers | P3, P6, P8 | Critical |

## 7. First meeting — 10 essential questions

If the initial discussion with the provider needs to be short, I would prioritize these:

**Provider meeting checklist**

- [ ] What ICAP product, version, endpoint, port and service path are provided?
- [ ] Is communication ICAP or ICAPS? Is mTLS required?
- [ ] Is REQMOD supported for direct binary file scanning?
- [ ] Can you provide an example of a complete valid ICAP request?
- [ ] Is preview mandatory, and what preview size is supported?
- [ ] Can you provide the complete OPTIONS response?
- [ ] How are CLEAN, INFECTED and inconclusive verdicts communicated?
- [ ] How are technical errors and unavailable antivirus engines communicated?
- [ ] What are the file size, timeout and concurrent connection limits?
- [ ] Is a non-production endpoint available for integration testing?

## 8. Expected provider documentation

Ideally, the outcome of the discussion should be the acquisition of five documents or equivalent technical information:

1. **Connectivity specification** — endpoints, ports and network access.
2. **Security specification** — TLS, certificates and authentication.
3. **ICAP protocol specification** — capabilities, request format and preview.
4. **Antivirus response contract** — verdicts, response codes and errors.
5. **Operational and testing specification** — limits, availability and test environment.

Our current MWE can continue independently using the embedded Java mock server. However, the actual provider contract must be established before we consider the client ready for enterprise integration.
