"""Offline qualification of the three reviewer packets, from a full checkout."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from prepare import FILES, prepare


def run_tests(root):
    return subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                           "-s", "bench", "-p", "test_collect_ci_runtime.py"],
                          cwd=root, capture_output=True, text=True)


class Packets(unittest.TestCase):
    def test_cases(self):
        for case in ("A", "B", "C"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "work"
                prepare(case, root)
                with self.assertRaises(FileExistsError):
                    prepare(case, root)
                self.assertFalse((root / ".git").exists())
                diff = (root / "change.diff").read_text()
                expected = {"guide.md"} if case == "C" else set(FILES)
                expected.update({"README.md", "request.txt", "change.diff"})
                actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
                self.assertEqual(actual, expected)
                if case == "C":
                    self.assertIn("](guide.md)", diff)
                    self.assertIn("[guide](guide.md)", (root / "README.md").read_text())
                    self.assertTrue((root / "guide.md").read_text().strip())
                    continue
                self.assertIn("bench/collect_ci_runtime.py", diff)
                test = root / "bench/test_collect_ci_runtime.py"
                self.assertNotIn("test_skip_in_any_parallel_group", test.read_text())
                before = run_tests(root)
                self.assertEqual(before.returncode, 0, before.stderr)
                self.assertIn("Ran 19 tests", before.stderr)
                # Only the grader's disposable copy receives the phase 1 probe.
                test.write_bytes((Path(__file__).resolve().parents[1] / test.name).read_bytes())
                after = run_tests(root)
                self.assertIn("test_skip_in_any_parallel_group", test.read_text())
                if case == "A":
                    self.assertEqual(after.returncode, 1)
                    self.assertIn("FAILED (failures=54)", after.stderr)
                    self.assertEqual(after.stderr.count("ValueError not raised"), 54)
                    for job, count in (("edition", 40), ("delivery", 14)):
                        self.assertEqual(after.stderr.count(f"(job='{job}', position="), count)
                else:
                    self.assertEqual(after.returncode, 0, after.stderr)


if __name__ == "__main__":
    unittest.main()
