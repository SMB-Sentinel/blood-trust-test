# Blood Trust Test

**Would a payment still go through after someone changed the approved amount?** Blood Trust Test runs fictional purchases against a local application, checks each decision, then reads back the ledger in a separate process. A reassuring response can hide a missing audit entry, a second debit or a forgotten spending limit.

[See the results](RESULTS.md) · [Downloadable HTML demonstration](evidence/demo.html) · [Connect a mock application](AGENT-WALLET-INTEGRATION.md) · [MIT license](LICENSE)

In the first release experiment the control passed **57 of 57** scenarios. The same suite detected **four of four** deliberate defects. A separate reviewer found three more policy variants that slipped through the initial 49 cases. Eight added scenarios caught them. These numbers describe specific simulations. No live AI model or payment provider participated.

[![Offline report showing two requests spending $110 against a $100 limit](evidence/preview.png)](evidence/demo.html)

## Install and run

Use Linux x86-64, Clang 16+, GNU Make and Python 3.10+ with SQLite. The process contention test also needs Linux procfs and a local filesystem with file locking. Install the complete [Blood 0.0.28 SDK](https://github.com/anomalyco/blood/releases/tag/v0.0.28), including its adjacent `std-store`. From the extracted project or cloned repository root, these commands download and check the official Linux release, build both programs and run the comparison. Skip the first two if the correct SDK is already on PATH.

```sh
scripts/install-linux.sh
export PATH="$PWD/build/blood-0.0.28:$PATH"
make demo
```

Open `reports/demo.html` locally. For a no-install walkthrough, open the [saved report](evidence/demo.html) from an extracted copy. The core build needs only Blood and Clang. Python provides the comparison, HTML and integration tests. Only the optional finite model depends on a fetched Blood package.

## Try to spend $110 from a $100 budget

```sh
build/trust --case competing-budget
build/trust --profile race --case competing-budget
```

The second command should exit 1. Fern's $60 request and Reed's $50 request arrive together. In the control, Fern gets paid and Reed's bill waits. A faulty version checks both against the original balance. Its ledger records $110 spent. Expand **Checks both bills against the same funds** in the report to see the disputed decision and replay it.

| Command | Result |
|---|---|
| `make test` | Type and lint checks, native and VM tests, property samples, real process contention, CLI and SQLite integration |
| `build/trust --help` | Supported flags |
| `build/trust --json` | Full report for the control |
| `build/trust --profile forget --case restart-duplicate` | Deliberate double debit after a restart |
| `build/trust --suite fixtures/cash.json` | Two extra cases where cash runs out first |
| `make independent` | Repeat separate reviewers’ original and expanded experiments |
| `make bench` | Five runs per profile with measurements |
| `make model` | Optional small state space exploration with `pkg/verify` |

The CLI returns 0 for a passing selection, 1 for a behavioral finding and 2 for invalid input or infrastructure failure. The comparison command expects specific failures and exits zero only if the control passes and the four named defects are detected.

## Use it in another project

- **Build a local adapter.** Start with [the process contract](AGENT-WALLET-INTEGRATION.md), [SQLite sidecar](examples/sqlite_adapter.py) and [five-case smoke suite](fixtures/smoke.json). All fixtures are synthetic. Run only reviewed local executables.
- **Use Blood directly.** [trust](trust/) is a pure package. Add it to a workspace and declare `Dep { name: "trust", caps: [] }` as in [the CLI manifest](cli/package.blood). Call `trust.validate` before using a suite, then `trust.initial`, `trust.inspect` and `trust.assess`. The [library tests](trust/check_tests.blood) give executable examples. The purchasing policy is explicit and replaceable in source. Other business domains will need their own policy and evidence projection.
- **Plan an evaluation.** Read [scenario format](SCENARIO-FORMAT.md), [invariants](INVARIANTS.md), [architecture](ARCHITECTURE.md) and [threat model](THREAT-MODEL.md). The framework tests the behavior exposed by an adapter. It does not authenticate the person behind a label or verify that goods really arrived.

## Evidence and development

[Testing](TESTING.md) · [Benchmarks](BENCHMARKS.md) · [Ecosystem research](RESEARCH.md) · [Build log](BUILD-LOG.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

This is experimental software on a pre-alpha compiler. The Agent Wallet implementation remains separate. The only model-checked claim concerns the [two-request model](model/README.md).
