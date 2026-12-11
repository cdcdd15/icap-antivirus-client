# Implementing the ICAP client roadmap

## Source of truth

Start with the [minimal working example roadmap](docs/08-minimal-working-example-roadmap.md) and read the linked handoff for the step you are implementing. P3.S1 is specified inline under P3. Follow the 13 retained steps in order and preserve their identifiers. Use the broader architecture documents for background. The reduced roadmap and its handoffs define implementation scope and acceptance.

## Working through a step

1. Inspect the working tree, existing code, and earlier step dependencies. Preserve unrelated changes and reuse existing code and tests that meet the handoff.
2. Implement the current step through its normal entry point. Keep public interfaces and dependencies limited to what the roadmap requires. Keep later work in its assigned step.
3. Add the tests required by the handoff and run its Maven verification command from the repository root. Resolve failures before reporting the step complete.
4. Report the step ID, changed files, commands run, actual results, and any blocker. Mark verification as pending if it could not run.

## Implementation boundaries

- Use one Java 17 Maven module. Put production code in `src/main/java`, tests and the embedded server in `src/test/java`, and test fixtures in `src/test/resources`.
- Keep scan orchestration and verdict mapping in the business layer, ICAP message framing and exchange state in the protocol layer, and sockets, timeouts, and connection lifecycle in transport.
- Use REQMOD over plain TCP and carry synthetic HTTP headers inside ICAP. Keep preview disabled by default. Validate the full-body exchange before enabling the preview integration scenarios.
- Preserve binary bytes and close file and connection resources on success and failure. Apply the scripted verdict contract in [P3.S6](docs/roadmap/P3.S6-antivirus-scan-orchestration.md). Surface technical failures separately from scan results and fail closed on unrecognized responses.
- Keep deferred methods, TLS, frameworks, extra modules, standalone server packaging, real antivirus, and Docker outside this implementation.

## Tests and completion

- Write permanent JUnit 5 unit tests with each P2 step and for P1.S5 configuration and P3.S6 verdict interpretation. Use independently authored wire fixtures and in-memory streams for protocol unit tests. Surefire runs `*Test` classes.
- Use Failsafe `*IT` classes in P3.S7 to exercise the production scan API with a JUnit-managed Java server on a dynamically assigned loopback port. The server fixtures parse and script messages independently of production codecs.
- Deliver the minimal root README with the prerequisites, configuration, and reproduction commands. Run `mvn clean verify` for final acceptance, check that both Surefire and Failsafe reports show tests executed, and verify every item in the [completion checklist](docs/08-minimal-working-example-roadmap.md#completion-criteria).
