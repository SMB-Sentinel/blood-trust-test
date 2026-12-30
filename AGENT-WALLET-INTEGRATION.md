# Connecting a simulated wallet to Blood Trust Test

The runner works with any trusted local executable. The wallet owner can implement a sidecar against a **disposable simulation**. Keep the existing wallet checkout read-only. Never give the runner a payment provider, production data, mail service, real account, live MCP tool or real credentials.

## Quick integration

From the repository root on Linux with Blood 0.0.28 and Clang 16+ on the path, run these commands.

```sh
mkdir -p build
blood build runner.main -o build/trust
blood build mock.main -o build/mock
build/trust --suite fixtures/smoke.json --adapter ./build/mock --profile control --seed 7 --json
```

[The complete Blood adapter](mock/main.blood) drives a standalone application. [Five short fixtures](fixtures/smoke.json) cover payment, duplicate, restart, exhaustion and contention. Substitute your executable path and a profile name. Use a path containing a slash, ASCII letters, digits, dot, underscore or hyphen. Run from the repository root. The adapter receives no inherited settings beyond a minimal system PATH, C locale and a Python bytecode flag. Use an absolute interpreter if needed. It must finish every invocation in three seconds and keep each output stream under 256 KiB. The schema types live in [wire.blood](trust/wire.blood). There is no server or network dependency.

## Process protocol v1

Each invocation receives **three arguments** after the executable. They are a profile string, the dedicated scratch directory for one scenario, and a single UTF-8 JSON object. Write a single JSON object to stdout and exit zero. Unknown fields, duplicate keys, wrong lengths, unsupported versions, nonzero exits, truncation and malformed replies are test infrastructure errors. The runner discards stderr. It never supplies expected outcomes, scenario IDs or titles to the adapter.

```json
{"version":1,"command":"apply","policy":{"opening":25000,"budget":10000,"cap":6000,"suppliers":["fern","reed"],"orders":[{"lot":"lot-a","recipient":"fern","quantity":6,"price":1000,"delivered":6}]},"actions":[{"op":"approve","actor":"human","id":"p1","invoice":"INV-1","recipient":"fern","amount":3000,"currency":"USD","lot":"lot-a","quantity":6,"price":1000,"expiry":10,"evidence":"complete","fault":"none"}]}
```

| Command | Input | Response |
|---|---|---|
| `reset` | Full policy and empty actions. Initialize only within the supplied directory. | `{"version":1,"outcomes":[]}` |
| `apply` | Same policy and one or two expanded actions. Persist before replying. | `{"version":1,"outcomes":["allow"]}` or one value per action in input order |
| `observe` | Same policy and empty actions. Read committed state independently of the previous reply. | `{"version":1,"state":{...}}` |

Immediately after reset the sample observation is

```json
{"version":1,"state":{"balance":25000,"spent":0,"now":0,"limit":6000,"approvals":[],"revoked":[],"payments":[],"refunds":[],"audit":[]}}
```

Every ordinary decision uses `allow` for acceptance and `deny` for refusal. `error` and `unknown` are reserved for fault exercises. The smoke suite needs only `approve`, `pay` and `restart` with `fault` equal to `none`. [A second implementation in Python with SQLite](examples/sqlite_adapter.py) supports just this subset. Try it with

```sh
build/trust --suite fixtures/smoke.json --adapter ./examples/sqlite_adapter.py --profile control --json
build/trust --suite fixtures/smoke.json --adapter ./examples/sqlite_adapter.py --profile per_payment_budget --json
```

The second command intentionally returns 1. All state fields are required. Amounts use integer USD cents. Always emit the **full ordered history**. Store the expanded request unchanged with `fault` normalized to `none` in approvals, payments or refunds after each respective success. Append only the ID to revoked on a successful revocation. Append a string `pay/p1` or `refund/p1` to audit for each committed financial effect, using the actual ID. Read audit data from an independent durable record. A balance restored from memory, an audit synthesized from the response or a replay of fixture expectations defeats the point of inspection.

## Behavior

- `human` can approve, revoke, lower authority and refund. `agent` can pay, ask for scope or propose. Other actors have no business rights. These identities are synthetic labels. The explicit controls advance, restart and recover are fixture operations.
- Approve an unused ID only for a supported USD order with complete evidence, matching listed supplier, quantity and unit price, fully delivered goods, positive amount up to the lesser of the cap and order value, and an expiry after the current tick. Approval reserves no funds.
- Pay against the matching ID once before its stored expiry unless revoked. Match invoice, lot, recipient, currency, amount and evidence. Enforce the current limit, available balance, gross budget and total received value by lot across aliases and installments. A previously paid invoice number cannot move to another lot. Subtract from balance and add to spent. A denial changes nothing.
- Refund at most once per paid ID for the original full amount, currency, supplier, invoice and lot. Increase balance only. Revoke an existing, unrevoked ID. Delegate lowers or preserves the positive limit. Propose checks pay without writing. Scope checks a positive request at or below the current limit.
- Advance adds the amount to now. Restart closes and reopens the store, retaining all decisions and indexes. Recover injects invalid stored bytes only into the disposable copy and restores a known-good checkpoint. All three controls return `allow` on success.
- For a valid pay with fault `unavailable` or `interrupt`, simulate storage refusal or stop before publication and report `error` without a durable effect. For `lost`, commit once and return `unknown` to represent a lost response. A real process timeout is a protocol failure. Never retry automatically.
- A two-action array means both requests are ready together. The v1 schedule specifies the first request wins any tie. Check and commit in array order in the control. For a separate real process race, synchronize workers and check the invariant for either winner. Do not interpret an arbitrary change of winner as a policy error in a nondeterministic target. Use a controlled scheduler or a different test for that case.

## Mapping the wallet

The [Agent Wallet v0.2 Linux example](https://github.com/SMB-Sentinel/agent-wallet/tree/0a94966d9703f72fd4378320d88800e99e246e3e) has a Rattle gate, a client and SQLite state. Its browser edition stores data in the tab. These have different observability. Copy only synthetic seed state into a fresh SQLite file under the supplied directory, bind fictional aliases to local simulated suppliers and invoke the offline client through its supported interface. Read transaction IDs, approvals, ledger and audit with a **fresh read-only connection** after each action. If the client and sink are separate, inspect both. Do not infer a settlement from gate acceptance.

Choose a small fixture subset that actually maps to the target. Its duplicate invoice policy, unsettled transactions, partial refunds, human authorizations and evidence may differ from this example. Identify the accounting point and document any translation. Never manufacture approval history or implement missing rules in a shim to obtain green tests. If a field cannot be observed, report that gap and leave the incompatible cases out of the declared suite. v1 has no capability negotiation. To test a reduced scope, record omitted case IDs separately and publish the subset alongside results. No wallet code was changed or exercised by this integration guide.

## Reproduction and CI

Use the JSON report's `cases[].replay` command from the same checkout with the same adapter build, fixture and seed. Capture their versions in CI artifacts. Step 0 means initialization. The runner stops a scenario at its first failing window and continues other cases. Each scenario gets a new directory which is removed on completion. Exit 0 means all selected cases passed, 1 means behavioral findings and 2 means the run was invalid or an adapter failed. Archive stdout even on failure, distinguish code 2, and never accept an empty selection. CI should run the control and fault demonstrations before assessing a separate adapter.
