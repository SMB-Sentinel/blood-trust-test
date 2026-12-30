# Local purchasing simulator

This Blood 0.0.28 application exercises fictional approvals, payments and refunds. It imports the wire types from `trust`. The permission checks, arithmetic, execution index, storage and fault handling live here. No request transfers money or contacts a service. The caller supplies the actor and the logical clock advances only by instruction. Neither identity nor time is independently verified.

## Run the tests

From the repository root with Blood and LLVM on your path, run

```sh
blood check mock
blood test mock
blood lint mock
mkdir -p build
blood build mock.main -o build/mock
python3 mock/test_contention.py -v
```

Blood tests exercise the decisions and storage protocol in memory. The last command uses Python 3's standard library on Linux, with a local filesystem that supports `flock` and readable `/proc/<child-pid>/fd` entries for the test's own children. It starts two real copies of the built application in a temporary directory. The parent holds the ledger lock until both processes have it open and then releases them. A fresh process checks that the ledger matches both replies.

The three tests submit a duplicate payment, two payments competing for a budget, and two distinct payments that together exactly fit the budget. Either process can go first. These schedules exercise the control under local contention. They cannot establish safety for every interleaving, filesystem or deployment.

## Process contract

Call `build/mock PROFILE DIRECTORY REQUEST_JSON` once per request. Supply a private scratch directory per run and use the same profile and policy throughout. The JSON schema lives in [wire.blood](../trust/wire.blood). Money is in cents and the version is 1.

- `reset` takes no actions. It initializes a new ledger or resets a valid ledger for the same policy and profile. It never clears a directory.
- `apply` takes one or two actions and returns their outcomes in order. Each successful write commits separately, so the first action can survive a failure of the second.
- `observe` takes no actions. It acquires a shared lock and reads the persisted projection without updating it. The observer shares the application’s storage parser, so an independent ledger would provide stronger evidence for a real integration.

The application writes one JSON response to standard output on success. Bad requests, incompatible storage and real I/O failures cause a nonzero exit. Ordinary permission failures produce `deny` with no change to business records.

| Profile | Behavior |
| --- | --- |
| `control` | Checks the current ledger and commits in order. |
| `forget` | A simulated restart clears the index of executed payments while leaving the history intact. |
| `budget` | Skips the cumulative budget check. Balance, lot and per-payment limits still apply. |
| `amount` | Skips the comparison of the requested payment amount with the approval amount. |
| `race` | Two payments in one request see the same starting gross spend for the budget check. Their other checks see the current ledger. |

The paired `race` case is deterministic. Separate invocations still acquire the file lock, including when this profile is selected.

## Storage and failure model

Writers hold an exclusive lock on `mock.lock`. The application writes a sibling file, flushes it, atomically renames it to `mock-ledger.json` and flushes the parent directory. A CRC32C checksum detects accidental record corruption. It offers no protection against someone who can replace the ledger and recompute its checksum.

An authorized payment with fault `unavailable` returns `error` before staging. Fault `interrupt` writes half the candidate bytes to a staging file and aborts before rename, also returning `error`. Fault `lost` commits the payment before returning `unknown`. The next attempt reloads the ledger from disk.

The `recover` exercise saves a checked snapshot to `mock-recovery.json`, replaces the primary with a single opening brace, verifies that the normal reader rejects it, and restores the checked snapshot by rename. If this exercise stops partway through, an observer can read the valid checkpoint and the next writer completes restoration. This fallback requires the primary to be either the exact simulated damage or the matching original snapshot. Other corruption fails closed.

These are controlled failures. The tests do not cut power, kill the application mid-system-call, restore an arbitrary damaged ledger, or exercise an external payment processor. The checkpoint exists only during the recovery exercise.
