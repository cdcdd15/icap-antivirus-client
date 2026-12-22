# D10 — Testing and validation

## Main technical concepts to understand

- Unit tests versus socket integration tests versus real-provider interoperability.
- Embedded Java mock server, standalone server process and optional real-server Docker environment.
- Deterministic mock responses versus actual antivirus inspection.
- Non-production endpoint, authorized harmless EICAR testing, and sanitized provider wire examples.
- What a passing mock suite proves and what remains unproven about real provider compatibility.

### Is EICAR testing authorized?

**May we deliberately trigger an antivirus detection on the provider’s non-production ICAP endpoint?** The [EICAR test file](https://www.eicar.org/download-anti-malware-testfile/) is a harmless sample designed to trigger antivirus detection without using real malware. It can still generate security alerts or trigger quarantine. Access to a test endpoint alone does not establish permission to run this test.

**Before testing**, ask the provider which endpoint and time window are approved, who needs advance notice, and what ICAP status and verdict headers to expect. Permission is still unconfirmed.

**During the authorized test (steps 5–8)**, use provider logs to confirm the sample reached the scanner and compare the response with [D7’s verdict rules](../business/D7-antivirus-verdict-contract.md). If local antivirus blocks the file before upload, the provider’s detection and the client’s verdict mapping remain untested.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    alt Local integration test
        C->>S: Send fixture to embedded loopback server
        S->>S: Validate request independently
        S-->>C: Scripted response or simulated failure
        C->>C: Assert scan result or technical failure
    else Authorized provider test
        C->>S: Send approved sample to non-production server
        S->>S: Run configured antivirus inspection
        S-->>C: Actual provider response
        C->>C: Compare result with provider evidence and logs
    end
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client → Server</td>
      <td>Send fixture to embedded loopback server</td>
      <td rowspan="4"><code>alt</code> Local integration test</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Server</td>
      <td>Validate request independently</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Server → Client</td>
      <td>Scripted response or simulated failure</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Client</td>
      <td>Assert scan result or technical failure</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client → Server</td>
      <td>Send approved sample to non-production server</td>
      <td rowspan="4"><code>else</code> Authorized provider test</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server</td>
      <td>Run configured antivirus inspection</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Server → Client</td>
      <td>Actual provider response</td>
    </tr>
    <tr>
      <td>8</td>
      <td>Client</td>
      <td>Compare result with provider evidence and logs</td>
    </tr>
  </tbody>
</table>
