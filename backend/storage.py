"""Phase 0A: local SQLite storage for original thoughts and linked goals."""
import sqlite3
from pathlib import Path

SCHEMA_VERSION = 1
DDL = (
    """CREATE TABLE thought (
        id TEXT PRIMARY KEY NOT NULL,
        raw_text TEXT NOT NULL CHECK(length(trim(raw_text)) > 0),
        created_at TEXT NOT NULL
    )""",
    """CREATE TRIGGER preserve_thought BEFORE UPDATE OF raw_text, created_at ON thought
        WHEN NEW.raw_text <> OLD.raw_text OR NEW.created_at <> OLD.created_at
        BEGIN SELECT RAISE(ABORT, 'original thought is immutable'); END""",
    """CREATE TABLE principle (
        id TEXT PRIMARY KEY NOT NULL,
        thought_id TEXT NOT NULL REFERENCES thought(id) ON DELETE RESTRICT,
        statement TEXT NOT NULL CHECK(length(trim(statement)) > 0),
        revision INTEGER NOT NULL CHECK(revision > 0)
    )""",
    """CREATE TABLE goal (
        id TEXT PRIMARY KEY NOT NULL,
        title TEXT NOT NULL CHECK(length(trim(title)) > 0),
        outcome TEXT NOT NULL CHECK(length(trim(outcome)) > 0),
        success_criteria TEXT NOT NULL CHECK(length(trim(success_criteria)) > 0),
        status TEXT NOT NULL CHECK(status IN ('proposed','approved','paused','closed'))
    )""",
    """CREATE TABLE goal_principle (
        goal_id TEXT NOT NULL REFERENCES goal(id) ON DELETE RESTRICT,
        principle_id TEXT NOT NULL REFERENCES principle(id) ON DELETE RESTRICT,
        PRIMARY KEY(goal_id, principle_id)
    )""",
    "CREATE INDEX principle_thought_idx ON principle(thought_id)",
    "CREATE INDEX goal_principle_principle_idx ON goal_principle(principle_id)",
)


def open_database(path: str | Path) -> sqlite3.Connection:
    """Open a local DB and apply the first migration atomically."""
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            for statement in DDL:
                db.execute(statement)
            db.execute("PRAGMA user_version = 1")
        elif version != SCHEMA_VERSION:
            raise ValueError(f"Unsupported schema version: {version}")
        db.commit()
        return db
    except BaseException:
        db.rollback()
        db.close()
        raise
