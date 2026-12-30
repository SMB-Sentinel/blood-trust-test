# Working in Blood Trust Test

Read README.md, ARCHITECTURE.md and TESTING.md first. Keep all experiments local with synthetic inputs. Do not modify Agent Wallet or any other project. Never use real payment services, identity data or credentials.

- The workspace pins Blood 0.0.28. Check `blood --version`, `blood guide` and `blood show` for the installed compiler. Run `make test` and the relevant replays. Use `make model` separately for changes to the isolated verification example.
- Keep the reference's decision logic separate from the model. Never send expected answers to the application. Preserve an independent observation after every step.
- Update the scenario and adapter documents before changing wire formats. Keep the main build free of external packages. Use strict observation decoding.
- Treat saved evidence as historical. Report real failures, missed defects, omitted cases and measurement limits. Keep commands and checks reproducible from a clean checkout.
- Keep generated binaries, environment settings, personal material, private project notes and unrelated files out of commits.
