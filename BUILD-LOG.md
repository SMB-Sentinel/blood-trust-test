# First build log

## 30 December 2026

We started with a simple question. If a program says it refused a payment, what would the books say? The answer shaped the first version. Each step has an expected decision, then a fresh process reads the committed records.

### Getting Blood running

The earlier examples used 0.0.27. GitHub had 0.0.28 available. We checked the Linux SDK against its published SHA-256 and kept the compiler, store and guides together. A small project passed type checking immediately. Native linking failed because the machine had GCC and no Clang. A user-local Clang 19.1.7 fixed that. A 0.0.28 SDK installed with the included script later built and ran the project from a clean source archive with an empty cache and Blood offline.

A fixed array of strings did not expose the vector method `contains`. Declaring the small allowlists as `Vec<str>` made the type checker happy. The built-in `blood guide`, `blood show` and `blood map` commands saved guessing at API names. The initial broad VM target also selected four mock tests that need native effects. All four were refused by the VM. The tests now run natively and a file-scoped command runs the pure checks separately. The initial lint suggestion to simplify a search loop was applied.

### The first useful failure

Two approved requests for $60 and $50 each looked reasonable. One version read the same starting budget twice and spent $110. It gave us a short demonstration with a clear business consequence. The other planted faults also failed the first suite, and the reference passed 49 cases.

That was too easy to treat as the answer. A fresh reviewer wrote a second, incomplete application. Three faulty variants all passed the 49 cases. No one had asked whether an agent could issue a refund, whether refund details could change, or whether an approval could arrive already expired. We added eight challenges. The reviewer also spotted that the original cash constraint made an insufficient-cash test unreachable. A separate fixture now runs out of cash before the budget.

### Problems in the checker itself

- JSON defaults were useful when writing cases. They also let a read-back row containing only the word `pay` inherit apparently correct values. We now require every stored field before accepting the observation.
- Initially the checker could accept a fixture that marked a valid instruction denied or attached a fault to an unauthorized payment. It now checks every expected outcome, rejects unsafe arithmetic inputs before generation and has negative controls for both kinds of mistake.
- A lost duplicate index showed up on the retry. Counting only the restart step missed the recovery context. Recovery counts now include subsequent steps in the case.
- Treating both requests as one reply could hide a write after a reported denial. Each action now contributes independently to the expected ledger. A regression test checks both a real refusal and a concealed write.
- An independent observer moved each approval deadline one tick early. The first report identified the row but omitted the changed field. The current report identifies the field and shows expected and observed integers.
- The SQLite developer inferred the word `deny` correctly on the first try. We added it explicitly to the integration guide. Its successful subset remains five cases.

### What to teach the next coding agent

Start with the pinned SDK and compile a tiny native program before working on the domain. Check the SDK's method signatures and record defaults. Keep a strict boundary between optional authoring fields and mandatory observations. Pass compact typed values by read borrow, clone at an ownership boundary and run both test engines where supported. Show a fresh developer one complete exchange and one failure. Measure first-attempt correctness separately from eventual success.

The native mock, pure checker, SQLite trial and finite model were built separately. The timings include many process launches and disk writes. No language speed comparison or conclusion about production suitability follows from this exercise.
