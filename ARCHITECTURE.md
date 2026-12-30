# Architecture

A test compares three things at every boundary. The fixture states the permitted outcomes. A short-lived local process attempts the work. A second invocation inspects the durable ledger. The runner projects the expected effects itself and checks the ledger even after denial, lost response, restart or a simulated crash.

| Layer | Responsibility | Separation |
|---|---|---|
| JSON cases | Explicit examples plus seed-based synthetic boundary values | No executable commands or file paths in a case |
| trust | Data types, validation, independent state transitions and invariant checks | Pure Blood library with no host capabilities |
| runner | Drives processes, isolates state, records evidence and replay | Sends instructions without the expected answers |
| mock | Fictional accounting with durable records and controlled faults | Uses wire types only, owns its own decision logic |
| Reports | JSON, narrative and comparison across versions | No global trust score |

One or two requests constitute a step. A pair describes a deterministic contention window. The control commits in serial order and the stale-read experiment checks gross spending against one starting balance while keeping other checks current. A state check after each window detects partial effects and lost updates. This schedule cannot certify general concurrent safety.

The observer boundary makes inspection independent of the business response. An adapter that fabricates the whole projection can still fool a run. A real integration should read a separate ledger or instrument a mock sink. Keep the control application and seeded defects isolated from the application under evaluation.
