# D6 — Response codes and errors

**Study outline — expand with Codex.**

## Learning objective

Understand which cases are technical failures and which require the separate verdict interpretation contract.

## Main technical concepts to understand

- Interim versus final responses; semantics of 100, 200 and 204.
- RFC-defined error codes and safe handling of unknown/vendor-specific statuses.
- Response framing, malformed/truncated responses, connection closure and timeouts.
- Protocol status versus application verdict; technical exception classification.
- Transient/permanent failures, safe retry considerations and replayable content.

## Worked example to develop

Compare several hypothetical exchanges: valid final response, ICAP error, malformed response and transport timeout. Explain what information reaches the business layer.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D6 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
