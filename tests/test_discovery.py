from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.domain import NotFound, StorageError
from src.repository import SQLiteRepository
from src.service import WittvolvedService


NOW = datetime(2030, 1, 10, 10)


class DiscoveryIntegrationTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "demo.db"
        self.repository = SQLiteRepository(self.path)
        self.repository.initialize(NOW)
        self.service = WittvolvedService(self.repository, lambda: NOW)

    def test_catalog_and_search(self):
        for query, expected in {
            "": ["Chess Club", "Hiking Club", "Photography Club"],
            "  ": ["Chess Club", "Hiking Club", "Photography Club"],
            " CHESS ": ["Chess Club"],
            "hess": ["Chess Club"],
            "games": ["Chess Club"],
            "zzzz": [],
        }.items():
            with self.subTest(query=query):
                self.assertEqual([club.name for club in self.service.search_clubs(query)], expected)

    def test_profile_has_all_five_fields(self):
        profile = self.service.get_club(1).profile
        self.assertEqual(
            (profile.name, profile.description, profile.tags, profile.activity_status, profile.contact_info),
            ("Chess Club", "Play casual games and learn new openings.", ("games", "strategy"),
             "Active", "chess@example.org"),
        )
        with self.assertRaises(NotFound):
            self.service.get_club(999)

    def test_upcoming_order_exact_now_and_club_scope(self):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.executemany(
                "INSERT INTO event (club_id, title, starts_local, location) VALUES (?, ?, ?, ?)",
                [(1, "Exact start", NOW.isoformat(), "Library"),
                 (1, "Same start", NOW.isoformat(), "Quad"),
                 (1, "Just passed", "2030-01-10T09:59:59", "Library")],
            )
        clock_calls = []
        service = WittvolvedService(self.repository, lambda: clock_calls.append(NOW) or NOW)
        events = service.get_club(1).upcoming_events
        self.assertEqual(clock_calls, [NOW])
        self.assertEqual(
            [event.title for event in events],
            ["Exact start", "Same start", "Beginner Chess Meetup", "Open Chess Night"],
        )
        self.assertEqual((events[0].starts_local, events[0].location), (NOW, "Library"))
        self.assertEqual(service.get_club(3).upcoming_events, ())

    def test_reopening_keeps_existing_data_and_seed_dates(self):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("UPDATE club SET description = 'Existing edit' WHERE club_id = 1")
        later = datetime(2040, 2, 10)
        reopened = SQLiteRepository(self.path)
        reopened.initialize(later)
        service = WittvolvedService(reopened, lambda: NOW)
        self.assertEqual(service.get_club(1).profile.description, "Existing edit")
        self.assertEqual(len(service.search_clubs("")), 3)
        self.assertEqual(service.get_club(1).upcoming_events[0].starts_local.year, 2030)

    def test_concurrent_initialization_seeds_once(self):
        path = self.path.with_name("new.db")
        with ThreadPoolExecutor(max_workers=2) as workers:
            futures = [workers.submit(SQLiteRepository(path).initialize, NOW) for _ in range(2)]
            for future in futures:
                future.result()
        with closing(sqlite3.connect(path)) as connection:
            self.assertEqual(connection.execute("SELECT count(*) FROM club").fetchone(), (3,))
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_failed_seed_rolls_back_and_can_be_retried(self):
        path = self.path.with_name("failed.db")
        repository = SQLiteRepository(path)
        with patch("src.repository.seed", side_effect=sqlite3.IntegrityError("test failure")):
            with self.assertRaises(StorageError):
                repository.initialize(NOW)
        with closing(sqlite3.connect(path)) as connection:
            self.assertEqual(
                connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall(),
                [],
            )
        repository.initialize(NOW)
        self.assertEqual(len(repository.list_clubs()), 3)
