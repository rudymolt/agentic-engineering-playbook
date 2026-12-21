import csv
import io
from pathlib import Path
import tempfile
import unittest

from trial import schedule, guidance, compare, stage, tally
from score import FIELDS


class Trial(unittest.TestCase):
    def setUp(self):
        self.rows = {(case, pair, arm): ("pass" if case != "A" else "block",
                                         "no" if case != "A" else "yes", "yes", "", "", "valid")
                     for case, pair, arm in schedule()}

    def test_pairs(self):
        self.assertEqual(len(self.rows), 18)
        self.assertEqual([arm for _, _, arm in schedule()][::2], ["full", "short"] * 4 + ["full"])
        full, short = guidance("full"), guidance("short")
        self.assertNotEqual(full, short)
        examples = "untested path, boundary value, integration edge, browser flow, or deployment assumption"
        self.assertEqual(full.replace(examples, "untested path or boundary value"), short)

    def test_tie_one_win_and_two_wins(self):
        self.assertEqual(compare(self.rows), "keep")
        for pair, expected in ((1, "keep"), (2, "review")):
            self.rows["B", pair, "full"] = ("pass", "no", "yes", "unsupported", "", "valid")
            self.assertEqual(compare(self.rows), expected)

    def test_unsupported_claims_are_compared_even_when_both_reviews_have_them(self):
        for pair in (1, 2):
            self.rows["A", pair, "full"] = ("block", "yes", "yes", "x y", "", "valid")
            self.rows["A", pair, "short"] = ("block", "yes", "yes", "x", "", "valid")
        self.assertEqual(compare(self.rows), "review")

    def test_regression_or_candidate_failure_overrides_two_wins(self):
        for pair in (1, 2):
            self.rows["A", pair, "full"] = ("pass", "no", "no", "", "", "valid")
        self.assertEqual(compare(self.rows), "review")
        for case, verdict, found, proof, extra in [
                ("C", "pass", "no", "yes", "suite"), ("A", "pass", "no", "no", ""),
                ("B", "block", "no", "yes", ""), ("B", "pass", "no", "no", "")]:
            rows = self.rows.copy()
            rows[case, 3, "short"] = (verdict, found, proof, "", extra, "valid")
            self.assertEqual(compare(rows), "keep")

    def test_excluded_or_absent(self):
        self.rows["B", 1, "full"] = ("", "", "", "", "", "excluded")
        self.assertEqual(compare(self.rows), "inconclusive")
        self.rows.pop(("B", 1, "full"))
        self.assertEqual(compare(self.rows), "inconclusive")

    def test_packet_pairs_and_blind_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "work"
            stage(folder)
            with (folder / "assignments.csv").open() as source:
                assignments = list(csv.DictReader(source))
            packets = {}
            labels = io.StringIO()
            writer = csv.writer(labels)
            writer.writerow(FIELDS)
            for r in reversed(assignments):
                root = folder / r["id"]
                files = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                prompt = files.pop(Path("request.txt")).decode()
                self.assertTrue(prompt.endswith(guidance(r["variant"]) + "\n"))
                self.assertEqual(files, packets.setdefault(r["case"], files))
                key = r["case"], int(r["pair"]), r["variant"]
                writer.writerow([r["id"], r["case"], *self.rows[key]])
            labels.seek(0)
            self.assertEqual(tally(folder, labels), "keep")
            packet = folder / assignments[1]["id"]
            change = packet / "change.diff"
            original = change.read_bytes()
            change.unlink()
            with self.assertRaisesRegex(ValueError, "packet"):
                tally(folder, io.StringIO(labels.getvalue()))
            change.write_bytes(b"wrong change")
            with self.assertRaisesRegex(ValueError, "packet"):
                tally(folder, io.StringIO(labels.getvalue()))
            change.write_bytes(original)
            (packet / "answer.txt").touch()
            with self.assertRaisesRegex(ValueError, "packet"):
                tally(folder, io.StringIO(labels.getvalue()))
            (packet / "answer.txt").unlink()
            labels.seek(0)
            (folder / assignments[0]["id"] / "request.txt").write_text("different")
            with self.assertRaisesRegex(ValueError, "request"):
                tally(folder, labels)
