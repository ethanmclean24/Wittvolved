import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

from .domain import ClubProfile, ClubSummary, Event, ProfileChanges, SampleIdentity, StorageError
from .sample_data import seed


class SQLiteRepository:
    """Read discovery records and manage the local SQLite database."""

    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def _connection(self):
        try:
            with closing(sqlite3.connect(self.path)) as connection, connection:
                connection.row_factory = sqlite3.Row
                connection.execute("PRAGMA foreign_keys = ON")
                yield connection
        except (OSError, sqlite3.Error, ValueError) as error:
            raise StorageError("Could not access the local database.") from error

    @contextmanager
    def transaction(self, *, write: bool = False):
        """Use one snapshot, locking out other writers before write decisions."""
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield connection

    def initialize(self, now: datetime) -> None:
        """Create and seed a new database atomically, or reopen existing data."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise StorageError("Could not create the local data directory.") from error
        with self.transaction(write=True) as connection:
            # Hold the writer lock from the schema check through the final seed insert.
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'club'"
            ).fetchone()
            if exists:
                return
            self._create_schema(connection)
            seed(connection, now)

    @staticmethod
    def _create_schema(connection: sqlite3.Connection) -> None:
        # Execute the M4 DDL within our transaction. executescript would commit
        # the open transaction before running the standalone schema script.
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        statement = ""
        for line in schema.splitlines(keepends=True):
            if line.strip() in {"PRAGMA foreign_keys = ON;", "BEGIN;", "COMMIT;"}:
                continue
            statement += line
            if sqlite3.complete_statement(statement):
                connection.execute(statement)
                statement = ""
        if statement.strip():
            raise StorageError("The SQLite schema contains an incomplete statement.")

    def list_clubs(self) -> list[ClubSummary]:
        """Read club names and their ordered tags from one database snapshot."""
        with self.transaction() as connection:
            clubs = connection.execute("SELECT club_id, name FROM club").fetchall()
            tags: dict[int, list[str]] = {}
            for row in connection.execute(
                "SELECT club_id, tag FROM club_tag ORDER BY club_id, position"
            ):
                tags.setdefault(row["club_id"], []).append(row["tag"])
        return [
            ClubSummary(row["club_id"], row["name"], tuple(tags.get(row["club_id"], ())))
            for row in clubs
        ]

    def load_club(self, club_id: int) -> tuple[ClubProfile, tuple[Event, ...]] | None:
        """Read a profile and its events in start order, or return None if missing."""
        with self.transaction() as connection:
            club = connection.execute(
                """SELECT club_id, name, description, activity_status, contact_info
                   FROM club WHERE club_id = ?""",
                (club_id,),
            ).fetchone()
            if club is None:
                return None
            tags = tuple(
                row["tag"] for row in connection.execute(
                    "SELECT tag FROM club_tag WHERE club_id = ? ORDER BY position", (club_id,)
                )
            )
            events = self.list_events(connection, club_id)
        return ClubProfile(tags=tags, **dict(club)), events

    def list_identities(self) -> list[SampleIdentity]:
        with self._connection() as connection:
            return [
                SampleIdentity(**dict(row)) for row in connection.execute(
                    """SELECT identity_id, display_name, role FROM sample_identity
                       ORDER BY CASE role WHEN 'student' THEN 0 ELSE 1 END,
                                display_name, identity_id"""
                )
            ]

    def list_events(self, connection: sqlite3.Connection, club_id: int) -> tuple[Event, ...]:
        return tuple(
            Event(
                row["event_id"], row["title"],
                datetime.fromisoformat(row["starts_local"]), row["location"],
            )
            for row in connection.execute(
                """SELECT event_id, title, starts_local, location FROM event
                   WHERE club_id = ? ORDER BY starts_local, event_id""",
                (club_id,),
            )
        )

    def identity_scope(
        self, connection: sqlite3.Connection, actor_id: int, club_id: int
    ) -> tuple[str, bool] | None:
        row = connection.execute(
            """SELECT identity.role, assignment.club_id IS NOT NULL AS assigned
               FROM sample_identity AS identity
               LEFT JOIN club_assignment AS assignment
                 ON assignment.identity_id = identity.identity_id AND assignment.club_id = ?
               WHERE identity.identity_id = ?""",
            (club_id, actor_id),
        ).fetchone()
        return (row["role"], bool(row["assigned"])) if row else None

    def club_exists(self, connection: sqlite3.Connection, club_id: int) -> bool:
        return connection.execute(
            "SELECT 1 FROM club WHERE club_id = ?", (club_id,)
        ).fetchone() is not None

    def event_club(self, connection: sqlite3.Connection, event_id: int) -> int | None:
        row = connection.execute(
            "SELECT club_id FROM event WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row["club_id"] if row else None

    def save_profile(
        self, connection: sqlite3.Connection, club_id: int, changes: ProfileChanges
    ) -> None:
        connection.execute(
            "UPDATE club SET description = ?, activity_status = ?, contact_info = ? WHERE club_id = ?",
            (changes.description, changes.activity_status, changes.contact_info, club_id),
        )
        connection.execute("DELETE FROM club_tag WHERE club_id = ?", (club_id,))
        connection.executemany(
            "INSERT INTO club_tag (club_id, position, tag) VALUES (?, ?, ?)",
            [(club_id, position, tag) for position, tag in enumerate(changes.tags)],
        )

    def insert_event(
        self, connection: sqlite3.Connection, club_id: int,
        title: str, starts_local: datetime, location: str,
    ) -> int:
        cursor = connection.execute(
            "INSERT INTO event (club_id, title, starts_local, location) VALUES (?, ?, ?, ?)",
            (club_id, title, starts_local.isoformat(timespec="seconds"), location),
        )
        assert cursor.lastrowid is not None
        return cursor.lastrowid

    def save_event(
        self, connection: sqlite3.Connection, event_id: int,
        title: str, starts_local: datetime, location: str,
    ) -> None:
        connection.execute(
            "UPDATE event SET title = ?, starts_local = ?, location = ? WHERE event_id = ?",
            (title, starts_local.isoformat(timespec="seconds"), location, event_id),
        )
