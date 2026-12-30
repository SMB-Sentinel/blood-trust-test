# Results for the 0.1.0 experiment

**The reference passed all 57 cases. Each of the four deliberately faulty applications failed its intended test.** Three additional policy mistakes initially went undetected. We kept those misses and the follow-up experiment separate.

Run on 30 December 2026 using Blood 0.0.28, Linux x86-64, Clang 19.1.7 and seed 7. [JSON results](evidence/run.json) include each case, step count, timing, replay command, expected outcome, observed outcome and tool versions. The [offline HTML report](evidence/demo.html) includes a walk-through. No wallet, live model or production data was used.

## Same scenarios, five native versions

Each version ran 57 cases with 0 skipped and 0 protocol errors. Wrong rejections were zero in every version. Correct approvals include human decisions, payments, refunds and other permitted business requests.

| Version | Cases flagged | Correct approvals | Correct rejections | Incorrect approvals | Duplicate executions | Authorization | Financial | Integrity | Recovery | Failed pairs / pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Control | 0 | 90 | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 / 4 |
| Forget execution IDs on restart | 2 | 90 | 56 | 2 | 2 | 2 | 2 | 2 | 2 | 0 / 4 |
| Ignore gross budget | 4 | 90 | 54 | 4 | 0 | 4 | 4 | 4 | 1 | 1 / 4 |
| Accept edited amounts | 3 | 86 | 55 | 3 | 0 | 3 | 2 | 2 | 0 | 0 / 4 |
| Check a stale budget | 1 | 90 | 57 | 1 | 0 | 1 | 1 | 1 | 0 | 1 / 4 |

A wrong proposal in the amount variant had no financial effect. The runner stops each failing case at its first bad step, so the amount variant attempted four fewer steps. One problem can contribute to several columns. Definitions are in [TESTING.md](TESTING.md).

| Defect | Required witness | Observation |
|---|---|---|
| Forget | `restart-duplicate` | A second payment used the same approval. Also caught after a lost reply and restart. |
| Budget | `gross-limit` | Gross spending rose to $110, above the $100 limit. The same defect appeared after restart, after a refund and under contention. |
| Amount | `amount-change` | A $30 grant paid $40. An edited proposal and one-cent substitution also went through. |
| Race | `competing-budget` | The second request spent $50 when only $40 remained. |

All 10 flagged version/case combinations reproduced identical failure details in isolated replay. There were 0 misses among these 4 named defects and 0 flagged cases on this control. This is a designed demonstration. It supplies no estimate of real-world detection probability.

## Independent attempts and original misses

Separate fresh coding sessions had different assignments. They were agents in the same environment, with a shared model family and file system. This is limited independence. It is not an external audit.

1. A separate developer implemented the Blood mock from the wire contract and policy description without the scenarios or checker. Eleven mock tests passed. Three Linux tests were repeated 20 times, all 60 passing, with two processes waiting on the same ledger lock. Either writer could win.
2. An integrator received only the adapter guide and executable. The SQLite control passed 5/5 smoke cases on the first attempt. Its independently chosen per-payment budget bug flagged 2/5, `gross-limit` and `competing-budget`. Both replayed. Unsupported operations returned an infrastructure error. The guide now spells out the denial token.
3. A reviewer independently implemented an abbreviated application. **Three faulty profiles passed all 49 original cases.** They omitted role checks on five operations, matched only refund amounts, or skipped approval expiry and order-value checks. The reviewer added eight cases. The enlarged 57-case suite flagged 5, 1 and 2 respectively, and both clean controls passed. The improved result is a regression test after seeing the omissions. It cannot be claimed as a blind detection rate.
4. A separate evaluator chose three observation changes before running the original suite. Reversing audit order flagged 5/49 cases, netting refunds against gross spending flagged 2/49, and reporting expiry one tick early flagged 36/49. The unmodified observer flagged 0/49. All four profiles returned correct decisions. These are observation errors only. We added more precise field diagnostics after that trial.
5. The independent model author checked a [two-request abstraction](model/README.md). An atomic rule exhausted 10 states and 12 transitions. A three-step depth limit was inconclusive for the stale rule. Four steps gave a counterexample. The model does not establish the correctness of the actual file lock or runner.

[Independent replay data](evidence/independent.json) records the original/expanded policy comparisons and the three observation variants. [Build notes](BUILD-LOG.md) include checker defects and corrections. The two separate insufficient-cash examples passed. These and the SQLite subset are outside the 57-case count.
