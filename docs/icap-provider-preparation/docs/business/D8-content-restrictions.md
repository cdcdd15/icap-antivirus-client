# D8 — Content restrictions and scanning policy

## Main technical concepts to understand

- File size and type restrictions; distinction between transfer limits and inspection limits.
- Archives, nested archives, encrypted/password-protected files and inspection limitations.
- Skipped versus fully inspected content; impact on a clean decision.
- Content adaptation/disinfection versus inspection only; implications for the original bytes.
- Data retention and confidentiality as provider dependencies.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>C: Check known upload limits and file metadata
    C->>S: Submit permitted content
    S->>S: Apply type, size, archive depth and encryption policies
    alt Inspection completed
        S-->>C: Inspection result and any adapted content
        C->>C: Check which bytes the verdict covers
    else Inspection limited or skipped
        S-->>C: Policy response according to provider contract
        C->>C: Require evidence of inspection before accepting as clean
    end
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client</td>
      <td>Check known upload limits and file metadata</td>
      <td rowspan="3">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Client → Server</td>
      <td>Submit permitted content</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Server</td>
      <td>Apply type, size, archive depth and encryption policies</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server → Client</td>
      <td>Inspection result and any adapted content</td>
      <td rowspan="2"><code>alt</code> Inspection completed</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client</td>
      <td>Check which bytes the verdict covers</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server → Client</td>
      <td>Policy response according to provider contract</td>
      <td rowspan="2"><code>else</code> Inspection limited or skipped</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client</td>
      <td>Require evidence of inspection before accepting as clean</td>
    </tr>
  </tbody>
</table>
