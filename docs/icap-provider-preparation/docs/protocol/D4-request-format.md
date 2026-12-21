# D4 — Request format and content transmission

## Main technical concepts to understand

- ICAP request line, service URI, headers, CRLF framing and header/body boundaries.
- Synthetic encapsulated HTTP metadata: why it does not create a separate HTTP connection.
- Encapsulated section offsets calculated in serialized bytes, not character counts.
- Binary-safe chunking, chunk lengths, normal termination, and content metadata such as filename and MIME type.
- Mandatory protocol fields versus provider-specific headers; Content-Length versus chunk framing.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>C: Serialize synthetic HTTP headers and count bytes
    C->>S: REQMOD with Encapsulated offsets
    C->>S: HTTP headers inside the same ICAP stream
    S->>S: Locate body using byte offsets
    loop Each binary chunk
        C->>S: Hexadecimal size and file bytes with CRLF framing
        S->>S: Read the declared number of bytes
    end
    C->>S: Zero chunk and final blank line
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client</td>
      <td>Serialize synthetic HTTP headers and count bytes</td>
      <td rowspan="4">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Client → Server</td>
      <td>REQMOD with Encapsulated offsets</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client → Server</td>
      <td>HTTP headers inside the same ICAP stream</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server</td>
      <td>Locate body using byte offsets</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client → Server</td>
      <td>Hexadecimal size and file bytes with CRLF framing</td>
      <td rowspan="2"><code>loop</code> Each binary chunk</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server</td>
      <td>Read the declared number of bytes</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client → Server</td>
      <td>Zero chunk and final blank line</td>
      <td>Main flow</td>
    </tr>
  </tbody>
</table>
