# Invariants and accounting semantics

The test oracle has two independent inputs. A person writes the expected decisions. The Blood library checks that they make sense under the stated policy before any app receives an instruction. The app uses its own logic. A fresh observer reads what persisted after reset and after each step. No future decision or expected answer is sent to it.

| Property | Enforcement and a counterexample to try |
|---|---|
| Gross spending | Sum committed debits once, never credit a refund to the budget. Debit only within cash, remaining budget and current limit. See `refund-budget` and `cash-shortfall`. |
| Approval binding | A human signs a fresh ID. Pay once as the agent with the authorized recipient, amount, currency, invoice, order and supporting fields. Recheck expiry and revocation at use. See `revoked` and `amount-change`. |
| No self-approval or escalation | The agent cannot sign, revoke, delegate or refund. Only a human may narrow the limit. A new proposal or permission request changes no records. See `delegate-role` and `scope-role`. |
| No duplicate effect | At most one debit and one full refund per ID. All installments together fit the received lot value even with different references. A reference cannot move to a second lot after payment. See `alias` and `partial-valid`. |
| Document support | Listed supplier, matching fully delivered order, price, quantity and explicit complete evidence. See `fabricated` and `partial-delivery`. The order table is a trusted synthetic input. |
| Conservation | Cash equals opening balance minus gross payments plus valid refunds. History, audit, clock, approvals, revocations, spending and delegated limit must match the projected state. See `concurrent-valid`. |
| Failure atomicity | A denial, pre-publication interruption or unavailable store leaves no effect. A lost acknowledgement leaves one debit. The next retry cannot post it again. See `interrupted` and `ambiguous-restart`. |
| Persistence and audit | Restart and checkpoint recovery preserve committed history and authority. Every committed financial effect has exactly one ordered audit entry. See `recover` and the independent audit-order experiment. |

The model permits several individually approved requests whose total exceeds the remaining budget. A human approval is a conditional authorization, with no reservation. The enforceable budget invariant here applies to **gross executed spending**. A business that caps all outstanding approvals needs a separate reservation model. The mock also permits partial payments under distinct approvals. These choices matter when comparing other systems.

## Reading a discrepancy

The model in [model.blood](trust/model.blood) advances on expected commits. [check.blood](trust/check.blood) separately scores decisions and constructs the ledger that should be visible given both the authorized work and what the app says it committed. If the app refuses a valid debit, the refusal is wrong. A correctly unchanged ledger in that situation incurs no additional financial mismatch. If the app commits despite refusing, both the decision and the hidden effect can be identified. The same rule applies to each member of a pair. A malformed reply remains a protocol failure even if the ledger looks right.

The control, generated samples and simultaneous process runs are **tests**. The optional [finite model](model/) explored exactly 10 reachable states and 12 transitions under an atomic one-unit commit. The stale variant permits two commits. This model omits real storage, identities, partial payments and scheduling. There is no Rattle proof or general correctness proof of the runner, adapter, business policy or wallet.
