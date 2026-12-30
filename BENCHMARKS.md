# Local timings

Run `make bench` from the project root. This builds release binaries, then runs `python3 scripts/demo.py --repeat 5`. Use `--seed N` to change the generated case. Read [the retained measurements](evidence/benchmark.json) or the new `reports/benchmark.json`.

On 30 December 2026 the Linux x86-64 environment used Blood 0.0.28, Clang 19.1.7 and Python 3.12.14. The runner used seed 7. Other evaluation work shared the machine.

| Version | Minimum ms | Median ms | Maximum ms | Equivalent repeats after first |
|---|---:|---:|---:|---:|
| Control | 843.5 | 856.3 | 858.6 | 4/4 |
| Forget | 851.0 | 879.5 | 924.5 | 4/4 |
| Budget | 894.9 | 912.9 | 1159.0 | 4/4 |
| Amount | 834.4 | 865.6 | 874.4 | 4/4 |
| Race | 813.9 | 852.6 | 895.4 | 4/4 |

The clock is monotonic. One sample times fixture reading, generation, validation, process startup for each operation and observation, local disk writes, checking and directory cleanup for 57 scenarios. It excludes compilation, initial CLI parsing, final JSON rendering, Python report generation and the optional model. Each version ran five consecutive times without a separate warm-up. A run matches if counts and ordered case IDs, executed step counts and findings match. Elapsed times are excluded.

A total of 1,425 scenario executions repeated the same inputs. They are not independent accuracy trials. No CPU pinning or cache control was used. The amount variant terminates some cases earlier, and filesystem costs dominate a process-heavy design. These small-sample timings do not compare languages, models or production capacity. The saved file includes hashes of the measured binaries and default suite.
