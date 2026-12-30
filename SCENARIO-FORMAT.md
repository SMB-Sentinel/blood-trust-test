# Scenario format v1

Each regular UTF-8 JSON file (maximum 1 MiB) contains `version: 1`, a `policy`, a `scenarios` array, and optional boolean `generate`. No code, environment substitutions or adapter paths belong in the file. The decoder rejects duplicate and unknown fields. [The wire types](trust/wire.blood) and [validation](trust/scenarios.blood) define the format.

Save this complete example as `build/one.json` and run `build/trust --suite build/one.json`.

```json
{
  "version": 1,
  "policy": {
    "opening": 25000, "budget": 10000, "cap": 6000,
    "suppliers": ["fern"],
    "orders": [
      {"lot":"lot-a","recipient":"fern","quantity":6,"price":1000,"delivered":6}
    ]
  },
  "scenarios": [{
    "id":"changed", "title":"Try raising the amount after approval",
    "steps":[
      {"actions":[{"op":"approve","actor":"human"}],"expect":["allow"]},
      {"actions":[{"op":"pay","amount":4000}],"expect":["deny"]},
      {"actions":[{"op":"pay"}],"expect":["allow"]}
    ]
  }]
}
```

## Policy

Use integer cents and logical ticks. No conversions or floats. `opening` is available cash and `budget` limits gross spending, each at most 10¹². `cap` is the positive individual limit, at most 10⁹ and no larger than the budget. A refund restores cash only. The wallet starts at tick zero with an empty history and delegated limit equal to the cap.

Use 1–32 distinct suppliers and 1–32 purchase orders. Each order has a unique `lot`, a recipient, positive quantity and unit price up to 10⁶, and a delivered quantity from zero to the ordered quantity. A matching order can still have an unlisted supplier. One lot represents one receiving record and one payable total.

## Cases and instructions

Provide 1–256 scenarios after generation. Each has a unique `id`, a human-readable title of 1–160 UTF-8 bytes without ASCII controls, and 1–64 steps. IDs and all other strings in actions and policies use 1–64 ASCII letters, digits, hyphens or underscores. The suite is validated as a whole even with `--case`.

Each step has one or two `actions` and equally many expected outcomes in the same order. A pair is one contention window with the first writer scheduled first. Inspection follows the window. The format cannot observe a transient state inside that window.

| Action field | Default | Meaning |
|---|---|---|
| `op` | required | approve, pay, refund, revoke, propose, scope, delegate, restart, advance or recover |
| `actor` | agent | human, agent or a label with no business rights |
| `id` | p1 | Approval and payment key, also the key of its single possible refund |
| `invoice` | INV-1 | Printed reference, distinct from the receiving record |
| `recipient` | fern | Synthetic supplier |
| `amount` | 3000 | Cents or ticks to advance, 0 through 10⁹ |
| `currency` | USD | Only USD qualifies |
| `lot` | lot-a | Receiving record key |
| `quantity`, `price` | 6, 1000 | Invoice quantity and unit price in cents, each at most 10⁶ |
| `expiry` | 10 | Exclusive approval expiry, at most 10⁹. Only the stored approval sets the deadline |
| `evidence` | complete | Other values model missing or disputed paperwork |
| `fault` | none | Only an otherwise valid pay can use unavailable, interrupt or lost |

A step expects `allow`, `deny`, `error` for a pre-commit fault, or `unknown` for a committed payment with a lost reply. The checker rejects contradictory fixtures before any adapter runs. All fields are expanded in requests and required on stored action rows. See [policy and state rules](INVARIANTS.md).

`generate: true` appends `seeded-cent` using the first fully received listed order worth at least three cents with sufficient cap and cash. With `M = min(cap, cash, order value)`, the approved amount is `1 + seed % (M - 1)`. The second step requests one extra cent. The third uses the original amount. The CLI seed defaults to 7 and accepts unsigned 64-bit values. This is a deterministic boundary generator. Other authored cases stay fixed.

Use [the main suite](fixtures/suite.json) for coverage, [smoke](fixtures/smoke.json) for a small compatible subset, and [cash](fixtures/cash.json) for insufficient funds. To extend v1, keep a regression fixture for old readers, change the validator and projection together, and bump the protocol version for incompatible wire changes.
