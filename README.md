# Wittvolved

COMP 353 Team Project. The desktop prototype lets students browse and search fictional campus clubs, view club profiles, and find upcoming events.

## Run locally

Use Python 3.10 or newer on a desktop with Qt support.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src
```

The first launch creates and seeds `wittvolved.db` in Qt's per-user application data directory. Later launches reuse it. Sample event dates are relative to the first launch, so they can age out of the upcoming list. The demo uses one predefined student view in M5. The identity selector and writes are planned for M6.

## M5 walkthrough

1. Start the app and confirm the catalog shows three clubs in name order.
2. Search for ` CHESS `, `hess`, or `games`. Each should return Chess Club. Search for `zzzz` to see the no-match message, then clear the query and search again to restore the catalog.
3. Select Chess Club to see its name, description, tags, activity status, and contact. On a fresh demo database, its earlier upcoming meetup appears first and its past practice is hidden.
4. Select Photography Club to see how a club with no upcoming events is displayed.

Run the walkthrough in a normal desktop session with `python -m src`. Record what you observe in the [M5 desktop acceptance record](evidence/m5-desktop-acceptance.md). That record lists the expected outcomes and screenshot filenames.

## Verify

```sh
python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -p 'test_gui.py' -v
```

The first command runs the full suite, including the Qt test. The second runs the Qt walkthrough by itself with the offscreen platform. Tests use temporary databases and a fixed clock.

- [M5 implementation report](docs/m5-implementation-cycle-1/M5_Wittvolved.pdf)
- [M5 automated verification log](evidence/m5-verification.txt)
- [M5 work item WV-W07](https://github.com/ethanmclean24/Wittvolved/issues/15)
