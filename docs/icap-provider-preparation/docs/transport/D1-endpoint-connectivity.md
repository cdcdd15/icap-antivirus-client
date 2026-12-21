# D1 — Endpoint and network connectivity

## Main technical concepts to understand

- ICAP service URI: host, port, resource path and service identity; distinguish DNS resolution from service selection.
- Direct connection versus a load balancer; network reachability, firewall rules and IP allowlisting.
- Differences between DEV, QA, UAT and PROD; client configuration versus infrastructure provisioning.
- Typical connection failures: DNS, connection refused, route unavailable and timeout.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    C->>C: Resolve the configured hostname for this environment
    C->>S: Open TCP connection to the configured port
    alt Connection established
        S-->>C: Connection accepted
        C->>S: Send ICAP request with service URI
        S->>S: Route request by service path
    else Refusal or timeout
        C->>C: Report connectivity failure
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
      <td>Resolve the configured hostname for this environment</td>
      <td rowspan="2">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Client → Server</td>
      <td>Open TCP connection to the configured port</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Server → Client</td>
      <td>Connection accepted</td>
      <td rowspan="3"><code>alt</code> Connection established</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Client → Server</td>
      <td>Send ICAP request with service URI</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Server</td>
      <td>Route request by service path</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Client</td>
      <td>Report connectivity failure</td>
      <td><code>else</code> Refusal or timeout</td>
    </tr>
  </tbody>
</table>
