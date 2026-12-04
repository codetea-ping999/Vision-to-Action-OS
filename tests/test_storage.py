"""Synthetic data only; no real thoughts or schedules."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.storage import open_database


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "test.sqlite3"
        self.db = open_database(self.path)
        self.addCleanup(self.db.close)

    def seed(self):
        self.db.execute("INSERT INTO thought VALUES (?, ?, ?)",
                        ("t1", "Synthetic thought", "2026-01-01T00:00:00+00:00"))
        self.db.execute("INSERT INTO principle VALUES (?, ?, ?, ?)",
                        ("p1", "t1", "Synthetic principle", 1))
        self.db.execute("INSERT INTO goal VALUES (?, ?, ?, ?, ?)",
                        ("g1", "Example goal", "Example outcome", "Example check", "proposed"))
        self.db.execute("INSERT INTO goal_principle VALUES (?, ?)", ("g1", "p1"))
        self.db.commit()

    def test_reopen_preserves_data(self):
        self.seed()
        with open_database(self.path) as other:
            row = other.execute("""SELECT t.raw_text, g.status FROM thought t
                JOIN principle p ON p.thought_id = t.id
                JOIN goal_principle gp ON gp.principle_id = p.id
                JOIN goal g ON g.id = gp.goal_id""").fetchone()
            self.assertEqual(row, ("Synthetic thought", "proposed"))
            self.assertEqual(other.execute("PRAGMA user_version").fetchone()[0], 1)
        other.close()

    def test_dangling_reference_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO principle VALUES ('p1','missing','Example',1)")

    def test_original_immutable(self):
        self.seed()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE thought SET raw_text='changed' WHERE id='t1'")

    def test_linked_delete_rejected(self):
        self.seed()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("DELETE FROM thought WHERE id='t1'")

    def test_invalid_status_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO goal VALUES ('g1','Title','Outcome','Check','invented')")

    def test_future_version_rejected(self):
        self.db.execute("PRAGMA user_version = 99")
        self.db.commit()
        with self.assertRaises(ValueError):
            open_database(self.path)

    def test_failed_migration_rolls_back(self):
        path = Path(self.temp.name) / "collision.sqlite3"
        db = sqlite3.connect(path)
        db.execute("CREATE TABLE goal (placeholder TEXT)")
        db.close()
        with self.assertRaises(sqlite3.OperationalError):
            open_database(path)
        db = sqlite3.connect(path)
        try:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 0)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_master WHERE name='thought'").fetchone())
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
