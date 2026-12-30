# Testing and replay

Use [the install steps](README.md) from the repository root. The standard tests use only local fixtures. After installing the SDK the core runs with `BLOOD_OFFLINE=1`. Optional package fetching and the installer need access to GitHub. Never run an untrusted adapter.

```sh
make test
make demo
make independent
make model
```

- `make test` type-checks, lints and runs 24 native Blood tests. It repeats 13 pure library tests on the VM. Two seeded tests each get an additional 64-case sweep, explicitly skipping unseeded tests that already ran. It builds release executables, runs three two-process Linux tests and eight Python integration tests. The latter exercise all five native profiles, replay every failure, run the cash and SQLite suites and check malformed input, redaction and misleading observations.
- `make demo` writes `reports/demo.html` and `reports/run.json`. Both are local. `make bench` adds timing samples. The stored [evidence](evidence/) is a snapshot and is never overwritten by these commands.
- `make independent` runs two experimental external adapters, rebuilding the original 49-case selection from the first 48 authored cases, their five original orders and the generated case. The permission adapter uses an intentionally simplified file model. The observer adapter changes only the projection. See [results](RESULTS.md) for why the original misses matter.
- `make model` uses a separate package and lock. It tests the optional [verify model](model/README.md). The main project requires no external Blood packages.

To rerun without Blood's verdict cache, prefix the test command with `BLOOD_NO_VERDICT_CACHE=1`. To target one seeded property, run `blood test trust/check_tests.blood --engine vm --seed 7`. The Blood testing seed is separate from the CLI fixture generator seed.

## Reproduce a behavioral failure

```sh
build/trust --profile race --seed 7 --case competing-budget --json
```

Expect exit 1, one executed case, 56 filtered cases and a finding for the second payment at step 3. The app reported `allow` where `deny` was expected. Its gross spending was 11,000 cents against 10,000 authorized cents. Run without `--json` for a narrative. For a clean comparison substitute `--profile control`.

## How to read the numbers

The CLI JSON has a version, runner and compiler identifiers, adapter path and profile, suite path, seed, elapsed microseconds, counts and a `cases` array. Each case has ID, title, replay, elapsed microseconds, checked step count and findings. Each finding includes step, rule, expected and observed. Steps are one-based with zero for initialization. A bracketed action index starts at zero. A replay assumes a build at `build/trust`, the original working directory, unchanged files and the same profile. Separate comparison reports store hashes of the native binaries and suite. Preserve an external adapter's revision with its results.

| Metric | Unit |
|---|---|
| executed, failed, skipped | Selected scenarios attempted, those with any finding and scenarios excluded by the case filter. Impossible or empty selections fail. Unsupported adapter operations are errors. |
| correct / incorrect approvals and rejections | Business replies of allow or deny compared to ordinary allow or deny expectations. An incorrect approval means allow when deny was expected. Setup, clock, restart, recovery and fault outcomes are excluded. Missing or different response kinds still cause findings. |
| duplicates | Payment IDs and refund IDs repeated beyond the first within their respective lists. A retry denied before execution counts zero. |
| authorization | Windows with a denied request allowed, unauthorized history changes, excess delegation or revocation discrepancies. |
| financial | Windows with a cash, spending, budget, payment, refund or duplicate mismatch. |
| integrity | Observations with any state discrepancy, including missing or reordered audit entries and changed approval fields. Includes initial-state mismatches. |
| recovery | Failed behavioral windows at or after a fault, restart or recovery in that case. This indicates timing, not causation. |
| concurrent / concurrent_failures | Two-action windows assessed and those with findings. True process contention tests are reported separately. |
| protocol_errors | Failed calls or malformed adapter responses. Exit 2 takes precedence. A run with protocol errors must never be counted as defect detection. |
| elapsed_us | Monotonic microseconds for the case or suite. See [method](BENCHMARKS.md). |

A behavioral finding ends that case. A valid run may have fewer executed actions in a failing version. Categories overlap. The demo counts a known defect only if its designated scenario records a wrong payment approval. The integration tests also require the exact set of affected cases. No aggregate rating is calculated.

## CI

The [workflow](.github/workflows/tests.yml) runs the pinned installer, tests, comparison and separate model on GitHub-hosted Ubuntu 26.04 x64 for pushes and pull requests.

If a run stays queued with no runner assigned, open [Local simulations](https://github.com/SMB-Sentinel/blood-trust-test/actions/workflows/tests.yml) and choose **Run workflow** on the same branch. Select the Ubuntu 24.04 option to try the other image. Both paths execute the same checks. The 15-minute timeout applies to execution. It cannot clear a job waiting for a runner.

In downstream CI run the target command directly and retain its exit code, JSON output, fixture and adapter build ID. Do not run third-party executables with secrets.
