# ICAP provider — Technical preparation

This is a documentation-only learning project to prepare a Java backend developer for a technical discussion with an external ICAP antivirus provider. Its purpose is to understand the technical questions, not administer a meeting.

The supplied D1–D10 documents are starter study outlines. Use [CODEX-KICKOFF.md](CODEX-KICKOFF.md) to expand them into completed study guides. The [original questionnaire](docs/00-provider-questionnaire.md) is preserved as the source of the topics.

## Recommended study sequence

1. Read the [architecture and knowledge map](docs/00-architecture-and-knowledge-map.md).
2. Understand transport dependencies: D1–D2.
3. Understand protocol dependencies: D3–D6.
4. Understand business dependencies: D7–D8, paying particular attention to verdict interpretation.
5. Understand operational dependencies: D9–D10.

## Topic index

- [D1 — Endpoint and network connectivity](docs/transport/D1-endpoint-connectivity.md)
- [D2 — TLS and authentication](docs/transport/D2-tls-authentication.md)
- [D3 — ICAP capabilities](docs/protocol/D3-icap-capabilities.md)
- [D4 — Request format and content transmission](docs/protocol/D4-request-format.md)
- [D5 — Preview negotiation](docs/protocol/D5-preview-negotiation.md)
- [D6 — Response codes and errors](docs/protocol/D6-response-codes-errors.md)
- [D7 — Antivirus verdict contract](docs/business/D7-antivirus-verdict-contract.md)
- [D8 — Content restrictions and scanning policy](docs/business/D8-content-restrictions.md)
- [D9 — Performance and connection management](docs/operational/D9-performance-connections.md)
- [D10 — Testing and validation](docs/operational/D10-testing-validation.md)

No client implementation, meeting agenda, forms, minutes, action registers, or post-meeting workflow are required. Provider-specific facts remain unknown until confirmed by that provider.
