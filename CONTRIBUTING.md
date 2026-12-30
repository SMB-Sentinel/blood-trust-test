# Contributing

Use the [pinned toolchain](README.md) and run `make test`. For policy changes, include one legitimate case and one deliberate violation. Show the old failure and the new result. Keep synthetic inputs small and reproducible with a single CLI command.

- Separate the oracle from the application. The mock imports wire types only. An adapter may translate and observe, but must not quietly enforce missing application rules.
- Keep cases versioned. Do not reorder the original independent experiment without updating its replay and explaining the comparison. Store new benchmark evidence separately from historical evidence.
- Check generated HTML locally when changing presentation. Escape fixture text. Do not introduce network assets, live accounts or telemetry.
- Document unsupported behaviors and skipped cases. Identify whether each claim comes from tests, a model or a proof. Include build and seed information.
- Use [the security guidance](SECURITY.md) for sensitive findings.

Contributions are under the repository's [MIT license](LICENSE).
