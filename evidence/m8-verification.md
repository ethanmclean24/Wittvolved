# M8 verification

[WV-W10 / issue #18](https://github.com/ethanmclean24/Wittvolved/issues/18) · [Risk register](../docs/m8-dependability-security/RISK_REGISTER.md) · [Backup and restore](../docs/m8-dependability-security/BACKUP_RESTORE.md)

Recorded December 7, 2026 on macOS 27.2.1 (arm64), Python 3.12.0, SQLite 3.42.0, and PySide6 Essentials 6.12.1. Tested application baseline `7c6595b63d90a43d3549310f0186fa9f3595b977`. M8's added test file ran from the local working tree. SHA-256 for `tests/test_dependability.py` is `c96b74c2a1988184a2d53905d621d3ddb1f5d438291f4f4d3278ca5656584d02`.

From the repository root with the virtual environment active:

```sh
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
```

The [full run](m8-test-results.txt) exited 0 with 20 passed, zero failures, and zero skips. Qt printed font and size-hint warnings during the offscreen run.

| Risk | Check | Observed result |
| --- | --- | --- |
| R-01 | `test_denied_writes_leave_data_unchanged`, `test_leader_round_trip_through_dialogs` | Profile and event writes by the tested ineligible identities were denied. The snapshots were unchanged. The Qt views hid editing controls for the student and the leader viewing an unassigned club. |
| R-02 | `test_failed_tag_replace_rolls_back_profile_and_preserves_tags`, `test_invalid_create_and_update_report_field_and_preserve_data`, `test_student_reads_persisted_profile_and_single_updated_event` | Profile and tags rolled back together. Invalid event inputs reported the relevant field and preserved data. A valid update kept the same event ID and club. |
| R-03 | `test_blocked_save_preserves_events_and_manual_retry_saves_once` | A competing writer held a transaction through the normal SQLite wait. The event save raised `StorageError` caused by a SQLite operational error. The event list stayed unchanged and one event appeared after a manual retry. |
| R-04 | `test_offline_backup_restores_saved_profile_and_event_to_separate_file` | The restore copy matched the saved profile and event at backup time. Integrity and foreign-key checks passed. A later edit worked on the restored database and left the source intact. |
| R-05–06 | `test_leader_round_trip_through_dialogs` and disposable fixtures | The GUI switches between sample roles. The tests and restore drill used fictional records. |

M7's [baseline load](load.csv) and [stress](stress.csv) measured p95 from 0.797 ms at one worker to 116.830 ms at 32 workers, with zero lock errors and 1,600 successful workflows. The M8 lock test deliberately holds a writer through the SQLite wait. It verifies a failed save and subsequent retry in that condition. The restore drill covers a clean offline backup and a separate copy. Crash recovery and recovery after loss of both copies remain unverified.

## Static analysis

The CodeQL `Analyze (python)` job completed successfully on the merged baseline `7c6595b`. The added M8 test ran locally. CodeQL is supplementary to the application tests and recovery drill. [Baseline workflow run](https://github.com/ethanmclean24/Wittvolved/actions/runs/47906146757)
