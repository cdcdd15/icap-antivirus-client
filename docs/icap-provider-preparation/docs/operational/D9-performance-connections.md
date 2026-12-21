# D9 — Performance and connection management

**Study outline — expand with Codex.**

## Learning objective

Understand operational constraints that influence future P7 design without implementing performance features.

## Main technical concepts to understand

- Connect timeout, read timeout and end-to-end scan duration are different concerns.
- One connection per scan versus persistent connections and concurrency limits.
- Overload, throughput, backpressure and provider-side scanning limits.
- Retry policy, duplicate scanning work and content replayability.
- Relationship between client resource usage and provider service capacity.

## Worked example to develop

Walk through a slow response, unavailable service and concurrent scans; explain which configuration or client responsibility may be affected.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D9 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
