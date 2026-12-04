from datetime import datetime, timedelta
import unittest

from src.domain import ClubSummary, Event


class DiscoveryRulesTest(unittest.TestCase):
    def test_keyword_matches_name_or_tag_only(self):
        club = ClubSummary(1, "Chess Club", ("Games",))
        self.assertTrue(club.matches("hess"))
        self.assertTrue(club.matches("games"))
        self.assertFalse(club.matches("library"))

    def test_event_cutoff_includes_exact_start(self):
        start = datetime(2030, 1, 10, 10)
        event = Event(1, "Chess", start, "Library")
        self.assertTrue(event.is_upcoming(start - timedelta(seconds=1)))
        self.assertTrue(event.is_upcoming(start))
        self.assertFalse(event.is_upcoming(start + timedelta(microseconds=1)))
