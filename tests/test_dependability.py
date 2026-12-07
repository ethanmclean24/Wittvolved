"""M8 recovery and interrupted-save checks using disposable databases."""

from contextlib import closing
from datetime import datetime
from pathlib import Path
from shutil import copy2
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from src.domain import EventFields, ProfileChanges, StorageError
from src.repository import SQLiteRepository
from src.service import WittvolvedService


NOW = datetime(2030, 1, 10, 10)
EVENT = EventFields("Recovery workshop", "2030-01-15", "18:30", "Library")


class DependabilityTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "wittvolved.db"
        self.repository = SQLiteRepository(self.db)
        self.repository.initialize(NOW)
        self.service = WittvolvedService(self.repository, lambda: NOW)

    def test_blocked_save_preserves_events_and_manual_retry_saves_once(self):
        before = self.service.get_club(1).upcoming_events
        # A second connection holds a real SQLite write lock past the normal timeout.
        with closing(sqlite3.connect(self.db)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            with self.assertRaises(StorageError) as failed_save:
                self.service.create_event(2, 1, EVENT)
            cause = failed_save.exception.__cause__
            self.assertIsInstance(cause, sqlite3.OperationalError)
            error_name = getattr(cause, "sqlite_errorname", None)
            if error_name is None:  # Python 3.10 lacks SQLite error names.
                self.assertEqual(str(cause), "database is locked")
            else:
                self.assertEqual(error_name, "SQLITE_BUSY")
        self.assertEqual(self.service.get_club(1).upcoming_events, before)

        event_id = self.service.create_event(2, 1, EVENT)
        events = self.service.get_club(1).upcoming_events
        self.assertEqual(len(events), len(before) + 1)
        self.assertEqual([event.event_id for event in events if event.title == EVENT.title], [event_id])

    def test_offline_backup_restores_saved_profile_and_event_to_separate_file(self):
        self.service.update_profile(
            2, 1, ProfileChanges("Bring a chess set", ("chess",), "Active", "club@example.org")
        )
        event_id = self.service.create_event(2, 1, EVENT)
        expected = self.service.get_club(1)
        backup = self.db.with_name("wittvolved-backup.db")
        restored = self.db.parent / "restore-check" / self.db.name
        restored.parent.mkdir()
        # Service calls close their connections. Model the runbook's offline copy.
        for suffix in ("-journal", "-wal", "-shm"):
            self.assertFalse(Path(str(self.db) + suffix).exists())
        copy2(self.db, backup)
        self.service.update_event(
            2, event_id, EventFields(EVENT.title, EVENT.local_date, EVENT.start_time, "Quad")
        )
        original_after_backup = self.service.get_club(1)
        self.assertNotEqual(original_after_backup, expected)
        copy2(backup, restored)

        restored_repository = SQLiteRepository(restored)
        restored_repository.initialize(NOW)
        restored_service = WittvolvedService(restored_repository, lambda: NOW)
        self.assertEqual(restored_service.get_club(1), expected)
        with restored_repository.transaction() as connection:
            self.assertEqual([row[0] for row in connection.execute("PRAGMA integrity_check")], ["ok"])
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])

        restored_service.update_event(
            2, event_id, EventFields(EVENT.title, EVENT.local_date, EVENT.start_time, "Student Center")
        )
        events = restored_service.get_club(1).upcoming_events
        self.assertEqual([event.location for event in events if event.event_id == event_id], ["Student Center"])
        self.assertEqual(self.service.get_club(1), original_after_backup)
