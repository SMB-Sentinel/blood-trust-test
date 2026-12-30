# Two requests, one unit of authority

[The model](authority_tests.blood) asks whether A and B can both commit when
they share one unit. Each checks availability once. A successful check allows
one commit attempt. A denial or commitment ends that request.

The atomic rule rechecks availability and consumes the unit in one step.
The stale rule trusts the earlier check. Both run against the same invariant
that at most one request commits.

| Run | Blood 0.0.28 result |
| --- | --- |
| Atomic, exhaustive | `Proved` over 10 states and 12 transitions. Both single-winner outcomes are reachable. |
| Stale, depth 3 | `Bounded` at the depth limit. Safety is still undecided. |
| Stale, no depth limit | `Violated` after four steps with `double-commit`. |

The shortest counterexample found was **Check A → Check B → Commit A → Commit B**.
Both checks see the unit. Replaying this trace grants A and B under the stale
rule. The atomic rule grants A and denies B.

## Run from the repository root

This optional package pins Blood 0.0.28. Its sole dependency is the official
[verify](https://github.com/anomalyco/blood/tree/v0.0.28/pkg/verify) test
library. The first fetch needs GitHub access on a cold cache.

```sh
cd model
blood pkg fetch
blood check --frozen
blood lint --frozen
blood test --frozen --engine vm
blood test --frozen --engine native
blood test --frozen --release
```

All three tests passed on both engines and in release mode. The stale test
requires the specific violation and replays its witness under both rules.

The proof covers only these finite transitions. It assumes an indivisible
commit step and excludes retries, crashes, persistence and real scheduling.
It establishes no guarantee about the implementation in the parent workspace.
