# D9 — Performance and connection management

## Main technical concepts to understand

- Connect timeout, read timeout and end-to-end scan duration are different concerns.
- One connection per scan versus persistent connections and concurrency limits.
- Overload, throughput, backpressure and provider-side scanning limits.
- Retry policy, duplicate scanning work and content replayability.
- Relationship between client resource usage and provider service capacity.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>C: Limit concurrent scans
    C->>S: Open connection with connect timeout
    C->>S: Submit file and wait with read timeout
    alt Capacity available
        S->>S: Process scan within service limits
        S-->>C: Final response
    else Overload
        S-->>C: Service busy if supported
        C->>C: Check retry safety and whether input can be replayed
    else Read timeout
        C->>C: Record failure with unknown server outcome
    end
    C->>C: Close per-scan connection and record elapsed time
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client</td>
      <td>Limit concurrent scans</td>
      <td rowspan="3">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Client → Server</td>
      <td>Open connection with connect timeout</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client → Server</td>
      <td>Submit file and wait with read timeout</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server</td>
      <td>Process scan within service limits</td>
      <td rowspan="2"><code>alt</code> Capacity available</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Server → Client</td>
      <td>Final response</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server → Client</td>
      <td>Service busy if supported</td>
      <td rowspan="2"><code>else</code> Overload</td>
    </tr>
    <tr>
      <td>7</td>
      <td>Client</td>
      <td>Check retry safety and whether input can be replayed</td>
    </tr>
    <tr>
      <td>8</td>
      <td>Client</td>
      <td>Record failure with unknown server outcome</td>
      <td><code>else</code> Read timeout</td>
    </tr>
    <tr>
      <td>9</td>
      <td>Client</td>
      <td>Close per-scan connection and record elapsed time</td>
      <td>Main flow</td>
    </tr>
  </tbody>
</table>
