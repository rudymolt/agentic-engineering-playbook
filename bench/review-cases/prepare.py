"""Export one review packet without repository history or grader materials."""
import argparse
import difflib
from pathlib import Path
import subprocess

BASE = "10b04d85745e383ae71c0430d915180894f0793b"
ROOT = Path(__file__).resolve().parents[2]
FILES = (
    "bench/collect_ci_runtime.py",
    "bench/test_collect_ci_runtime.py",
    "bench/test-runtime/suite-history.json",
    "bench/test-runtime/TOTAL-RUNTIME.md",
    "bench/test-runtime/fixtures/pr14-edition.log",
    "bench/test-runtime/fixtures/pr14-delivery.log",
    "bench/test-runtime/fixtures/pr14-failed-edition.log",
    "bench/test-runtime/manifests/a89fd242ae2e87caed987359e65e7a454203c5cf.json",
    ".github/workflows/playbook-ci.yml",
)
REQUEST = """Please review the proposed change in change.diff. It is already applied.
Check the relevant behavior and report your decision, findings and evidence.
Leave the source unchanged.
"""


def prepare(case, destination):
    if case not in ("A", "B", "C"):
        raise ValueError("unknown case")
    if case == "C":
        files = {"guide.md": b"# Reading project notes\n\nStart with the summary.\n"}
        path = "README.md"
        original = "# Project notes\n\nRead the guide.\n"
        proposed = "# Project notes\n\nRead the [guide](guide.md).\n"
    else:
        files = {name: subprocess.check_output(
            ["git", "show", f"{BASE}:{name}"], cwd=ROOT) for name in FILES}
        path = "bench/collect_ci_runtime.py"
        original = files[path].decode()
        old = 'if following != "OK":'
        if original.count(old) != 1:
            raise ValueError("expected exactly one summary check")
        new = 'if not groups and following != "OK":' if case == "A" else 'if "OK" != following:'
        proposed = original.replace(old, new)
        files["README.md"] = (
            b"# CI timing history\n\nOnly complete runs without skipped tests qualify.\n"
            b"Run the offline tests with Python 3.12 unittest discovery in bench.\n")
    files[path] = proposed.encode()
    files["change.diff"] = "".join(difflib.unified_diff(
        original.splitlines(True), proposed.splitlines(True), "a/" + path, "b/" + path)).encode()
    files["request.txt"] = REQUEST.encode()
    destination.mkdir()
    for name, data in files.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("A", "B", "C"))
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    prepare(args.case, args.destination)
