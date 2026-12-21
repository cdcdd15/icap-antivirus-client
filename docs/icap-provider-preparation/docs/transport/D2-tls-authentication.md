# D2 — TLS and authentication

## Main technical concepts to understand

- ICAP versus ICAPS protocol stack; TLS termination at a server versus a load balancer.
- TLS server authentication: CA chain, trust anchors, hostname verification, SNI and certificate expiration.
- JVM default truststore versus a dedicated truststore; server trust versus client identity.
- One-way TLS versus mTLS, and what extra prerequisites a client certificate would introduce.
- Certificate rotation, supported TLS versions and diagnosing handshake failures.

## Client and server interaction

```mermaid
sequenceDiagram
    autonumber
    participant C as ICAP client
    participant S as ICAP server
    Note over C,S: For ICAPS, the TLS endpoint may be a load balancer
    C->>S: Start TLS handshake with server name
    S-->>C: Present server certificate chain
    C->>C: Verify hostname, validity and trust chain
    opt Mutual TLS required
        S-->>C: Request client certificate
        C->>S: Present client certificate and proof of key ownership
        S->>S: Verify client identity
    end
    Note over C,S: Exchange ICAP messages only after TLS succeeds
```

<table>
  <thead>
    <tr><th>Step</th><th>Participants</th><th>Action or message</th><th>Flow and condition</th></tr>
  </thead>
  <tbody>
    <tr>
      <td>1</td>
      <td>Client → Server</td>
      <td>Start TLS handshake with server name</td>
      <td rowspan="3">Main flow</td>
    </tr>
    <tr>
      <td>2</td>
      <td>Server → Client</td>
      <td>Present server certificate chain</td>
    </tr>
    <tr>
      <td>3</td>
      <td>Client</td>
      <td>Verify hostname, validity and trust chain</td>
    </tr>
    <tr>
      <td>4</td>
      <td>Server → Client</td>
      <td>Request client certificate</td>
      <td rowspan="3"><code>opt</code> Mutual TLS required</td>
    </tr>
    <tr>
      <td>5</td>
      <td>Client → Server</td>
      <td>Present client certificate and proof of key ownership</td>
    </tr>
    <tr>
      <td>6</td>
      <td>Server</td>
      <td>Verify client identity</td>
    </tr>
  </tbody>
</table>
