# Wittvolved

COMP 353 Team Project. Students can discover fictional campus clubs and upcoming events. Assigned club leaders can update club profiles and events.

## Run locally

Use Python 3.10–3.15 and a desktop that supports the pinned PySide6 Essentials wheel in `requirements.txt`. The clean-checkout verification used Python 3.12 on macOS (arm64).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src
```

The first launch creates and seeds `wittvolved.db` in Qt's per-user application data directory. Later launches reuse it. Sample event dates are relative to the first launch, so they can age out of the upcoming list. The identity selector switches between two fictional demo identities. Sample Leader is assigned to Chess Club.

## Student walkthrough

1. Start the app and confirm the catalog shows three clubs in name order.
2. Search for ` CHESS `, `hess`, or `games`. Each should return Chess Club. Search for `zzzz` to see the no-match message, then clear the query and search again to restore the catalog.
3. Select Chess Club to see its name, description, tags, activity status, and contact. On a fresh demo database, its earlier upcoming meetup appears first and its past practice is hidden.
4. Select Photography Club to see how a club with no upcoming events is displayed.

## Club leader walkthrough

1. Select **Sample Leader** and open Chess Club. Use **Edit profile** to update its description, tags, activity status, and contact information.
2. Select **Add event**. Try saving with an empty title and a location, then enter a title and save with a future date and time. Select the new event and use **Edit selected event** to change its location.
3. Open Hiking Club as Sample Leader. Editing controls are unavailable. Switch to **Sample Student**, reopen Chess Club, and confirm the profile and the single event with its updated location.
4. Quit and relaunch the app, then reopen Chess Club as Sample Student to verify the saved changes. Record your observations in the [M6 desktop acceptance record](evidence/m6-desktop-acceptance.md).

## Verify

```sh
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -p 'test_gui.py' -v
```

The first command runs the full suite. The second runs just the Qt walkthroughs. Both use the offscreen platform. Tests use temporary databases and a fixed clock.

## M7 quality evidence

Run the workload from the repository root after activating the virtual environment.

```sh
python -m performance.run load --output evidence/load.csv
python -m performance.run stress --output evidence/stress.csv
```

Each scenario uses a disposable SQLite database. The benchmark measures catalog search and event creation through the application service.

- [M7 implementation report](docs/m7-testing-quality/M7_Wittvolved.pdf)
- [M7 requirements-to-test matrix](docs/m7-testing-quality/TEST_PLAN.md)
- [Evidence and reproduction commands](evidence/README.md)
- [M7 work item WV-W09](https://github.com/ethanmclean24/Wittvolved/issues/17)

## M8 dependability

- [M8 dependability and security report](docs/m8-dependability-security/M8_Wittvolved.pdf)
- [Backup and restore the demo database](docs/m8-dependability-security/BACKUP_RESTORE.md)
- [M8 risk register](docs/m8-dependability-security/RISK_REGISTER.md)
- [M8 verification](evidence/m8-verification.md)

## Release candidate

The local demo uses one SQLite file and two selectable fictional identities. Keep real accounts and records outside the demo. Concurrent SQLite saves can wait or fail if another writer holds the lock. The [backup and restore guide](docs/m8-dependability-security/BACKUP_RESTORE.md) covers manual recovery to a saved copy.

- [M9 release-candidate report](docs/m9-release-candidate/M9_Wittvolved.pdf)
- [Clean-checkout verification](evidence/m9-verification.md)
- [Maintainer guide](MAINTAINABILITY.md)

## Earlier milestones

- [M6 implementation report](docs/m6-implementation-cycle-2/M6_Wittvolved.pdf)
- [M6 automated verification log](evidence/m6-verification.txt)
- [M6 work item WV-W08](https://github.com/ethanmclean24/Wittvolved/issues/16)
- [M5 implementation report](docs/m5-implementation-cycle-1/M5_Wittvolved.pdf)
- [M5 desktop acceptance record](evidence/m5-desktop-acceptance.md)
