# D6 — Response codes and errors

## Main technical concepts to understand

- Interim versus final responses; semantics of 100, 200 and 204.
- RFC-defined error codes and safe handling of unknown/vendor-specific statuses.
- Response framing, malformed/truncated responses, connection closure and timeouts.
- Protocol status versus application verdict; technical exception classification.
- Transient/permanent failures, safe retry considerations and replayable content.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>S: Send scan request
    opt Valid continuation during preview
        S-->>C: 100 Continue
        C->>S: Send remaining bytes
    end
    alt Recognized final success response
        S-->>C: 200 or 204
        C->>C: Validate framing and pass response to verdict mapping
    else Error or unexpected response
        S-->>C: Error status or invalid message
        C->>C: Report technical failure
    else Timeout or premature close
        C->>C: Close connection and report technical failure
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
      <td>Send scan request</td>
      <td>Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Server → Client</td>
      <td>100 Continue</td>
      <td rowspan="2"><code>opt</code> Valid continuation during preview</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client → Server</td>
      <td>Send remaining bytes</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server → Client</td>
      <td>200 or 204</td>
      <td rowspan="2"><code>alt</code> Recognized final success response</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client</td>
      <td>Validate framing and pass response to verdict mapping</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server → Client</td>
      <td>Error status or invalid message</td>
      <td rowspan="2"><code>else</code> Error or unexpected response</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client</td>
      <td>Report technical failure</td>
    </tr>
    <tr>
      <td>8</td>
      <td>Client</td>
      <td>Close connection and report technical failure</td>
      <td><code>else</code> Timeout or premature close</td>
    </tr>
  </tbody>
</table>
