# D4 — Request format and content transmission

**Study outline — expand with Codex.**

## Learning objective

Understand exactly what our client sends and what must be agreed with the provider before encoding requests.

## Main technical concepts to understand

- ICAP request line, service URI, headers, CRLF framing and header/body boundaries.
- Synthetic encapsulated HTTP metadata: why it does not create a separate HTTP connection.
- Encapsulated section offsets calculated in serialized bytes, not character counts.
- Binary-safe chunking, chunk lengths, normal termination, and content metadata such as filename and MIME type.
- Mandatory protocol fields versus provider-specific headers; Content-Length versus chunk framing.

## Worked example to develop

Show one complete annotated full-body REQMOD request using a harmless synthetic file; verify actual byte offsets and chunk lengths.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D4 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
