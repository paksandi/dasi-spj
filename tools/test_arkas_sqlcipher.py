"""Offline SQLCipher integration tests using synthetic data only."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from sqlcipher3 import dbapi2 as cipher
from arkas_probe import inspect, connection, digest

TEST_KEY = "dasi-synthetic-fixture-only"


class SQLCipherProbeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "synthetic #1.db"
        db = cipher.connect(str(self.path))
        try:
            db.execute("PRAGMA key = 'dasi-synthetic-fixture-only'")
            db.execute("PRAGMA cipher_compatibility = 4")
            db.executescript("""
                CREATE TABLE kas_umum (id INTEGER);
                INSERT INTO kas_umum VALUES (1),(2),(3);
                CREATE TABLE kas_umum_nota (id INTEGER);
                INSERT INTO kas_umum_nota VALUES (1),(2);
                CREATE TABLE anggaran (id INTEGER);
                INSERT INTO anggaran VALUES (1);
            """)
            db.commit()
        finally:
            db.close()
        self.before = digest(self.path)

    def test_encrypted_read(self):
        result = inspect(self.path, "sqlcipher", TEST_KEY, 4)
        self.assertEqual(result["counts"], {
            "kas_umum": 3, "kas_umum_nota": 2, "anggaran": 1})
        self.assertEqual(result["ordinary_tables"], 3)
        self.assertTrue(result["source_unchanged"])
        self.assertEqual(digest(self.path), self.before)

    def test_plain_reader_rejected(self):
        with self.assertRaises(sqlite3.DatabaseError):
            inspect(self.path)
        self.assertEqual(digest(self.path), self.before)

    def test_wrong_synthetic_key_rejected(self):
        with self.assertRaises(cipher.DatabaseError):
            inspect(self.path, "sqlcipher", "wrong-synthetic-key", 4)
        self.assertEqual(digest(self.path), self.before)

    def test_write_rejected(self):
        db = connection(self.path, "sqlcipher", TEST_KEY, 4)
        try:
            with self.assertRaises(cipher.DatabaseError):
                db.execute("DELETE FROM kas_umum")
        finally:
            db.close()
        self.assertEqual(digest(self.path), self.before)
        self.assertEqual(inspect(self.path, "sqlcipher", TEST_KEY, 4)["counts"]["kas_umum"], 3)
        for suffix in ("-wal", "-shm", "-journal"):
            self.assertFalse(Path(str(self.path) + suffix).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
