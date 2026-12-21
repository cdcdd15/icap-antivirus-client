# D3 — ICAP capabilities

**Study outline — expand with Codex.**

## Learning objective

Know which capabilities can be configured from a confirmed contract and when dynamic discovery would require new client behavior.

## Main technical concepts to understand

- REQMOD, RESPMOD and OPTIONS: distinct purposes and suitability for direct file scanning.
- ICAP service capabilities versus our current statically configured MWE assumptions.
- OPTIONS response fields including Methods, Preview, Allow, ISTag, Options-TTL and Max-Connections.
- Provider-specific extensions versus requirements from RFC 3507.

## Worked example to develop

Annotate a synthetic OPTIONS exchange and explain which advertised capabilities could affect our REQMOD client.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D3 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
