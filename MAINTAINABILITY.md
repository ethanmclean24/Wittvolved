# Maintaining Wittvolved

| Area | Responsibilities |
| --- | --- |
| `src/__main__.py`, `src/window.py`, `src/edit_dialogs.py`, `src/tag_chips.py` | Launch the app, render the student and leader views, and handle input and feedback. |
| `src/service.py`, `src/domain.py` | Run the use cases, apply role and assignment checks, and validate domain values. |
| `src/repository.py`, `src/schema.sql`, `src/sample_data.py` | Open SQLite connections, scope transactions, enforce constraints, and seed fictional data once. |
| `tests/`, `performance/run.py` | Check rules, SQLite persistence, Qt workflows, dependability, and concurrent service-layer performance. |

Keep role and assignment checks inside the write transaction. Resolve an event's club from the stored record before checking edit permission. Keep profile and tag updates atomic, enable foreign keys on each connection, and use disposable databases in tests. The demo identity selector gives operators access to both fictional roles.

When a behavior changes, link the issue to the applicable requirement or risk, add or update the relevant regression check, and update the README, model, or guide if the change affects it. Run the full suite and inspect skips. For persistence changes, recheck the [backup and restore procedure](docs/m8-dependability-security/BACKUP_RESTORE.md). For changes that could affect service or SQLite performance, rerun both workloads and compare complete results. See the [M8 risk register](docs/m8-dependability-security/RISK_REGISTER.md) for the current demo limits.
