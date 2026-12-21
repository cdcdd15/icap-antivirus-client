# D10 — Testing and validation

## Main technical concepts to understand

- Unit tests versus socket integration tests versus real-provider interoperability.
- Embedded Java mock server, standalone server process and optional real-server Docker environment.
- Deterministic mock responses versus actual antivirus inspection.
- Non-production endpoint, authorized harmless EICAR testing, and sanitized provider wire examples.
- What a passing mock suite proves and what remains unproven about real provider compatibility.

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
