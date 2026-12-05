import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path

from .domain import ClubProfile, ClubSummary, Event, StorageError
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
            raise StorageError("Could not open or read the local database.") from error

    def initialize(self, now: datetime) -> None:
        """Create and seed a new database atomically, or reopen existing data."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise StorageError("Could not create the local data directory.") from error
        with self._connection() as connection:
            # Hold the writer lock from the schema check through the final seed insert.
            connection.execute("BEGIN IMMEDIATE")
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
        with self._connection() as connection:
            connection.execute("BEGIN")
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
        with self._connection() as connection:
            connection.execute("BEGIN")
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
            events = tuple(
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
        return ClubProfile(tags=tags, **dict(club)), events
