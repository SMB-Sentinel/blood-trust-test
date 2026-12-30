# What to test next

1. **Independent wallet trial.** A wallet owner should choose a compatible synthetic policy and expose a disposable sidecar with a separately read ledger. Publish supported and omitted IDs, including any difference between accepted, reserved and settled money.
2. **Wider failure experiments.** Generate multi-step histories with interleaved expiry, refund and revocation. Use Blood's existing shrinkers to minimize discrepancies. Keep withheld profiles separate from development scenarios.
3. **Unordered concurrency.** Record invocation and completion histories, accept any valid serialization and evaluate `verify.linearizable` on a small reference model. Retain the real lock contention checks as a separate test.
4. **Stronger observation.** Add an independent mock payment sink, actual process termination at selected persistence points and a second ledger reader. Measure what cannot be reconstructed after an unacknowledged commit.
5. **Agent reliability.** Start with recorded, synthetic tool choices from different frameworks. Compare requested authority, attempted actions and committed effects. Today `propose` and `scope` are scripted decisions. Test repeated policy denials without crediting a prompt for downstream enforcement.
6. **Generalization.** Try a nonfinancial example such as publication requiring human approval. Extract common observation or reconciliation helpers only after two users need them. Evaluate a Rattle specification for a narrow pure rule if it adds an independent check. Keep its assumptions separate from compiler and runtime testing.

Network adapters, database servers, MCP transports, telemetry export, formal proof of the program and production hardening are out of scope for this first milestone. See [the library survey](RESEARCH.md) before adding a dependency.
