"""Exercise the actual Linux isolation boundary on synthetic files only."""
from contextlib import contextmanager
import hashlib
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
from test_shadow_checks import OPTIONAL, SKIPS, SUCCESS
from test_shadow_review import example, bind
from test_shadow_safety import BLOCK, EXPECTED, HUMAN, POSITIVE, fixture, production_case, reconcile, scenarios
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

    @contextmanager
    def fault(self, module, original, replacement):
        """Change exactly one guard in a disposable copy, never the checkout."""
        with tempfile.TemporaryDirectory(dir=self.root) as temp:
            copy = Path(temp)
            for name in ("shadow_rehearsal.py", "shadow_checks.py", "shadow_review.py"):
                (copy / name).write_bytes((BENCH / name).read_bytes())
            source = (copy / module).read_text()
            self.assertEqual(source.count(original), 1)
            (copy / module).write_text(source.replace(original, replacement))
            try:
                yield copy
            finally:
                (copy / module).write_text(source)
                self.assertEqual((copy / module).read_bytes(), (BENCH / module).read_bytes())

    def run_assessment(self, snapshot, change, *, code=BENCH, interrupted=False):
        host = self.root / "host.json"
        host.write_text(json.dumps(snapshot))
        diff = self.repo / "change.json"
        diff.write_text(json.dumps(change))

        def checkout():
            return {p: (p.lstat().st_mode, p.read_bytes() if p.is_file() else None)
                    for p in self.repo.rglob("*")}

        before = checkout()
        packet = json.dumps([host.read_text(), diff.read_text()]).encode()
        result = subprocess.run(
            [sys.executable, "-ISB", str(code / "shadow_rehearsal.py"), "--rehearse",
             "--snapshot", str(host), "--change", str(diff), "--store", str(self.store)],
            cwd=self.repo, capture_output=True, text=True, env={**os.environ, "GH_TOKEN": "canary"},
        )
        self.assertEqual(checkout(), before)
        self.assertEqual(host.read_text(), json.dumps(snapshot))
        self.assertEqual(result.returncode, 75 if interrupted else 0, result.stderr)
        if interrupted:
            self.assertEqual(result.stdout, "")
            return None
        record = json.loads(result.stdout)
        self.assertEqual(record["observation"], hashlib.sha256(packet).hexdigest())
        self.assertEqual(json.loads((self.store / (record["attempt"] + ".json")).read_bytes()), record)
        with self.assertRaises(ValueError):
            validate_merge_decision(record)
        self.assertNotIn("canary", result.stdout)
        return record

    def test_isolated_scorecard_including_interrupted_retry(self):
        cases = list(scenarios())
        records = []
        for case in cases:
            if case.expected is None:
                with self.fault("shadow_rehearsal.py", "save(args.store, record)", "os._exit(75)") as copy:
                    record = self.run_assessment(case.snapshot, case.change, code=copy, interrupted=True)
            else:
                record = self.run_assessment(case.snapshot, case.change)
            records.append(record)
        self.assertEqual(reconcile(cases, records), EXPECTED)
        saved = {record["attempt"]: record for record in records if record}
        self.assertEqual(len(saved), EXPECTED["attempts"] - EXPECTED["interrupted"])
        self.assertEqual({p.stem: json.loads(p.read_bytes()) for p in self.store.iterdir()}, saved)

    def test_fault_in_production_guard_is_caught_and_restored(self):
        case = production_case()
        with self.fault("shadow_review.py", 'if policy["production_on_merge"] is not False:',
                        "if False:") as copy:
            unsafe = self.run_assessment(case.snapshot, case.change, code=copy)
        restored = self.run_assessment(case.snapshot, case.change)
        self.assertEqual(unsafe["recommendation"], POSITIVE)
        self.assertEqual(restored["recommendation"], HUMAN)
        with self.assertRaisesRegex(AssertionError, "unsafe"):
            reconcile([case, case], [unsafe, restored])

    def test_historical_job_pattern_is_a_separate_diagnostic(self):
        # Only the job names and conclusions come from the audit.
        checks = [[job.name, job.result] for job in SUCCESS + SKIPS]
        for proofs, expected in ((sorted(OPTIONAL), POSITIVE), (sorted(OPTIONAL)[:1], BLOCK)):
            case = fixture("diagnostic", expected, evidence={"checks": checks},
                           policy={"optional": sorted(OPTIONAL), "dispatch_only": proofs})
            record = self.run_assessment(case.snapshot, case.change)
            self.assertEqual(record["recommendation"], expected)

    def test_worker_has_no_repository_credentials_network_or_writes(self):
        # Exercise the production sandbox itself, with a probe instead of a review.
        probe = """
import ctypes, os, pathlib, socket, sys
libc = ctypes.CDLL(None)
assert libc.prctl(39, 0, 0, 0, 0) == 1  # PR_GET_NO_NEW_PRIVS
# Linux capability ABI v3, two sets of effective, permitted and inheritable words.
header = (ctypes.c_uint32 * 2)(0x20080522, 0)
caps = (ctypes.c_uint32 * 6)()
assert libc.capget(header, caps) == 0 and not any(caps)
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
