import tempfile
import unittest
from pathlib import Path

from check_reports import NAMES, check


class ReportTest(unittest.TestCase):
    def test_snapshots(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)
            a, b = NAMES
            path = folder / a
            path.write_bytes(b"%PDF-1.7\npartial")
            self.assertEqual(check(folder, lambda _: None), {a: "incomplete", b: "missing"})
            sample = b"%PDF-1.7\nsynthetic\n%%EOF\r\n"
            self.assertEqual(check(folder, lambda _: path.write_bytes(sample))[a], "changing")
            (folder / b).write_bytes(b"not a PDF\n%%EOF")
            self.assertEqual(check(folder, lambda _: None), {a: "candidate", b: "incomplete"})


if __name__ == "__main__":
    unittest.main()
