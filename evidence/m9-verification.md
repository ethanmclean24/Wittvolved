# M9 release-candidate verification

[WV-W11 / issue #19](https://github.com/ethanmclean24/Wittvolved/issues/19) · [Release report](../docs/m9-release-candidate/M9_Wittvolved.pdf) · [README](../README.md)

December 7, 2026. Verified from a fresh remote clone of the published M8 branch at `bdb164ac830629f66806edd1ff8cf26d496d1e67` on macOS 27.2.1 (arm64), Python 3.12.0, SQLite 3.42.0, PySide6 Essentials 6.12.1, and shiboken6 6.12.1. The candidate branch adds documentation and evidence to that revision.

| Check | Observed result |
| --- | --- |
| Clean installation | A new virtual environment installed the pinned dependency and its matching shiboken6 dependency using `python -m pip install -r requirements.txt`. `python -m pip check` found no broken requirements. Git status was clean after verification. |
| Fresh app launch and student view | An offscreen Qt walkthrough invoked the normal application entry point with Qt's app-data lookup redirected to a new temporary folder. The app created its SQLite file and seeded three clubs. Name and tag search, the zero-result message, the club profile, ordered events, and the empty event view all matched the README. |
| Leader view and restart | The walkthrough confirmed editing scope, title validation, profile and tag edits, and one event with the corrected location. A second application process reopened the same isolated database and read the saved values as Sample Student. |
| Native window | The initial command-session launch stopped before opening a window. A retry in the logged-in macOS desktop ran the automated walkthrough on Qt Cocoa with a fresh, isolated SQLite database. Both launches exited 0. Student search and discovery, leader scope and saves, invalid-title feedback, and persistence across processes passed. [Native window after relaunch](screenshots/m9-native-relaunch.png) |
| Regression suite | `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v` exited 0. All 20 tests passed with zero failures or skips, including Qt, SQLite retry, and backup recovery. Qt printed offscreen font and size-hint warnings. |
| Artifact audit | All nine M0–M8 Word/PDF pairs opened. All 103 relative Markdown references in the baseline resolved. The 17 editable diagram archives, 17 PNG exports, and earlier acceptance screenshots were readable. Lucidchart account access was outside this audit. |
| Remote CI | CodeQL passed on the M8 PR at the tested head. This was static analysis. The local test run above provides functional verification. Record the M9 PR check once GitHub runs it. [M8 workflow run](https://github.com/ethanmclean24/Wittvolved/actions/runs/47909673294) |

## SQLite rerun

The README load and stress commands completed using output paths outside the clone. All 1,600 workflows succeeded with zero lock errors. Integrity, foreign-key, write reconciliation, and post-workload write checks passed in every case.

| Run | Workers | Attempts | Mean (ms) | P95 (ms) | Successful workflows/s |
| --- | --- | --- | --- | --- | --- |
| Load | 1 | 100 | 0.768 | 1.304 | 1287.59 |
| Load | 4 | 100 | 3.087 | 11.428 | 1006.89 |
| Stress | 8 | 200 | 5.620 | 26.402 | 1157.44 |
| Stress | 16 | 400 | 15.280 | 88.749 | 502.79 |
| Stress | 32 | 800 | 27.539 | 122.959 | 771.16 |

These measurements reflect the service-layer workload under the tested conditions. Higher worker counts increased p95 even though every write succeeded. The [M8 risk register](../docs/m8-dependability-security/RISK_REGISTER.md) records the residual contention risk and the controlled retry check.

## Release decision

The successful clean install, offscreen and visible Cocoa walkthroughs and restart, tests, and artifact audit support proceeding to review for the fictional-data desktop demo. Teammate review of M9, the M9 Actions result, and verification of the merged commit are pending. Record the actual reviewer and outcome in the PR, then create the annotated `v0.9` tag on the verified merged commit.
