from collections.abc import Callable
from datetime import datetime

from .domain import ClubDetail, ClubSummary, NotFound
from .repository import SQLiteRepository


class WittvolvedService:
    """Provide the student discovery operations used by the desktop GUI."""

    def __init__(
        self, repository: SQLiteRepository, clock: Callable[[], datetime] = datetime.now
    ):
        self.repository = repository
        self.clock = clock

    def search_clubs(self, query: str) -> list[ClubSummary]:
        """Return name-ordered substring matches, or all clubs for a blank query."""
        keyword = query.strip().casefold()
        matches = [
            club for club in self.repository.list_clubs()
            if not keyword or club.matches(keyword)
        ]
        return sorted(matches, key=lambda club: (club.name.casefold(), club.club_id))

    def get_club(self, club_id: int) -> ClubDetail:
        """Return the profile and upcoming events, or raise NotFound."""
        # One clock reading gives every event on this profile the same cutoff.
        now = self.clock()
        record = self.repository.load_club(club_id)
        if record is None:
            raise NotFound("That club is no longer available.")
        profile, events = record
        return ClubDetail(profile, tuple(event for event in events if event.is_upcoming(now)))
