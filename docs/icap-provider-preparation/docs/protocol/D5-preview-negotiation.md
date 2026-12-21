# D5 — Preview negotiation

**Study outline — expand with Codex.**

## Learning objective

Understand the impact of a mandatory preview requirement on P2.S6 and integration testing.

## Main technical concepts to understand

- Full-body scanning versus preview negotiation and why preview introduces additional state.
- Configured preview size, capability discovery and provider compatibility.
- Partial preview, 100 Continue, early final response, ieof and complete preview.
- Boundary cases: empty content and sizes below, equal to and above the preview limit.
- Do not equate an early final response with a confirmed clean file without the provider contract.

## Worked example to develop

Compare full-body, partial-preview continuation, early final and complete-preview flows in a sequence diagram. Identify which bytes are transmitted in each.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D5 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
