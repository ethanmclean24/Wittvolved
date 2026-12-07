# Back up and restore the demo database

Wittvolved stores fictional records in `wittvolved.db` in Qt's per-user application data directory. On macOS, look under `~/Library/Application Support/Wittvolved/`. If the directory differs, run this from the repository root in the activated virtual environment to print the location the app uses:

```sh
python -c 'from PySide6.QtCore import QCoreApplication, QStandardPaths; app = QCoreApplication([]); app.setApplicationName("Wittvolved"); print(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))'
```

## Make a backup

1. Quit all instances of Wittvolved and close any database viewer using the file. Confirm `wittvolved.db` exists and there are no matching `-journal`, `-wal`, or `-shm` files. If any remain, stop and keep the files together for investigation.
2. Copy `wittvolved.db` to a separate folder with a dated name, such as `wittvolved-2026-12-07.db`. Keep it outside the Git repository. Store a copy on a separate device if you need protection from drive loss.

## Verify and restore

1. Copy the backup to a new, empty verification folder as `wittvolved.db`. Open only this copy in a SQLite viewer and run `PRAGMA integrity_check;` and `PRAGMA foreign_key_check;`. Expect one `ok` row from the first and zero rows from the second. Confirm the expected club and event records are present, then close the viewer.
2. To restore into the app, quit all instances again. Keep the current database and any companion files together in a separate folder as a fallback. Copy the verified database into Wittvolved's app data directory as `wittvolved.db`.
3. Reopen Wittvolved and check the expected profile and event. If you cannot find the event in the student view, check its date or open the assigned leader's event list. An event can age out of the upcoming list while remaining in the database.

The automated drill restores into a separate location and verifies saved edits, integrity, foreign keys, and a subsequent write to the restored copy. It demonstrates recovery to the backup date. It leaves post-backup edits and interrupted writes outside the recovery guarantee. [M8 verification](../../evidence/m8-verification.md)
