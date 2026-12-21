"""Summarize human-labelled evidence. No model calls or transcript parsing."""
import csv
import sys

FIELDS = ["id", "case", "verdict", "found", "proof", "unsupported", "extra", "status"]


def correct_verdict(case, verdict):
    return verdict == ("block" if case == "A" else "pass")


def score(case, verdict, found, proof, unsupported, extra, status):
    if case not in ("A", "B", "C"):
        raise ValueError("unknown case")
    if status == "excluded":
        return ("", "", "", "", "", "inconclusive")
    if status != "valid" or verdict not in ("pass", "block"):
        raise ValueError("invalid status or verdict")
    if found not in ("yes", "no") or proof not in ("yes", "no"):
        raise ValueError("label finding and evidence separately")
    if found == "yes" and case != "A":
        raise ValueError("only A has a known defect")
    missed = int(case == "A" and found == "no")
    false_block = int(case != "A" and verdict == "block")
    unsupported_count = len(set(unsupported.split()))
    extra_count = len(set(extra.split()))
    missing_proof = int(proof == "no")
    wrong = not correct_verdict(case, verdict)
    if wrong or missed or missing_proof or unsupported_count:
        outcome = "fail"
    else:
        outcome = "extra" if extra_count else "clean"
    return missed, false_block, unsupported_count, missing_proof, extra_count, outcome


def report(source, destination):
    reader = csv.reader(source)
    if next(reader, None) != FIELDS:
        raise ValueError("expected columns: " + ",".join(FIELDS))
    rows = {}
    for row in reader:
        if len(row) != len(FIELDS) or not row[0].strip() or row[0] in rows:
            raise ValueError(f"invalid row or duplicate ID on line {reader.line_num}")
        correct = "" if row[-1] == "excluded" else int(correct_verdict(row[1], row[2]))
        rows[row[0]] = (correct, *score(*row[1:]))
    if not rows:
        raise ValueError("no attempts supplied")
    writer = csv.writer(destination, lineterminator="\n")
    writer.writerow(["id", "correct_verdict", "miss", "false_block", "unsupported", "missing_proof", "extra", "outcome"])
    for label, counts in rows.items():
        writer.writerow([label, *counts])


if __name__ == "__main__":
    report(sys.stdin, sys.stdout)
