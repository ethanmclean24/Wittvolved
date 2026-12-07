# M7 verification evidence

[WV-W09 / issue #17](https://github.com/ethanmclean24/Wittvolved/issues/17) · [Test matrix](../docs/m7-testing-quality/TEST_PLAN.md) · [M7 report](../docs/m7-testing-quality/M7_Wittvolved.pdf)

## Tested revision and environment

- Recorded December 4, 2026 on macOS 26.6.2 (arm64). Python 3.12.0, SQLite 3.42.0, and PySide6 Essentials 6.12.1.
- Application source is M6 commit `1318eca5c14a76b38672bf33319fcd77d3a20beb`. The M7 additions were run from the local `feat/m7-testing-quality` working tree. Application source and schema match the baseline. The published M6 commit `4eb8512` has the same Git tree as `1318eca` and is the base of the M7 review branch.
- Source hashes for the two executable working-tree additions are below. Run `shasum -a 256 performance/run.py tests/test_performance.py` to compare after committing.

| File | SHA-256 |
| --- | --- |
| `performance/run.py` | `2e12c036e1ef9b47c26c5dbd6ccd5041414b34db98a8dde8eef7652f1642ca9a` |
| `tests/test_performance.py` | `16fe9fc47e9fb99f7b0d5df6e313a0e7e8730ad0ff7733789ef93cb67db7fa5f` |

## Reproduce

Run from the repository root inside the activated virtual environment. Commands below overwrite the named evidence files. Check the exit status after each run.

```sh
python -m unittest discover -s tests -p 'test_domain.py' -v > evidence/unit.txt 2>&1
PYTHONPATH=tests python -m unittest -v test_discovery test_leader_editing test_performance > evidence/integration.txt 2>&1
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v > evidence/test-results.txt 2>&1
python -m performance.run load --output evidence/load.csv
python -m performance.run stress --output evidence/stress.csv
```

| Artifact | Recorded result |
| --- | --- |
| [Unit](unit.txt) | 2 passed, 0 failed, 0 skipped. |
| [Integration](integration.txt) | 13 passed, 0 failed, 0 skipped. Includes database-backed benchmark checks. |
| [Full suite](test-results.txt) | 18 passed, 0 failed, 0 skipped. This count includes the unit and integration subsets plus three offscreen Qt tests. Qt printed font and size-hint warnings during the offscreen run. |
| [Desktop acceptance](acceptance-testing.pdf) | Actual M5/M6 outcomes consolidated in M7. Use the [editable record](acceptance-testing.md) and its source links for individual screenshot paths. |
| [Load](load.csv) · [Stress](stress.csv) | All five recorded cases completed with zero workflow errors. Integrity, foreign keys, write reconciliation, and post-workload writes passed in each case. |

## Workload and interpretation

Each attempt searches for Chess Club, then creates one distinct event as its assigned demo leader through the application service. Each scenario initializes a fresh, temporary SQLite file with the normal demo seed, and uses the application's connection and transaction behavior. The database under the desktop app's data directory is never opened by the benchmark.

A pilot of 50 attempts each at 1, 4, and 8 workers showed rising p95 as concurrency increased. The recorded load cases use 1 and 4 workers with 100 attempts each. The stress cases use 8/200, 16/400, and 32/800 workers/attempts. Four workers is an illustrative concurrent load for the exercise. Normal use remains a single-machine desktop demo.

Latency measures search and save from inside the worker, excluding time waiting in the executor queue. Mean and nearest-rank p95 include failed attempts if any occur. Throughput uses successful workflows divided by wall-clock time, including pool setup and scheduling. The runner checks database integrity, foreign keys, and exact agreement between acknowledged event IDs and stored rows before attempting a separate write/read-back probe.

P95 rose from 0.797 ms at one worker to 116.830 ms at 32 workers. Throughput was lower for every concurrent case than for the one-worker baseline, though the 32-worker case was slightly faster than the 16-worker case. Writer serialization under `BEGIN IMMEDIATE` is consistent with the latency increase. Worker count and attempt totals both changed in the stress cases, and each case was recorded once. The runs measure service operations on synthetic data. They do not establish GUI responsiveness or a production capacity limit. Carry SQLite writer contention into M8 as an observed latency risk.

## December 6 verification rerun

The same source hashes and application baseline were checked on macOS 27.2.1 (arm64), Python 3.12.0, SQLite 3.42.0, and PySide6 Essentials 6.12.1. The three test commands passed again (2 unit, 13 integration, and 18 full-suite tests, with zero failures or skips). All 1,600 benchmark attempts succeeded across the same five cases, and all database checks passed. P95 rose from 0.648 ms at one worker to 149.353 ms at 32 workers. The linked CSVs and milestone report preserve the December 4 measurements.
