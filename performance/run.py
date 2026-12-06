"""Measure catalog search and event creation on disposable SQLite databases."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import asdict, dataclass
from datetime import datetime
from math import ceil
from pathlib import Path
import sqlite3
from statistics import mean
from tempfile import TemporaryDirectory
from time import perf_counter

from src.domain import AccessDenied, EventFields, InvalidEvent, NotFound, StorageError
from src.repository import SQLiteRepository
from src.service import WittvolvedService


NOW = datetime(2030, 1, 10, 10)
CLUB_ID = 1
LEADER_ID = 2
START = "2030-02-01"
LOCATION = "Demo Library"
DEFAULT_CASES = {"load": [(1, 100), (4, 100)], "stress": [(8, 200), (16, 400), (32, 800)]}


@dataclass(frozen=True)
class Attempt:
    duration_ms: float
    title: str
    event_id: int | None = None
    error: str = ""


@dataclass(frozen=True)
class Result:
    workers: int
    attempts: int
    successes: int
    errors: int
    error_pct: float
    mean_ms: float
    p95_ms: float
    successful_workflows_per_s: float
    sqlite_busy_errors: int
    stored_events: int
    integrity: str
    foreign_key_violations: int
    reconciled: bool
    post_write: str
    error_details: str

    @property
    def checks_passed(self) -> bool:
        return (
            self.integrity == "ok" and self.foreign_key_violations == 0
            and self.reconciled and self.post_write == "pass"
        )


def describe_error(error: Exception) -> str:
    source = error.__cause__
    if isinstance(source, sqlite3.Error):
        code = getattr(source, "sqlite_errorname", None)
        if code is None:
            # Python 3.10 does not expose extended SQLite error names.
            message = str(source).casefold()
            if message == "database is locked":
                code = "SQLITE_BUSY"
            elif message.startswith(("database table is locked", "database schema is locked")):
                code = "SQLITE_LOCKED"
            else:
                code = type(source).__name__
        return f"{code}: {source}"
    return f"{type(error).__name__}: {error}"


def run_workflow(service: WittvolvedService, index: int) -> Attempt:
    title = f"M7 workload {index:06d}"
    started = perf_counter()
    try:
        matches = service.search_clubs("chess")
        if [club.club_id for club in matches] != [CLUB_ID]:
            return Attempt(
                (perf_counter() - started) * 1000, title, error="Unexpected catalog result"
            )
        event_id = service.create_event(
            LEADER_ID, CLUB_ID, EventFields(title, START, "16:00", LOCATION)
        )
    except (AccessDenied, InvalidEvent, NotFound, StorageError) as error:
        return Attempt((perf_counter() - started) * 1000, title, error=describe_error(error))
    return Attempt((perf_counter() - started) * 1000, title, event_id)


def verify_post_write(service: WittvolvedService) -> str:
    title = "M7 post-workload probe"
    try:
        event_id = service.create_event(
            LEADER_ID, CLUB_ID, EventFields(title, START, "17:00", LOCATION)
        )
        event = next(
            (item for item in service.get_club(CLUB_ID).upcoming_events
             if item.event_id == event_id),
            None,
        )
    except (AccessDenied, InvalidEvent, NotFound, StorageError) as error:
        return describe_error(error)
    if event is not None and (event.title, event.location) == (title, LOCATION):
        return "pass"
    return "Probe event could not be read back"


def measure(workers: int, attempts: int) -> Result:
    """Run one scenario with the production repository and no application data file."""
    if not 1 <= workers <= attempts:
        raise ValueError("Require 1 <= workers <= attempts.")

    with TemporaryDirectory(prefix="wittvolved-m7-") as directory:
        repository = SQLiteRepository(Path(directory) / "benchmark.sqlite3")
        repository.initialize(NOW)
        service = WittvolvedService(repository, lambda: NOW)
        with repository.transaction() as connection:
            seed_max_id = connection.execute("SELECT MAX(event_id) FROM event").fetchone()[0]

        # Wall time includes submission and completion. Individual timings start
        # inside the worker, after it leaves the executor queue.
        started = perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda index: run_workflow(service, index), range(attempts)))
        elapsed = perf_counter() - started

        durations = sorted(attempt.duration_ms for attempt in results)
        errors = Counter(attempt.error for attempt in results if attempt.error)
        expected_rows = {
            (attempt.event_id, CLUB_ID, attempt.title, f"{START}T16:00:00", LOCATION)
            for attempt in results if attempt.event_id is not None
        }
        with repository.transaction() as connection:
            integrity = "; ".join(row[0] for row in connection.execute("PRAGMA integrity_check"))
            violations = len(connection.execute("PRAGMA foreign_key_check").fetchall())
            rows = {
                tuple(row) for row in connection.execute(
                    """SELECT event_id, club_id, title, starts_local, location
                       FROM event WHERE event_id > ?""", (seed_max_id,)
                )
            }

        error_count = sum(errors.values())
        successes = attempts - error_count
        return Result(
            workers=workers,
            attempts=attempts,
            successes=successes,
            errors=error_count,
            error_pct=round(error_count / attempts * 100, 2),
            mean_ms=round(mean(durations), 3),
            p95_ms=round(durations[ceil(0.95 * attempts) - 1], 3),
            successful_workflows_per_s=round(successes / elapsed, 2),
            sqlite_busy_errors=sum(
                count for error, count in errors.items()
                if error.startswith(("SQLITE_BUSY", "SQLITE_LOCKED"))
            ),
            stored_events=len(rows),
            integrity=integrity,
            foreign_key_violations=violations,
            reconciled=rows == expected_rows and len(rows) == successes,
            post_write=verify_post_write(service),
            error_details="; ".join(f"{count} × {error}" for error, count in sorted(errors.items())),
        )


def parse_case(value: str) -> tuple[int, int]:
    try:
        workers, attempts = map(int, value.split(":"))
        if 1 <= workers <= attempts:
            return workers, attempts
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Use WORKERS:ATTEMPTS with 1 <= workers <= attempts.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=tuple(DEFAULT_CASES))
    parser.add_argument("--output", type=Path, required=True, help="CSV destination")
    parser.add_argument(
        "--case", type=parse_case, action="append", help="Override cases using WORKERS:ATTEMPTS"
    )
    args = parser.parse_args()
    results = [measure(*case) for case in (args.case or DEFAULT_CASES[args.mode])]
    rows = [asdict(result) for result in results]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for result in results:
        print(
            f"{result.workers} workers: {result.successes}/{result.attempts} successful, "
            f"p95 {result.p95_ms:.3f} ms, {result.successful_workflows_per_s:.2f} workflows/s, "
            f"checks {'passed' if result.checks_passed else 'failed'}"
        )
    return 0 if all(result.checks_passed for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
