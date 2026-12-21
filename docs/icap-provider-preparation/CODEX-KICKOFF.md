# Codex kickoff — ICAP provider technical knowledge project

## Goal

Expand this supplied starter project into a self-contained learning reference for a senior Java backend developer preparing to discuss an enterprise antivirus ICAP service with its external provider. The output must primarily explain the technical points, their relationship to our Java ICAP client, and why they matter. This is not a meeting-management project.

Use the existing structure of README.md, AGENTS.md, the architecture map, ten D-number outlines grouped by layer, and the unchanged original questionnaire. Work inside the extracted project's directory. Do not modify the existing client repository.

## Scope

Only Markdown and SVG files. Do not create an application, a Maven build, executable code, test implementation, standalone mock server, Docker, scripts, meeting agenda, answer capture form, minutes, action tracker, decision log or workflow to collect responses. A short set of conceptual self-check questions with explanations is welcome.

Baseline: Java 17/Maven client, business/protocol/transport layers, REQMOD, plain TCP, configurable preview and embedded Java mock server. OPTIONS discovery, TLS/ICAPS and real-server testing remain learning topics, not new MWE deliverables. mTLS is a possible future provider requirement only.

## S1 — Learn the architecture first

Expand docs/00-architecture-and-knowledge-map.md into a clear orientation (400–600 words). Explain the separation of business, protocol and transport, the external provider boundary, and how the operational constraints span those layers. Show the difference between protocol requirements, provider-specific contracts and client design decisions. Link the D1–D10 documents and existing SVG. Preserve current MWE scope and the original questionnaire.

## S2 — Expand each of the ten learning documents

Use the technical topics and worked-example prompts already supplied in the outlines. Aim for 600–900 words per topic, adjusted to complexity. Each chapter should follow this organization:

1. **What to understand** — definitions and a concise theory explanation from our client/server perspective.
2. **How it works** — step-by-step flow, wire example or schematic when appropriate. For protocol examples, show what the Java client sends and what the provider returns.
3. **Why it matters to our client** — relevant client responsibility, dependencies, configuration, possible changes and failure scenarios. Reference established roadmap IDs when useful without creating new roadmap steps.
4. **Main technical alternatives and implications** — compare realistic possibilities (e.g. direct TCP vs TLS, full-body vs preview, standard status vs vendor verdict). Explicitly label examples and alternatives as hypothetical.
5. **What is provider-specific** — refer to the corresponding original D-number questions and briefly explain why each matters; do not create answer templates or invent answers.
6. **Key takeaways and self-check** — a compact recap and 3–5 conceptual questions with short reasoned answers.
7. **References** — primary sources and cited sections for material technical claims.

Avoid generic Java tutorials. Assume the reader understands Java, Maven, sockets at a conceptual level and enterprise development, but needs to become comfortable with ICAP details and provider integration. Do not duplicate unrelated technical material across chapters; cross-link relevant chapters.

## S3 — Build the visual and technical references

Add static SVG diagrams under docs/reference/diagrams/ for ICAP vs ICAPS, TLS trust and optional mTLS, transport/protocol/business request flow, preview negotiation, and verdict handling. Keep the provider a separate network endpoint. HTTP encapsulation is data carried in an ICAP exchange, not a second connection.

Add docs/reference/02-wire-examples.md with annotated synthetic OPTIONS, full-body REQMOD, preview continuation/early final, and representative final/error responses. Calculate byte offsets and chunk sizes from the actual serialized example. Explain CRLF, encapsulated sections, terminating chunks and valid preview states. Use synthetic hostnames such as icap.example.invalid and harmless sample bytes. Distinguish RFC rules from vendor conventions and do not claim these are provider messages.

Add docs/reference/03-concept-glossary.md as a compact cross-linked reference for key terms (ICAP, ICAPS, REQMOD, RESPMOD, OPTIONS, Allow: 204, ISTag, preview, ieof, verdict, truststore, keystore, timeouts, fail-closed and interoperability). Avoid duplication with full chapters.

## S4 — Check knowledge consistency

Cite RFC 3507 and, where relevant, authoritative TLS specifications and official Java documentation. Verify technical claims and distinguish standards from provider-specific behavior. If source access is unavailable, state what could not be verified and avoid ungrounded claims. Label client assumptions, hypothetical examples and provider unknowns. Never include confidential details, actual provider traffic, production endpoints, keys or credentials. Do not connect to or scan any provider system.

Check cross-links, SVG readability, illustrative byte framing and consistent scope. Summarize the main knowledge areas and the suggested study order in README.md, linking any new reference documents.

## Acceptance criteria

- Ten substantial, understandable chapters address D1–D10, not meeting administration.
- All main technical questions in the preserved questionnaire are covered by explanations or explicit pointers to chapter content.
- Theory, how it works, client implications, alternatives and provider-specific unknowns are distinguishable.
- Diagrams and annotated examples explain the relevant mechanisms.
- Protocol response and antivirus verdict meanings remain distinct; mock behavior is not generalized to the real provider.
- No invented provider facts; references verified where possible.
- All relative links resolve and SVGs are valid.
- No application implementation, build/test/configuration artifacts, agenda, meeting logistics or answer tracking.

Start by reading README.md and AGENTS.md, then expand the starter outlines in place. Deliver the completed documentation project and a brief list of what to study first. The intent is technical understanding, not a record of what happens during the meeting.
