# D8 — Content restrictions and scanning policy

**Study outline — expand with Codex.**

## Learning objective

Identify provider policy details that determine content acceptance, not merely successful transmission.

## Main technical concepts to understand

- File size and type restrictions; distinction between transfer limits and inspection limits.
- Archives, nested archives, encrypted/password-protected files and inspection limitations.
- Skipped versus fully inspected content; impact on a clean decision.
- Content adaptation/disinfection versus inspection only; implications for the original bytes.
- Data retention and confidentiality as provider dependencies.

## Worked example to develop

Compare a normal file, oversized file and unsupported/encrypted archive; explain what a fail-closed client needs to know in each case.

## Connection to our ICAP client

Explain the consequences for the appropriate architectural layer, client configuration, protocol/business behavior and existing roadmap steps. Separate provider-dependent behavior from our current MWE assumptions.

## Provider-specific points to clarify

Use the D8 questions in the [original questionnaire](../00-provider-questionnaire.md). Explain why each matters and what alternative provider behavior would mean for the client. Do not invent provider answers.

## Check your understanding

Conclude with a short recap and 3–5 technical self-check questions with explanations, not meeting-management fields.
