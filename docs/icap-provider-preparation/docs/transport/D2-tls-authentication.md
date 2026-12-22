# D2 — TLS and authentication

## Main technical concepts to understand

- ICAP versus ICAPS protocol stack; TLS termination at a server versus a load balancer.
- TLS server authentication: CA chain, trust anchors, hostname verification, SNI and certificate expiration.
- JVM default truststore versus a dedicated truststore; server trust versus client identity.
- One-way TLS versus mTLS, and what extra prerequisites a client certificate would introduce.
- Certificate rotation, supported TLS versions and diagnosing handshake failures.

### What to confirm with the provider

| Topic | How it works | Ask the provider |
| --- | --- | --- |
| ICAP versus ICAPS | Plain ICAP runs directly over TCP. ICAPS adds a TLS handshake before the client sends ICAP headers or file bytes. | Which environments require TLS? |
| TLS termination | The endpoint that completes the handshake presents its certificate and decrypts the traffic. If a load balancer passes TLS through, the ICAP server does this. If the load balancer terminates TLS, the backend connection has its own security settings. | Where does TLS terminate? Is the connection to the backend also encrypted? |
| Server authentication and CA chain | The client checks the hostname and certificate validity, then verifies a chain from the server certificate through any intermediate certificate authorities (CAs) to a trusted root. | Which CA signed the endpoint certificate? Will you supply the CA chain and a way to verify the root certificate independently? |
| JVM default versus dedicated truststore | The JVM default truststore supplies trusted CAs for Java applications using the default settings. A dedicated truststore lets the ICAP client use a separate set of approved CAs without changing trust for other applications. | Does the service use a private CA that our JVM may need to trust? |
| One-way TLS versus mutual TLS (mTLS) | In one-way TLS, the client authenticates the server. With mTLS, the server also verifies the client certificate. The client needs its own certificate chain and matching private key, typically held in a keystore. The private key stays with the client. | Is mTLS required? Which CAs may issue client certificates, and who handles renewal? |

For Java configuration, see the [Java 17 JSSE Reference Guide](https://docs.oracle.com/en/java/javase/17/security/java-secure-socket-extension-jsse-reference-guide.html). For certificate exchange, see [RFC 8446 §4.4](https://www.rfc-editor.org/rfc/rfc8446.html#section-4.4).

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
