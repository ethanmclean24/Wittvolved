from dataclasses import dataclass
from datetime import date, datetime, time
import re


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


@dataclass(frozen=True)
class SampleIdentity:
    identity_id: int
    display_name: str
    role: str


@dataclass(frozen=True)
class ProfileChanges:
    description: str
    tags: tuple[str, ...]
    activity_status: str
    contact_info: str


@dataclass(frozen=True)
class EventFields:
    title: str
    local_date: str
    start_time: str
    location: str

    def validated(self) -> tuple[str, datetime, str]:
        title = self.title.strip()
        location = self.location.strip()
        if not title:
            raise InvalidEvent("title", "Enter an event title.")
        if not location:
            raise InvalidEvent("location", "Enter an event location.")
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", self.local_date):
                raise ValueError
            day = date.fromisoformat(self.local_date)
        except ValueError as error:
            raise InvalidEvent("date", "Enter a valid date in YYYY-MM-DD format.") from error
        try:
            if not re.fullmatch(r"[0-9]{2}:[0-9]{2}(:[0-9]{2})?", self.start_time):
                raise ValueError
            start = time.fromisoformat(self.start_time)
        except ValueError as error:
            raise InvalidEvent("time", "Enter a valid local start time.") from error
        return title, datetime.combine(day, start), location


class AccessDenied(Exception):
    """The selected sample identity may not modify the target club."""


class InvalidEvent(Exception):
    def __init__(self, field: str, message: str):
        super().__init__(message)
        self.field = field


class NotFound(Exception):
    """The selected club or event no longer exists."""


class StorageError(Exception):
    """The application could not access its local data."""
