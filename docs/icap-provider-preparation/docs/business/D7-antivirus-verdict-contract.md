# D7 — Antivirus verdict contract

## Main technical concepts to understand

- Protocol success versus actual inspection result; do not infer CLEAN from 200 or 204 alone.
- Potential locations of vendor verdict information: ICAP headers, encapsulated HTTP status/headers or body.
- Clean, infected, blocked, skipped, incomplete and engine-unavailable scenarios.
- Client fail-closed policy versus provider fail-open behavior.
- Synthetic mock contract versus confirmed real-provider semantics and adapter responsibility.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>S: Submit file for inspection
    S->>S: Determine inspection outcome under server policy
    S-->>C: ICAP status and any provider verdict evidence
    C->>C: Match response against the agreed verdict contract
    alt Confirmed clean or infected
        C->>C: Return the corresponding scan result
    else Blocked, skipped, incomplete or unknown
        C->>C: Fail closed and preserve the reason
    else Engine unavailable
        C->>C: Report technical failure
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
      <td>Submit file for inspection</td>
      <td rowspan="4">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Server</td>
      <td>Determine inspection outcome under server policy</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Server → Client</td>
      <td>ICAP status and any provider verdict evidence</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Client</td>
      <td>Match response against the agreed verdict contract</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client</td>
      <td>Return the corresponding scan result</td>
      <td><code>alt</code> Confirmed clean or infected</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Client</td>
      <td>Fail closed and preserve the reason</td>
      <td><code>else</code> Blocked, skipped, incomplete or unknown</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client</td>
      <td>Report technical failure</td>
      <td><code>else</code> Engine unavailable</td>
    </tr>
  </tbody>
</table>
