# D1 — Endpoint and network connectivity

**Study outline — expand with Codex.**

## Learning objective

Understand which dependencies belong to client configuration and which belong to the network/provider team.

## Main technical concepts to understand

- ICAP service URI: host, port, resource path and service identity; distinguish DNS resolution from service selection.
- Direct connection versus a load balancer; network reachability, firewall rules and IP allowlisting.
- Differences between DEV, QA, UAT and PROD; client configuration versus infrastructure provisioning.
- Typical connection failures: DNS, connection refused, route unavailable and timeout.

## Worked example to develop

Trace a connection from the Java client to a hypothetical provider endpoint, explaining where DNS, network access, TCP connection and service-path selection occur.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D1 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
