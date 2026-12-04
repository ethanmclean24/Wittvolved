-- Wittvolved M4 reference schema. Enable foreign keys on every connection.
PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE sample_identity (
    identity_id INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'leader'))
);

CREATE TABLE club (
    club_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    activity_status TEXT NOT NULL,
    contact_info TEXT NOT NULL
);

CREATE TABLE club_assignment (
    identity_id INTEGER NOT NULL REFERENCES sample_identity (identity_id),
    club_id INTEGER NOT NULL REFERENCES club (club_id),
    PRIMARY KEY (identity_id, club_id)
);

CREATE TABLE club_tag (
    club_id INTEGER NOT NULL REFERENCES club (club_id),
    position INTEGER NOT NULL CHECK (position >= 0),
    tag TEXT NOT NULL,
    PRIMARY KEY (club_id, position)
);

CREATE TABLE event (
    event_id INTEGER PRIMARY KEY,
    club_id INTEGER NOT NULL REFERENCES club (club_id),
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    -- The service validates the actual calendar date and time.
    starts_local TEXT NOT NULL CHECK (
        starts_local GLOB
        '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9]'
    ),
    location TEXT NOT NULL CHECK (length(trim(location)) > 0)
);

CREATE INDEX event_by_club_and_start ON event (club_id, starts_local, event_id);

COMMIT;
