"""Check two ARKAS report envelopes without printing paths or financial data."""
import os
import stat
import time
from pathlib import Path

NAMES = ("bku-output.pdf", "rincian-object-output.pdf")


def inspect(path):
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode):
            return "skip", None
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            signature = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
            if before.st_size < 10 or stream.read(5) != b"%PDF-":
                return "incomplete", signature
            stream.seek(max(5, before.st_size - 32))
            if not stream.read(32).rstrip().endswith(b"%%EOF"):
                return "incomplete", signature
            return "candidate", signature
    except FileNotFoundError:
        return "missing", None
    except OSError:
        return "unavailable", None


def check(folder, pause=time.sleep):
    first = {name: inspect(folder / name) for name in NAMES}
    pause(1)
    result = {}
    for name in NAMES:
        current = inspect(folder / name)
        result[name] = current[0] if first[name] == current else "changing"
    return result


if __name__ == "__main__":
    if not os.environ.get("APPDATA"):
        raise SystemExit("APPDATA unavailable")
    for name, status in check(Path(os.environ["APPDATA"]) / "Arkas" / "output").items():
        print(name, status)
