"""AC-WV-05–06 and NFR-WV-01–03 against temporary SQLite databases."""

from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from src.domain import AccessDenied, EventFields, InvalidEvent, NotFound, ProfileChanges, StorageError
from src.repository import SQLiteRepository
from src.service import WittvolvedService


NOW = datetime(2030, 1, 10, 10)
PROFILE = ProfileChanges("Drop in on Fridays", ("board games", "beginners"), "Active", "club@example.org")
EVENT = EventFields("Chess workshop", "2030-01-15", "18:30", "Library")


class LeaderEditingTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "test.db"
        self.repository = SQLiteRepository(self.path)
        self.repository.initialize(NOW)
        self.service = WittvolvedService(self.repository, lambda: NOW)

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as connection:
            return list(connection.iterdump())

    def test_student_reads_persisted_profile_and_single_updated_event(self):
        self.service.update_profile(2, 1, PROFILE)
        event_id = self.service.create_event(2, 1, EVENT)
        self.service.update_event(
            2, event_id, EventFields(EVENT.title, EVENT.local_date, EVENT.start_time, "Student Center")
        )
        reopened = SQLiteRepository(self.path)
        reopened.initialize(NOW)
        student_view = WittvolvedService(reopened, lambda: NOW).get_club(1)
        profile = student_view.profile
        self.assertEqual((profile.club_id, profile.name), (1, "Chess Club"))
        self.assertEqual(
            (profile.description, profile.tags, profile.activity_status, profile.contact_info),
            (PROFILE.description, PROFILE.tags, PROFILE.activity_status, PROFILE.contact_info),
        )
        events = [event for event in student_view.upcoming_events if event.title == EVENT.title]
        self.assertEqual(len(events), 1)
        self.assertEqual((events[0].event_id, events[0].location), (event_id, "Student Center"))
        self.assertEqual(events[0].starts_local, datetime(2030, 1, 15, 18, 30))
        self.assertNotIn(event_id, [e.event_id for e in self.service.get_club(2).upcoming_events])

    def test_denied_writes_leave_data_unchanged(self):
        before = self.snapshot()
        for actor, club, event in [(1, 1, 1), (2, 2, 4), (999, 1, 1)]:
            for method, args in [
                (self.service.update_profile, (actor, club, PROFILE)),
                (self.service.create_event, (actor, club, EVENT)),
                (self.service.update_event, (actor, event, EVENT)),
            ]:
                with self.subTest(actor=actor, operation=method.__name__):
                    self.assertFalse(self.service.can_edit_club(actor, club))
                    with self.assertRaises(AccessDenied):
                        method(*args)
                    self.assertEqual(self.snapshot(), before)

    def test_invalid_create_and_update_report_field_and_preserve_data(self):
        before = self.snapshot()
        cases = [
            ("title", EventFields(" \t ", EVENT.local_date, EVENT.start_time, EVENT.location)),
            ("location", EventFields(EVENT.title, EVENT.local_date, EVENT.start_time, "")),
            ("date", EventFields(EVENT.title, "2030-02-30", EVENT.start_time, EVENT.location)),
            ("time", EventFields(EVENT.title, EVENT.local_date, "24:00", EVENT.location)),
        ]
        for field, event in cases:
            for method in (self.service.create_event, self.service.update_event):
                with self.subTest(field=field, operation=method.__name__):
                    with self.assertRaises(InvalidEvent) as error:
                        method(2, 1, event)
                    self.assertEqual(error.exception.field, field)
                    self.assertEqual(self.snapshot(), before)

    def test_failed_tag_replace_rolls_back_profile_and_preserves_tags(self):
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("""
                CREATE TRIGGER reject_tag BEFORE INSERT ON club_tag
                WHEN NEW.tag = 'reject'
                BEGIN SELECT RAISE(ABORT, 'simulated failure'); END
            """)
        before = self.snapshot()
        with self.assertRaises(StorageError):
            self.service.update_profile(2, 1, ProfileChanges("Changed", ("reject",), "", ""))
        self.assertEqual(self.snapshot(), before)

    def test_leader_can_correct_past_event_and_student_then_sees_it(self):
        self.assertEqual([identity.role for identity in self.service.list_identities()], ["student", "leader"])
        past = self.service.events_for_edit(2, 1)[0]
        self.assertEqual(past.title, "Chess Practice")
        self.assertFalse(past.is_upcoming(NOW))
        with self.assertRaises(AccessDenied):
            self.service.events_for_edit(2, 2)
        with self.assertRaises(NotFound):
            self.service.update_event(2, 999, EVENT)
        self.service.update_event(
            2, past.event_id, EventFields(past.title, "2030-01-11", "17:00", past.location)
        )
        self.assertEqual(self.service.get_club(1).upcoming_events[0].event_id, past.event_id)
