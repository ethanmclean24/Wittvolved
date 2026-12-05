from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ClubSummary:
    club_id: int
    name: str
    tags: tuple[str, ...]

    def matches(self, keyword: str) -> bool:
        return keyword in self.name.casefold() or any(
            keyword in tag.casefold() for tag in self.tags
        )


@dataclass(frozen=True)
class ClubProfile:
    club_id: int
    name: str
    description: str
    tags: tuple[str, ...]
    activity_status: str
    contact_info: str


@dataclass(frozen=True)
class Event:
    event_id: int
    title: str
    starts_local: datetime
    location: str

    def is_upcoming(self, now: datetime) -> bool:
        return self.starts_local >= now


@dataclass(frozen=True)
class ClubDetail:
    profile: ClubProfile
    upcoming_events: tuple[Event, ...]


class NotFound(Exception):
    """The selected club no longer exists."""


class StorageError(Exception):
    """The application could not open or read its local data."""
