# D5 — Preview negotiation

## Main technical concepts to understand

- Full-body scanning versus preview negotiation and why preview introduces additional state.
- Configured preview size, capability discovery and provider compatibility.
- Partial preview, 100 Continue, early final response, ieof and complete preview.
- Boundary cases: empty content and sizes below, equal to and above the preview limit.
- Do not equate an early final response with a confirmed clean file without the provider contract.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    alt Preview disabled
        C->>S: Send full body and zero terminator
    else Entire file fits in preview
        C->>S: Send preview with ieof on zero chunk
    else More bytes remain
        C->>S: Send preview and zero chunk without ieof
        opt Server needs remaining bytes
            S-->>C: 100 Continue
            C->>S: Send remaining chunks and zero terminator
        end
    end
    S-->>C: Final response
    C->>C: Check verdict evidence even for an early response
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client → Server</td>
      <td>Send full body and zero terminator</td>
      <td><code>alt</code> Preview disabled</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Client → Server</td>
      <td>Send preview with ieof on zero chunk</td>
      <td><code>else</code> Entire file fits in preview</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client → Server</td>
      <td>Send preview and zero chunk without ieof</td>
      <td><code>else</code> More bytes remain</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server → Client</td>
      <td>100 Continue</td>
      <td rowspan="2"><code>else</code> More bytes remain<br/><code>opt</code> Server needs remaining bytes</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client → Server</td>
      <td>Send remaining chunks and zero terminator</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server → Client</td>
      <td>Final response</td>
      <td rowspan="2">Main flow</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client</td>
      <td>Check verdict evidence even for an early response</td>
    </tr>
  </tbody>
</table>
