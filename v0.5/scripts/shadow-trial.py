"""Compare a private owner decision with fresh operator observations. Read only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


FIELDS = {"repository", "branch", "policy", "runner", "model", "skills", "host", "settings"}


def manifest_digest():
    manifest = Path(__file__).resolve().parents[1] / "MANIFEST.json"
    return hashlib.sha256(manifest.read_bytes()).hexdigest()


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate field")
    return obj


def check(path):
    try:
        control = json.loads(path.read_bytes(), object_pairs_hook=unique_fields)
    except FileNotFoundError:
        return "Off"
    if not isinstance(control, dict) or set(control) != {"mode", "consent", "approved", "manifest"}:
        return "Paused"
    approved = control["approved"]
    if (control["mode"] != "observe" or control["manifest"] != manifest_digest()
            or not isinstance(approved, dict) or set(approved) != FIELDS):
        return "Paused"
    for value in [control["consent"], *approved.values()]:
        if not isinstance(value, str) or value.strip().lower() in {"", "unknown", "unavailable"}:
            return "Paused"
    current = json.load(sys.stdin, object_pairs_hook=unique_fields)
    return "Compatible" if current == approved else "Paused"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path, help="private control file, or --manifest for the edition digest",
                        nargs="?")
    parser.add_argument("--manifest", action="store_true")
    args = parser.parse_args()
    if args.manifest and not args.control:
        print(manifest_digest())
        return 0
    if args.manifest or not args.control:
        parser.error("Supply a control file or --manifest.")
    try:
        status = check(args.control)
    except (ValueError, OSError, RecursionError):
        status = "Paused"
    print(f"{status}. Human merge only.")
    return 0 if status == "Compatible" else 1


if __name__ == "__main__":
    sys.exit(main())
