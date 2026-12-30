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

## One execution

```mermaid
sequenceDiagram
    participant F as Fixture
    participant R as Blood runner
    participant M as Pure policy model
    participant A as Local adapter
    participant L as Disposable ledger
    F->>R: Policy, actions, expected decisions
    R->>M: Validate the entire suite
    loop Each selected scenario in a fresh directory
        R->>A: Reset with policy
        A->>L: Initialize
        R->>A: Observe initial state
        A->>L: Read committed projection
        A-->>R: Initial state
        loop One or two actions
            R->>A: Apply without expected answers
            A->>L: Attempt authorized effects
            A-->>R: Outcome for each action
            R->>A: Observe in a fresh process
            A->>L: Read committed projection
            A-->>R: State and audit history
            R->>M: Compare decisions, history and balances
            M-->>R: Findings or expected next state
        end
    end
```

## Extension points

The [process driver](cli/adapter.blood) launches a reviewed executable. The [native implementation](mock/main.blood) and [SQLite example](examples/sqlite_adapter.py) show two paths to the same contract. A new adapter can inspect a disposable local database or a mock tool sink without coupling the driver to the implementation. It must surface unsupported work as an error or explicitly restrict the suite before the run.

For a native integration, the pure library expects validated input. `trust.validate` checks a complete authored suite. When `generate` is enabled, append the case returned by `trust.generate` before validation as the [runner](cli/main.blood) does. `trust.initial` and `trust.inspect` check reset. Give `trust.assess` one validated step, a same-length vector of checked decision tokens, and a state from `trust.decode_observation`. Stop at the first finding for that scenario. The library has no implicit filesystem, clock or network access.

The decision oracle is the combination of explicit fixture outcomes and the compiled purchasing rules. A stricter business policy requires a corresponding policy change in [the model](trust/model.blood). No runtime expression language, arbitrary code in JSON or general purpose policy interpreter is included.
