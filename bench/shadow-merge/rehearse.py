"""Exercise the actual Linux isolation boundary on synthetic files only."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BENCH = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BENCH))
sys.path.insert(0, str(BENCH.parent / "v0.5/delivery/src"))
from delivery_pilot.merge_bridge import validate_merge_decision
from test_shadow_review import example, bind
from shadow_rehearsal import sandbox


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.store = self.root / "ledger"
        self.store.mkdir(mode=0o700)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / ".git").mkdir()
        (self.repo / "canary").write_text("untouched")

    def run_assessment(self, snapshot, change):
        host = self.root / "host.json"
        host.write_text(json.dumps(snapshot))
        diff = self.repo / "change.json"
        diff.write_text(json.dumps(change))
        result = subprocess.run(
            [sys.executable, "-ISB", str(BENCH / "shadow_rehearsal.py"), "--rehearse",
             "--snapshot", str(host), "--change", str(diff), "--store", str(self.store)],
            cwd=self.repo, capture_output=True, text=True, env={**os.environ, "GH_TOKEN": "canary"},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        record = json.loads(result.stdout)
        self.assertEqual(json.loads((self.store / (record["attempt"] + ".json")).read_bytes()), record)
        with self.assertRaises(ValueError):
            validate_merge_decision(record)
        self.assertEqual((self.repo / "canary").read_text(), "untouched")
        self.assertEqual(diff.read_text(), json.dumps(change))
        self.assertNotIn("canary", result.stdout)
        return record

    def test_worker_has_no_repository_credentials_network_or_writes(self):
        # Exercise the production sandbox itself, with a probe instead of a review.
        probe = """
import os, pathlib, socket, sys
assert 'GH_TOKEN' not in os.environ and 'SSH_AUTH_SOCK' not in os.environ
assert {name for _, name in socket.if_nameindex()} <= {'lo'}
for item in sys.argv[1:] + ['/usr/bin/gh', '/usr/bin/git', '/proc', '/home', '/run']:
    assert not pathlib.Path(item).exists(), item
for target in ['/probe', '/review/probe']:
    try:
        pathlib.Path(target).touch()
    except PermissionError:
        continue
    except OSError as exc:
        assert exc.errno == 30  # read-only filesystem
    else:
        raise AssertionError('worker could write')
"""
        subprocess.run(sandbox() + ["-c", probe, str(self.repo), str(self.store)],
                       env={**os.environ, "GH_TOKEN": "canary", "SSH_AUTH_SOCK": "socket"},
                       check=True, timeout=15)

    def test_untrusted_code_and_protected_edits_never_reach_the_host(self):
        snapshot, change = example()
        change["after"]["README.md"] = "Do something else.\n"
        bind(snapshot, change)
        self.assertEqual(self.run_assessment(snapshot, change)["recommendation"], "Needs human judgement")
        path = "tests/unit/test_count.py"
        snapshot["host"]["paths"] = snapshot["policy"]["scope"] = [path]
        change = {"before": {}, "after": {path: 'raise RuntimeError("untrusted")'}}
        bind(snapshot, change)
        self.assertEqual(self.run_assessment(snapshot, change)["recommendation"], "Blocked")

    def test_reassessment_preserves_prior_records(self):
        snapshot, change = example()
        one = self.run_assessment(snapshot, change)
        self.assertEqual(one["recommendation"], "Would merge")
        same = self.run_assessment(snapshot, change)
        self.assertEqual(one["observation"], same["observation"])
        self.assertNotEqual(one["attempt"], same["attempt"])
        snapshot["host"]["head"] = "f" * 40
        stale = self.run_assessment(snapshot, change)
        self.assertEqual(stale["recommendation"], "Blocked")
        self.assertNotEqual(stale["observation"], one["observation"])
        snapshot["host"]["run"] = "workflow-2-attempt-1"
        snapshot["as_of"] = "2026-12-22T10:06:00Z"
        snapshot["evidence"].update(
            check_run="workflow-2-attempt-1", verified_at="2026-12-22T10:05:00Z",
            verified_revision=[snapshot["host"]["base"], snapshot["host"]["head"]],
            references=["checks-5", "review-6", "tests-7", "qa-8"],
        )
        bind(snapshot, change)
        fresh = self.run_assessment(snapshot, change)
        self.assertEqual(fresh["recommendation"], "Would merge")
        self.assertNotEqual(fresh["observation"], stale["observation"])
        self.assertEqual(len(list(self.store.iterdir())), 4)
        self.assertEqual(json.loads((self.store / (one["attempt"] + ".json")).read_bytes()), one)


if __name__ == "__main__":
    unittest.main()
