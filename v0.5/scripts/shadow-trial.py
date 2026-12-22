"""Compare a private owner decision with fresh operator observations. Read only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


FIELDS = {"repository", "branch", "policy", "scope", "deployment",
          "runner", "model", "skills", "host", "settings"}
RESULTS = {
    "Off": (1, "No active control. Continue ordinary human review."),
    "Paused": (3, "Stop observation. Check the private control, edition and fresh evidence with the owner."),
    "Compatible": (0, "Confirm consent, limits and isolation before observation. Human merge only."),
}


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
        return "Off", "absent"
    if not isinstance(control, dict) or set(control) != {"mode", "consent", "approved", "manifest"}:
        return "Paused", "invalid_control"
    if control["mode"] != "observe":
        return "Paused", "disabled"
    if control["manifest"] != manifest_digest():
        return "Paused", "edition_changed"
    approved = control["approved"]
    if not isinstance(approved, dict) or set(approved) != FIELDS:
        return "Paused", "invalid_inventory"
    for value in [control["consent"], *approved.values()]:
        if (not isinstance(value, str) or not value.strip()
                or value.partition("—")[0].strip().lower() in {"unknown", "unavailable"}):
            return "Paused", "missing_evidence"
    if (approved["scope"], approved["deployment"]) not in {
        ("routine", "manual"), ("application", "manual"), ("application", "on-merge")
    }:
        return "Paused", "unsupported_scope_or_deployment"
    if sys.stdin.isatty():
        return "Paused", "supply_current_json_on_stdin"
    current = json.load(sys.stdin, object_pairs_hook=unique_fields)
    if current != approved:
        return "Paused", "inventory_mismatch"
    return "Compatible", "match"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path, help="private control file, with fresh JSON on stdin", nargs="?")
    parser.add_argument("--manifest", action="store_true", help="print edition digest only")
    args = parser.parse_args()
    if args.manifest and args.control:
        parser.error("Supply a control file or --manifest.")
    try:
        if args.manifest:
            print(manifest_digest())
            return 0
        status, reason = check(args.control) if args.control else ("Paused", "supply_control_path")
    except (ValueError, OSError, RecursionError):
        status, reason = "Paused", "unreadable_input"
    code, action = RESULTS[status]
    print(json.dumps(dict(status=status, reason=reason, next_action=action)))
    return code


if __name__ == "__main__":
    sys.exit(main())
