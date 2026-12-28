#!/usr/bin/env python3
"""Independent, offline ARKAS copy reader; GPL-3.0-only."""
import argparse
import getpass
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import warnings

TABLES = ("kas_umum", "kas_umum_nota", "anggaran")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.digest()


def checked_path(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Bukan file database.")
    if any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal")):
        raise ValueError("Ada sidecar; gunakan salinan konsisten setelah ARKAS ditutup.")
    return path


def connection(path, engine="sqlite", key=None, compatibility=4):
    driver = sqlite3
    if engine == "sqlcipher":
        from sqlcipher3 import dbapi2 as driver
        if not key or "\x00" in key:
            raise ValueError("Kunci sah diperlukan.")
        if compatibility not in (3, 4):
            raise ValueError("Versi kompatibilitas tidak didukung.")
    db = driver.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        if engine == "sqlcipher":
            if not db.execute("PRAGMA cipher_version").fetchone():
                raise RuntimeError("Driver bukan SQLCipher.")
            db.execute("PRAGMA key = '" + key.replace("'", "''") + "'")
            db.execute("PRAGMA cipher_compatibility = " + str(compatibility))
        db.execute("PRAGMA query_only = ON")
        db.execute("PRAGMA trusted_schema = OFF")
        if db.execute("PRAGMA query_only").fetchone() != (1,):
            raise RuntimeError("Mode query-only gagal.")
        return db
    except Exception:
        db.close()
        raise


def inspect(path, engine="sqlite", key=None, compatibility=4):
    path = checked_path(path)
    before = digest(path)
    db = connection(path, engine, key, compatibility)
    try:
        rows = db.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
        tables = {name for name, sql in rows if sql and sql.lstrip().upper().startswith("CREATE TABLE")}
        counts = {name: db.execute('SELECT COUNT(*) FROM "' + name + '"').fetchone()[0]
                  for name in TABLES if name in tables}
        result = {"status": "readable", "engine": engine, "ordinary_tables": len(tables),
                  "counts": counts, "missing_expected_tables": [n for n in TABLES if n not in tables]}
    finally:
        db.close()
        checked_path(path)
        if digest(path) != before:
            raise RuntimeError("Salinan berubah selama pemeriksaan.")
    result["source_unchanged"] = True
    return result


def selftest():
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "fixture #1.db"
        with sqlite3.connect(path) as db:
            db.executescript("CREATE TABLE kas_umum(id INTEGER); INSERT INTO kas_umum VALUES (1),(2); CREATE TABLE kas_umum_nota(id INTEGER); CREATE TABLE anggaran(id INTEGER); INSERT INTO anggaran VALUES (1);")
        db.close()
        before = digest(path)
        result = inspect(path)
        assert result["counts"] == {"kas_umum": 2, "kas_umum_nota": 0, "anggaran": 1}
        assert result["source_unchanged"] and result["ordinary_tables"] == 3
        db = connection(path)
        try:
            try:
                db.execute("DELETE FROM kas_umum")
            except sqlite3.OperationalError:
                pass
            else:
                raise AssertionError("Write succeeded")
        finally:
            db.close()
        assert digest(path) == before
        sidecar = Path(str(path) + "-wal")
        sidecar.touch()
        try:
            inspect(path)
        except ValueError:
            pass
        else:
            raise AssertionError("Sidecar accepted")
        sidecar.unlink()
        bad = Path(temp) / "bad.db"
        bad.write_bytes(b"not a database" * 100)
        try:
            inspect(bad)
        except sqlite3.DatabaseError:
            pass
        else:
            raise AssertionError("Invalid file accepted")
        assert not Path(str(bad) + "-wal").exists()
    print("PASS: counts, read-only, unchanged hash, sidecar rejection, invalid file")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--copy", type=Path, help="Salinan konsisten, bukan database aktif")
    p.add_argument("--engine", choices=("sqlite", "sqlcipher"), default="sqlite")
    p.add_argument("--compatibility", type=int, choices=(3, 4), default=4)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        selftest()
        return 0
    if a.copy is None:
        p.error("--copy diperlukan")
    try:
        key = None
        if a.engine == "sqlcipher":
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass("Kunci akses yang diizinkan (tidak ditampilkan): ")
        print(json.dumps(inspect(a.copy, a.engine, key, a.compatibility), indent=2))
        return 0
    except ImportError:
        print(json.dumps({"status": "error", "reason": "driver_not_installed"}))
    except Exception as exc:
        print(json.dumps({"status": "error", "reason": type(exc).__name__}))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
