# D2 — TLS and authentication

**Study outline — expand with Codex.**

## Learning objective

Know what certificate material and network/security requirements are needed for ICAPS; mTLS remains a question, not a requirement.

## Main technical concepts to understand

- ICAP versus ICAPS protocol stack; TLS termination at a server versus a load balancer.
- TLS server authentication: CA chain, trust anchors, hostname verification, SNI and certificate expiration.
- JVM default truststore versus a dedicated truststore; server trust versus client identity.
- One-way TLS versus mTLS, and what extra prerequisites a client certificate would introduce.
- Certificate rotation, supported TLS versions and diagnosing handshake failures.

## Worked example to develop

Draw the trust relationship between the Java client and provider; compare plain TCP, server-authenticated TLS and hypothetical mTLS without implementing them.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D2 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
