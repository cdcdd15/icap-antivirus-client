# D4 — Request format and content transmission

## Main technical concepts to understand

- ICAP request line, service URI, headers, CRLF framing and header/body boundaries.
- Synthetic encapsulated HTTP metadata: why it does not create a separate HTTP connection.
- Encapsulated section offsets calculated in serialized bytes, not character counts.
- Binary-safe chunking, chunk lengths, normal termination, and content metadata such as filename and MIME type.
- Mandatory protocol fields versus provider-specific headers; Content-Length versus chunk framing.

### What should a complete REQMOD request look like?

Ask for a raw request accepted by the provider. Compare it with this illustrative full upload of the four ASCII bytes `TEST`. Each line ends in CRLF, including the blank line after the final zero.

```text
REQMOD icap://icap.example.invalid/scan ICAP/1.0
Host: icap.example.invalid
Allow: 204
Encapsulated: req-hdr=0, req-body=114

POST /upload HTTP/1.1
Host: upload.example.invalid
Content-Type: application/octet-stream
Content-Length: 4

4
TEST
0

```

| Layer | What the example requires | Ask the provider |
| --- | --- | --- |
| ICAP request (step 2) | The request line selects the service. The outer `Host` identifies the ICAP endpoint. `Encapsulated` is mandatory and locates the HTTP sections. `Allow: 204` is conditional as explained in [D3](D3-icap-capabilities.md). | What exact URI, ICAP headers and vendor identification fields must we send? |
| Encapsulated HTTP request (steps 1 and 3) | The synthetic HTTP/1.1 POST needs its own `Host`. It describes the upload without opening a second connection. This example includes the MIME type and original file length. | Is a synthetic POST accepted? Which path and host values are valid? Are `Content-Type`, `Content-Length` or a filename mandatory? |
| File body (steps 4–7) | ICAP carries the bytes in chunks even when the inner HTTP message includes a length. | Can the service accept multiple binary chunks and an upload whose total length is unknown? |

**Checking the offsets.** Count from the `P` of `POST` at offset zero through the blank line after `Content-Length`. Those 114 bytes place the first chunk size at offset 114. Changing an HTTP header requires recalculating the offset. The first `4` on its own line is hexadecimal and counts only the bytes in `TEST`. The final `0` and blank line end the body.

See [RFC 3507 §4.4](https://www.rfc-editor.org/rfc/rfc3507.html#section-4.4) for encapsulation and [§4.8.1](https://www.rfc-editor.org/rfc/rfc3507.html#section-4.8.1) for REQMOD requests.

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
