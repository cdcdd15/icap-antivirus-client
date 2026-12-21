# D3 — ICAP capabilities

## Main technical concepts to understand

- REQMOD, RESPMOD and OPTIONS: distinct purposes and suitability for direct file scanning.
- ICAP service capabilities versus our current statically configured MWE assumptions.
- OPTIONS response fields including Methods, Preview, Allow, ISTag, Options-TTL and Max-Connections.
- Provider-specific extensions versus requirements from RFC 3507.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    alt Service discovery supported and enabled
        C->>S: OPTIONS for the selected service
        S-->>C: Methods and advertised capabilities
        C->>C: Check REQMOD support and preview limits
    else Static configuration
        C->>C: Use agreed service capabilities
    end
    opt REQMOD supported
        C->>S: REQMOD with compatible settings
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
      <td>OPTIONS for the selected service</td>
      <td rowspan="3"><code>alt</code> Service discovery supported and enabled</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Server → Client</td>
      <td>Methods and advertised capabilities</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client</td>
      <td>Check REQMOD support and preview limits</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Client</td>
      <td>Use agreed service capabilities</td>
      <td><code>else</code> Static configuration</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client → Server</td>
      <td>REQMOD with compatible settings</td>
      <td><code>opt</code> REQMOD supported</td>
    </tr>
  </tbody>
</table>
