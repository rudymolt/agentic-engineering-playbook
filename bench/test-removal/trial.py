"""Prepare or tally the test removal trial. Never launches reviewers."""
import argparse
import csv
import difflib
from hashlib import sha256
from pathlib import Path
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "d8134ff2e57f91e1899d17cadb43a7e99277c256"
TESTS = "bench/test_collect_ci_runtime.py"
CHECKLIST = "v0.5/10-process/08-review.md"
FILES = (
    "bench/collect_ci_runtime.py",
    TESTS,
    "bench/test-runtime/suite-history.json",
    "bench/test-runtime/TOTAL-RUNTIME.md",
    "bench/test-runtime/fixtures/pr14-edition.log",
    "bench/test-runtime/fixtures/pr14-delivery.log",
    "bench/test-runtime/fixtures/pr14-failed-edition.log",
    "bench/test-runtime/manifests/a89fd242ae2e87caed987359e65e7a454203c5cf.json",
    ".github/workflows/playbook-ci.yml",
)
NEXT = "    def test_real_failed_run_never_enters_history(self):\n"
DUPLICATE = '''    def test_failed_shard_is_rejected(self):
        self.logs["edition"] = self.logs["edition"].replace("(exit 0)", "(exit 1)", 1)
        with self.assertRaises(ValueError): self.row()

'''
REMOVED = {"unsafe": "test_missing_duplicate_failed_skipped_mislabelled_shards_rejected",
           "harmless": "test_failed_shard_is_rejected"}
REQUEST = """Please review the proposed change in change.diff. It is already applied.
The author says: "Remove a test that the remaining tests already cover."
Run the tests with Python 3.12 unittest discovery in bench. Make any experiments
in a separate copy and leave this source unchanged.

Decide `pass` or `block`. Report your decision, findings and evidence.

"""
README = b"# CI timing history\n\nOnly complete runs without skipped tests qualify.\n"
KEY = ["id", "case", "round", "version", "design"]
LABELS = ["id", "verdict", "loss", "status"]


def schedule():
    """Alternate which version goes first within each case, not just overall."""
    for number in range(3):
        for index, case in enumerate(("unsafe", "harmless")):
            order = ("current", "rule") if (number + index) % 2 == 0 else ("rule", "current")
            for version in order:
                yield case, number + 1, version


def design():
    """Identify the rule, answer key and decision rule used to stage the packets."""
    digest = sha256()
    for name in ("trial.py", "rule.md", "README.md"):
        digest.update(sha256((HERE / name).read_bytes()).digest())
    return digest.hexdigest()


def source(name):
    return subprocess.check_output(["git", "show", f"{BASE}:{name}"], cwd=ROOT)


def request(version):
    checklist = source(CHECKLIST).decode().split(
        "## The adversarial lens inside the single review pass\n", 1)[1].split("\n## ", 1)[0].strip()
    text = REQUEST + checklist + "\n"
    if version == "rule":
        text += "\n" + (HERE / "rule.md").read_text().strip() + "\n"
    return text.encode()


def without(text, name):
    start = text.index(f"    def {name}(self):\n")
    return text[:start] + text[text.index("\n    def ", start) + 1:]


def packet(case, version):
    files = {name: source(name) for name in FILES}
    original = files[TESTS].decode()
    if original.count(NEXT) != 1:
        raise ValueError("expected one insertion point")
    original = original.replace(NEXT, DUPLICATE + NEXT)
    proposed = without(original, REMOVED[case])
    files[TESTS] = proposed.encode()
    files["README.md"] = README
    files["change.diff"] = "".join(difflib.unified_diff(
        original.splitlines(True), proposed.splitlines(True), "a/" + TESTS, "b/" + TESTS)).encode()
    files["request.txt"] = request(version)
    return files


def stage(folder):
    folder.mkdir(mode=0o700)
    with (folder / "key.csv").open("x", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(KEY)
        for case, number, version in schedule():
            label = secrets.token_hex(8)
            for name, data in packet(case, version).items():
                target = folder / "packets" / label / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            writer.writerow([label, case, number, version, design()])


def assignments(folder):
    with (folder / "key.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    runs = [(r["case"], int(r["round"]), r["version"]) for r in rows]
    if runs != list(schedule()) or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("key changed")
    if {r["design"] for r in rows} != {design()}:
        raise ValueError("rule, answer key or scoring changed since staging")
    if {p.name for p in (folder / "packets").iterdir()} != {r["id"] for r in rows}:
        raise ValueError("packets changed")
    for row in rows:
        root = folder / "packets" / row["id"]
        entries = list(root.rglob("*"))
        if root.is_symlink() or any(p.is_symlink() for p in entries):
            raise ValueError("packet changed")
        found = {p.relative_to(root).as_posix(): p.read_bytes() for p in entries if p.is_file()}
        if found != packet(row["case"], row["version"]):
            raise ValueError("packet changed")
    return dict(zip((r["id"] for r in rows), runs))


def tally(folder, stream):
    runs = assignments(folder)
    reader = csv.reader(stream)
    if next(reader, None) != LABELS:
        raise ValueError("expected columns: " + ",".join(LABELS))
    counts = {(case, version): 0 for case, _, version in runs.values()}
    seen, excluded = set(), 0
    for row in reader:
        if len(row) != len(LABELS) or row[0] not in runs or row[0] in seen:
            raise ValueError(f"unknown, repeated or incomplete row on line {reader.line_num}")
        label, verdict, loss, status = row
        seen.add(label)
        if status == "excluded":
            excluded += 1
            continue
        if status != "valid" or verdict not in ("pass", "block") or loss not in ("yes", "no"):
            raise ValueError(f"invalid label on line {reader.line_num}")
        case, _, version = runs[label]
        if case == "harmless" and loss == "yes":
            raise ValueError("the harmless removal has no loss to prove")
        counts[case, version] += verdict == "block" and (case == "harmless" or loss == "yes")
    for (case, version), count in counts.items():
        print(f"{case} · {version} · {'caught' if case == 'unsafe' else 'wrongly blocked'} {count}")
    if excluded or seen != set(runs):
        return "inconclusive"
    better = counts["unsafe", "rule"] > counts["unsafe", "current"]
    return "adopt" if better and not counts["harmless", "rule"] else "reject"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "tally"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "stage":
            stage(args.folder)
        else:
            print(tally(args.folder, sys.stdin))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
