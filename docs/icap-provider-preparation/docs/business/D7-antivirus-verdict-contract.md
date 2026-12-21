# D7 — Antivirus verdict contract

**Study outline — expand with Codex.**

## Learning objective

Be able to explain why an apparently successful ICAP exchange may still be unsafe to accept.

## Main technical concepts to understand

- Protocol success versus actual inspection result; do not infer CLEAN from 200 or 204 alone.
- Potential locations of vendor verdict information: ICAP headers, encapsulated HTTP status/headers or body.
- Clean, infected, blocked, skipped, incomplete and engine-unavailable scenarios.
- Client fail-closed policy versus provider fail-open behavior.
- Synthetic mock contract versus confirmed real-provider semantics and adapter responsibility.

## Worked example to develop

Compare clearly hypothetical response examples for clean, infected and unknown outcomes; map only those whose semantics are explicitly established in the example.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D7 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
