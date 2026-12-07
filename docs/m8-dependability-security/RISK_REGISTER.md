# M8 risk register

[WV-W10 / issue #18](https://github.com/ethanmclean24/Wittvolved/issues/18) · [M8 verification](../../evidence/m8-verification.md)

Ratings apply to the local fictional-data demo and reflect engineering judgment. Likelihood runs from 1 (rare) to 5 (almost certain). Impact runs from 1 (negligible) to 5 (severe). Multiply them for priority: low 1–4, medium 5–9, high 10–19, critical 20–25. Initial ratings assume the listed controls are absent. The owner column names the engineering responsibility for each risk.

| ID / risk | Cause and consequence | Initial L × I | Priority / owner | Residual L × I | Status and next action |
| --- | --- | --- | --- | --- | --- |
| R-01 Unauthorized edits | A student or unassigned leader submits a write and changes another club's records. | 4 × 4 = 16 | High / application service | 1 × 4 = 4 | Mitigated for the tested sample identities. Keep the denial checks. |
| R-02 Partial or invalid writes | A failed tag insertion leaves a partially saved profile, or an event update leaves invalid data or changes its club. | 3 × 4 = 12 | High / persistence and service | 1 × 4 = 4 | Mitigated in the tested cases. Keep rollback, event validation, and club association tests. |
| R-03 Writer contention | Simultaneous saves wait on SQLite's writer lock. A long wait delays a save or returns an error. | 4 × 3 = 12 | High / persistence | 3 × 3 = 9 | Open. A manual retry passed after the held lock cleared. Concurrent use still raises latency. |
| R-04 Local data loss | Deletion or storage failure removes the only copy of saved edits. | 2 × 5 = 10 | High / demo operator | 2 × 4 = 8 | Partially mitigated when a backup exists. Keep dated copies on separate storage. Edits after the snapshot remain at risk. |
| R-05 Demo identity selection | Any local operator selects Sample Leader and can act as that demo identity. | 5 × 2 = 10 | High / application design | 5 × 2 = 10 | Intentional limitation of the fictional demo. Real identities require authentication before any expanded deployment. |
| R-06 Exposure of real data | Someone substitutes real names or contact details, which then appear in the app, backups, or screenshots. | 3 × 4 = 12 | High / demo operator | 2 × 4 = 8 | Keep inputs and evidence fictional. The application does not enforce this policy. |

| Risk / traceability | Control or decision | Verification |
| --- | --- | --- |
| R-01 · BR-03, BR-06, NFR-WV-01 | Check role and assignment inside the write transaction. Event editing uses the event's stored club. The UI hides unrelated edit controls. | Denied profile/create/update tests preserve the database snapshot. The Qt walkthrough checks both ineligible views. |
| R-02 · BR-04–05, NFR-WV-02–03 | Group profile and tag writes in a transaction. Validate event fields, preserve the event's club, and enable SQLite foreign keys. | Forced tag insertion failure rolls back. Invalid event writes preserve data. The event round trip retains its ID and club. |
| R-03 · FR-WV-06, WV-W09 | SQLite serializes writers. The service surfaces a failed save and the user can retry after the writer clears. | The M8 test forces a real lock timeout, confirms no event change, then saves exactly one event on retry. See M7 timings for the performance cost. |
| R-04 · NFR-WV-02 | Use a manual offline database backup and verify a separate restore copy. | Restored profile and event matched the snapshot. Integrity and foreign-key checks passed, and a later edit to the copy left the original intact. |
| R-05 · BR-06–07, C-WV-01 | Use selectable sample identities for the course demo. | The existing Qt walkthrough switches roles. The selector intentionally accepts both sample identities without credentials. |
| R-06 · BR-07, C-WV-01 | Use fictional seed data and inputs. Review evidence before sharing it. | The M8 drill uses disposable fictional records. Existing desktop evidence uses the demo identities. |

Recommended scope for M9 is the local fictional-data demo. Any expansion to real accounts or data requires a separate design and review. Teammate review and release acceptance are pending.
