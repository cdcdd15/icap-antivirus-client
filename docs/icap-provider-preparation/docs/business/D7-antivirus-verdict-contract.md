# D7 — Antivirus verdict contract

## Main technical concepts to understand

- Protocol success versus actual inspection result; do not infer CLEAN from 200 or 204 alone.
- Potential locations of vendor verdict information: ICAP headers, encapsulated HTTP status/headers or body.
- Clean, infected, blocked, skipped, incomplete and engine-unavailable scenarios.
- Client fail-closed policy versus provider fail-open behavior.
- Synthetic mock contract versus confirmed real-provider semantics and adapter responsibility.

### Fail open & fail close beahvior. What happens if the antivirus engine is unavailable?

**Client fails closed (steps 4–7).** The client returns `CLEAN` only when the agreed verdict rules establish that the file passed inspection. If the provider reports an engine outage or the response is ambiguous, the client reports a technical failure. The calling application should withhold the file. A failed scan alone is no evidence of infection.

**Provider may fail open (step 2).** A provider configured to fail open lets content pass when its engine cannot inspect it. The provider might signal that it skipped the scan, or it might send the same response it sends for clean files. We still need to confirm which behavior applies.

**Example.** Suppose the client uploads the entire file and receives ICAP `204`. The [P3.S6 mock contract](../../../roadmap/P3.S6-antivirus-scan-orchestration.md) maps that exchange to `CLEAN`. If a real provider also returns an identical `204` during an outage, the client cannot distinguish a skipped scan from a clean one. Before accepting that response as `CLEAN`, obtain a provider guarantee that it means inspection succeeded or require a separate signal confirming successful inspection.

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
