"""Fictional clubs and events for the classroom demo."""

import sqlite3
from datetime import datetime, timedelta


def seed(connection: sqlite3.Connection, now: datetime) -> None:
    connection.executemany(
        "INSERT INTO sample_identity VALUES (?, ?, ?)",
        [(1, "Sample Student", "student"), (2, "Sample Leader", "leader")],
    )
    connection.executemany(
        """INSERT INTO club (club_id, name, description, activity_status, contact_info)
           VALUES (?, ?, ?, ?, ?)""",
        [
            (1, "Chess Club", "Play casual games and learn new openings.",
             "Active", "chess@example.org"),
            (2, "Hiking Club", "Explore local trails on relaxed group hikes.",
             "Active", "hiking@example.org"),
            (3, "Photography Club", "Practice photography on campus photo walks.",
             "Active", "photo@example.org"),
        ],
    )
    connection.execute("INSERT INTO club_assignment VALUES (?, ?)", (2, 1))
    connection.executemany(
        "INSERT INTO club_tag VALUES (?, ?, ?)",
        [(1, 0, "games"), (1, 1, "strategy"), (2, 0, "outdoors"),
         (3, 0, "arts"), (3, 1, "photography")],
    )

    events = [
        (1, "Open Chess Night", 7, "Student Center"),
        (1, "Chess Practice", -1, "Student Center"),
        (1, "Beginner Chess Meetup", 2, "Library Commons"),
        (2, "Trail Walk", 4, "Campus Quad"),
    ]
    connection.executemany(
        "INSERT INTO event (club_id, title, starts_local, location) VALUES (?, ?, ?, ?)",
        [
            (club_id, title, (now + timedelta(days=days)).replace(
                hour=17, minute=0, second=0, microsecond=0
            ).isoformat(timespec="seconds"), location)
            for club_id, title, days, location in events
        ],
    )
