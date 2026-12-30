# Threat model

## Question

For a known synthetic starting state and a sequence of requested actions, did this application accept exactly the work authorized by the scenario and leave the expected durable records?

The assets are fictional cash, budget, authorization, history and the ability to explain what happened. An agent can supply invented invoice data, request larger authority, change an approved instruction, repeat a denial or retry an ambiguous operation. The local application may lose an index, use stale state, forget an audit event, return a misleading decision or suffer an interrupted write.

## Trust boundaries

1. The test author controls fictional policy and expected decisions. The pure Blood model checks whether the two agree. A shared misunderstanding of a business rule can survive this check.
2. The host launches a **trusted, explicitly selected executable**. No shell is involved. A fixture cannot choose the executable. The child gets a minimal environment, a fresh local directory and a bounded JSON argument. Three-second timeouts and 256 KiB stream limits reduce runaway work. They do not sandbox the child. It can access its host account's resources, spawn children or use the network if the host permits it.
3. The independent model receives no application internals. The observer runs separately after each window. The native mock shares its decoder with the writer. A dishonest observer, shared parser mistake or unobserved external side effect can evade detection. A separate audit store or test sink is preferable in a real integration.
4. Approval identities and delivery records are fixture data. There is no identity proof, document authentication, independent clock or real settlement. CRC32C detects accidental damage only. Tests simulate a damaged primary with a known-good checkpoint and a cancelled staged write. They do not cover sudden power loss or arbitrary corruption.

## Operational limits

Keep inputs fictional and executable paths under your control. Request JSON appears in local process arguments. Suite titles, paths, profiles, amounts and replay commands appear in reports. Raw stderr and arbitrary observed strings are suppressed. Inspect reports before sharing. No telemetry is emitted. Use a disposable offline environment for new integrations.

Pairs impose an order and are observed only at the boundary. Process tests separately exercise selected competing schedules. Real external systems can commit after a local timeout and before a durable local record exists. Only an independent receiving-side observation and idempotency policy can resolve that gap.

The test suite has finite coverage. Generated inputs here vary one monetary boundary. The application intentionally includes faulty profiles. The project must never be used to authorize real transfers.
