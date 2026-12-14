# Docker ICAP server roadmap

Follow the [Docker implementation guide](../../09-standalone-mock-and-docker-server.md#docker-icap-server-with-clamav).

1. Pin compatible c-icap, antivirus modules, and ClamAV versions. Create the Compose stack with a private scanner, loopback ICAP endpoint, persistent signatures, and readiness checks.
2. Verify full-body REQMOD with benign and harmless antivirus test fixtures. Record the observed verdict contract and scanner failure behavior.
3. Probe the exposed ICAP endpoint directly using the Python REQMOD probe. Compare responses with scanner logs and document startup, troubleshooting, and teardown.
