from collections.abc import Callable
from datetime import datetime
from sqlite3 import Connection

from .domain import (
    AccessDenied, ClubDetail, ClubSummary, Event, EventFields, NotFound, ProfileChanges,
    SampleIdentity,
)
from .repository import SQLiteRepository


class WittvolvedService:
    """Provide discovery and authorize club maintenance for sample identities."""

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

    def list_identities(self) -> list[SampleIdentity]:
        return self.repository.list_identities()

    def can_edit_club(self, actor_id: int, club_id: int) -> bool:
        """Offer a UI hint. Each save checks the current assignment again."""
        with self.repository.transaction() as connection:
            return self._assigned_leader(connection, actor_id, club_id)

    def _assigned_leader(self, connection: Connection, actor_id: int, club_id: int) -> bool:
        return self.repository.identity_scope(connection, actor_id, club_id) == ("leader", True)

    def _require_assignment(self, connection: Connection, actor_id: int, club_id: int) -> None:
        if not self._assigned_leader(connection, actor_id, club_id):
            raise AccessDenied("Only a leader assigned to this club can make changes.")

    def _require_club(self, connection: Connection, club_id: int) -> None:
        if not self.repository.club_exists(connection, club_id):
            raise NotFound("That club is no longer available.")

    def events_for_edit(self, actor_id: int, club_id: int) -> tuple[Event, ...]:
        """Return all events, including past events, for an assigned leader."""
        with self.repository.transaction() as connection:
            self._require_club(connection, club_id)
            self._require_assignment(connection, actor_id, club_id)
            return self.repository.list_events(connection, club_id)

    def update_profile(self, actor_id: int, club_id: int, changes: ProfileChanges) -> None:
        """Apply FR-WV-05 after checking the leader's current assignment."""
        with self.repository.transaction(write=True) as connection:
            self._require_club(connection, club_id)
            self._require_assignment(connection, actor_id, club_id)
            self.repository.save_profile(connection, club_id, changes)

    def create_event(self, actor_id: int, club_id: int, fields: EventFields) -> int:
        """Create a validated event for an assigned club under FR-WV-06."""
        with self.repository.transaction(write=True) as connection:
            self._require_club(connection, club_id)
            self._require_assignment(connection, actor_id, club_id)
            return self.repository.insert_event(connection, club_id, *fields.validated())

    def update_event(self, actor_id: int, event_id: int, fields: EventFields) -> None:
        """Apply FR-WV-06 while preserving the event's club."""
        with self.repository.transaction(write=True) as connection:
            # BR-03: authorize against the stored club within the write transaction.
            club_id = self.repository.event_club(connection, event_id)
            if club_id is None:
                raise NotFound("That event is no longer available.")
            self._require_assignment(connection, actor_id, club_id)
            self.repository.save_event(connection, event_id, *fields.validated())
