# D10 — Testing and validation

**Study outline — expand with Codex.**

## Learning objective

Understand how to validate provider compatibility without assuming that mock tests constitute real antivirus validation.

## Main technical concepts to understand

- Unit tests versus socket integration tests versus real-provider interoperability.
- Embedded Java mock server, standalone server process and optional real-server Docker environment.
- Deterministic mock responses versus actual antivirus inspection.
- Non-production endpoint, authorized harmless EICAR testing, and sanitized provider wire examples.
- What a passing mock suite proves and what remains unproven about real provider compatibility.

## Worked example to develop

Compare the same clean/infected/error scenarios across mock integration and an authorized provider test environment; describe what evidence each would establish.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D10 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
