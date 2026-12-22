# D3 — ICAP capabilities

## Main technical concepts to understand

- REQMOD, RESPMOD and OPTIONS: distinct purposes and suitability for direct file scanning.
- ICAP service capabilities versus our current statically configured MWE assumptions.
- OPTIONS response fields including Methods, Preview, Allow, ISTag, Options-TTL and Max-Connections.
- Provider-specific extensions versus requirements from RFC 3507.

### Which service can scan an uploaded file?

[RFC 3507 §§4.8–4.10](https://www.rfc-editor.org/rfc/rfc3507.html#section-4.8) describes three methods. Ask whether the **specific scan URI** follows this specification and request any documented deviations or mandatory vendor headers.

| Method | What the client sends | What to confirm |
| --- | --- | --- |
| `REQMOD` | An HTTP request inside ICAP. Our design puts the file in a synthetic POST body. | Does this service inspect the entire upload without a real HTTP origin? |
| `RESPMOD` | An HTTP response inside ICAP, typically representing a download. | Is response scanning the only supported mode? If so, changing the method name alone would leave the wrong message structure. |
| `OPTIONS` | A query about one service URI. No file is scanned. | Can we see the raw response? Must we query before scanning, and how often? |

**Impact on the minimal client.** RFC 3507 requires servers to support `OPTIONS`. Whether the provider requires the client to call it before scanning is a separate question. Our roadmap uses a configured REQMOD service with preview disabled by default and defers discovery. If the provider requires discovery or only offers RESPMOD, the planned exchange needs to change.

### How to read an OPTIONS response

These are illustrative fields from [RFC 3507 §4.10.2](https://www.rfc-editor.org/rfc/rfc3507.html#section-4.10.2). Request actual values for each environment.

| Example field | Meaning for the client |
| --- | --- |
| `Methods: REQMOD` | This URI accepts request modification. OPTIONS itself is omitted from the list. Confirm the service actually performs antivirus inspection. |
| `Preview: 1024` | The service advertises a 1,024-byte preview. Ask whether a full upload without preview is accepted. |
| `Allow: 204` | The server supports a no-modification response. For a full upload without preview, the client must also send `Allow: 204` to permit this response. |
| `ISTag: "scan-v3"` | An opaque tag identifies service state. A change can invalidate cached results. It conveys no file verdict. |
| `Options-TTL: 3600` | Cached capabilities expire after 3,600 seconds. Confirm when the provider expects a fresh query. |
| `Max-Connections: 50` | The server advertises capacity for 50 connections. Ask how much of that capacity this client may use. |

**Why ask about 204?** During preview the server can return an early `204` even without the client's permission header. Ask whether this can happen before full inspection and how the provider signals a skipped scan. See [RFC 3507 §4.6](https://www.rfc-editor.org/rfc/rfc3507.html#section-4.6) and [D7](../business/D7-antivirus-verdict-contract.md).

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
