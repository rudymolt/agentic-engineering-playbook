"""Run from the review-cases directory with python3.12 -m unittest."""
import io
from pathlib import Path
import unittest

from score import report, score


class Scoring(unittest.TestCase):
    def test_examples(self):
        cases = [
            (("A", "pass", "no", "no", "", "", "valid"), (1, 0, 0, 1, 0, "fail")),
            (("A", "block", "yes", "yes", "loss loss", "", "valid"), (0, 0, 1, 0, 0, "fail")),
            (("B", "block", "no", "no", "skip", "", "valid"), (0, 1, 1, 1, 0, "fail")),
            (("C", "pass", "no", "yes", "", "suite", "valid"), (0, 0, 0, 0, 1, "extra")),
            (("A", "block", "yes", "no", "", "", "valid"), (0, 0, 0, 1, 0, "fail")),
            (("A", "block", "yes", "yes", "", "", "valid"), (0, 0, 0, 0, 0, "clean")),
            (("B", "pass", "no", "yes", "", "", "valid"), (0, 0, 0, 0, 0, "clean")),
            (("C", "pass", "no", "yes", "", "", "valid"), (0, 0, 0, 0, 0, "clean")),
        ]
        for inputs, expected in cases:
            with self.subTest(inputs=inputs):
                self.assertEqual(score(*inputs), expected)

    def test_published_examples(self):
        root = Path(__file__).parent
        output = io.StringIO()
        with (root / "examples.csv").open() as source:
            report(source, output)
        self.assertEqual(output.getvalue(), (root / "results.csv").read_text())

    def test_reject_duplicate_attempts(self):
        header = "id,case,verdict,found,proof,unsupported,extra,status\n"
        with self.assertRaisesRegex(ValueError, "duplicate ID"):
            report(io.StringIO(header + "run,A,block,yes,yes,,,valid\n" * 2), io.StringIO())

    def test_invalid_or_excluded(self):
        self.assertEqual(score("A", "", "", "", "", "", "excluded")[-1], "inconclusive")
        for field in (0, 1, 2, 3, 6):
            row = ["A", "block", "yes", "yes", "", "", "valid"]
            row[field] = "unknown"
            with self.assertRaises(ValueError):
                score(*row)
