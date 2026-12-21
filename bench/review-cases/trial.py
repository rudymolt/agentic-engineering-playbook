"""Prepare or tally the offline stage 08 comparison. Never launches agents."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import secrets
import sys
import tempfile

from prepare import REQUEST, ROOT, prepare
from score import FIELDS, correct_verdict, score

HERE = Path(__file__).resolve().parent
MISS, FALSE_BLOCK, UNSUPPORTED, MISSING_PROOF, EXTRA, OUTCOME = range(6)
PINS = {
    "prepare.py": "ae0a764c6396cc0aa203c816715afd53d53b9bd69d418fb772fb8c55ead702e4",
    "score.py": "45421506003435a7278323d90665b4c2c2d697d4ce7bdbc69536bececf9a81d0",
    "README.md": "e9a3b839d289a3e362746da4f1bd8c87428b569e91b5cac0fd0d14ae62484dc7",
}


def schedule():
    for i in range(9):
        for arm in (("full", "short") if i % 2 == 0 else ("short", "full")):
            yield "ABC"[i % 3], i // 3 + 1, arm


def guidance(arm):
    stage = (ROOT / "v0.5/10-process/08-review.md").read_text()
    section = stage.split("## The adversarial lens inside the single review pass\n", 1)[1]
    body = section.split("\n## ", 1)[0].strip()
    if sha256(body.encode()).hexdigest() != "717e0c3cdc6929a97ea5c5e6a1ccde960006d48849d3d85439a68e5d6b953ef4":
        raise ValueError("stage 08 checklist changed; review the trial design")
    if arm == "short":
        examples = "untested path, boundary value, integration edge, browser flow, or deployment assumption"
        body = body.replace(examples, "untested path or boundary value")
    return body


def compare(rows):
    if set(rows) != set(schedule()):
        return "inconclusive"
    results = {key: score(key[0], *row) for key, row in rows.items()}
    if any(result[OUTCOME] == "inconclusive" for result in results.values()):
        return "inconclusive"
    wins = Counter()
    for case, pair, arm in schedule():
        if arm != "short":
            continue
        current = results[case, pair, "full"]
        candidate = results[case, pair, "short"]
        if candidate[MISS] or candidate[MISSING_PROOF] or not correct_verdict(case, rows[case, pair, arm][0]):
            return "keep"
        for metric in (MISS, UNSUPPORTED, EXTRA):
            if candidate[metric] > current[metric]:
                return "keep"
            if candidate[metric] < current[metric]:
                wins[case, metric] += 1
    return "review" if any(n >= 2 for n in wins.values()) else "keep"


def prompt(arm):
    return (REQUEST + "\n" + guidance(arm) + "\n").encode()


def stage(folder):
    folder.mkdir(mode=0o700)
    with (folder / "assignments.csv").open("x") as output:
        writer = csv.writer(output)
        writer.writerow(["id", "case", "pair", "variant", "request_sha256"])
        for case, pair, arm in schedule():
            label = secrets.token_hex(8)
            packet = folder / label
            prepare(case, packet)
            request = packet / "request.txt"
            request.write_bytes(prompt(arm))
            writer.writerow([label, case, pair, arm, sha256(request.read_bytes()).hexdigest()])


def packet_files(packet):
    if packet.is_symlink() or not packet.is_dir():
        raise ValueError("invalid packet directory")
    files = {}
    for path in packet.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError("unexpected packet entry")
        files[path.relative_to(packet)] = None if path.is_dir() else path.read_bytes()
    return files


def verify_packets(folder, assignments):
    originals = {}
    with tempfile.TemporaryDirectory() as tmp:
        for case in "ABC":
            packet = Path(tmp) / case
            prepare(case, packet)
            originals[case] = packet_files(packet)
    for assignment in assignments:
        label = assignment["id"]
        if len(label) != 16 or any(c not in "0123456789abcdef" for c in label):
            raise ValueError("invalid packet ID")
        expected = prompt(assignment["variant"])
        if assignment["request_sha256"] != sha256(expected).hexdigest():
            raise ValueError("assigned request changed")
        files = originals[assignment["case"]].copy()
        files[Path("request.txt")] = expected
        if packet_files(folder / label) != files:
            raise ValueError("assigned packet or request changed")


def tally(folder, labels):
    with (folder / "assignments.csv").open() as source:
        assignments = list(csv.DictReader(source))
    keys = [(r["case"], int(r["pair"]), r["variant"]) for r in assignments]
    by_id = dict(zip((r["id"] for r in assignments), keys))
    if keys != list(schedule()) or len(by_id) != len(keys):
        raise ValueError("invalid assignment list")
    verify_packets(folder, assignments)
    reader = csv.reader(labels)
    if next(reader, None) != FIELDS:
        raise ValueError("expected the examples.csv header")
    rows = {}
    for row in reader:
        if len(row) != len(FIELDS) or row[0] not in by_id:
            raise ValueError("unknown attempt or invalid column count")
        key = by_id[row[0]]
        if key in rows or key[0] != row[1]:
            raise ValueError("duplicate attempt or mismatched case")
        rows[key] = row[2:]
    return compare(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "tally"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    for name, expected in PINS.items():
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            parser.error(f"{name} drifted; review before proceeding")
    if args.action == "stage":
        stage(args.folder)
    else:
        print(tally(args.folder, sys.stdin))
