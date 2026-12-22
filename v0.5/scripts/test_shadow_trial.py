"""Exercise the owner-facing compatibility check on disposable inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EDITION = Path(__file__).resolve().parents[1]
OMITTED = object()
COMMAND = [sys.executable, "-ISB", str(EDITION / "scripts/shadow-trial.py")]


class ShadowTrialTests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.control = Path(private.name) / "control.json"
        self.current = dict(repository="sample/project", branch="main", policy="scope-2",
                            scope="routine", deployment="manual",
                            runner="isolated-1", model="verified-1", skills="inventory-1",
                            host="rules-1", settings="settings-1")
        self.approval = dict(mode="observe", consent="decision-1", approved=self.current,
                             manifest=hashlib.sha256((EDITION / "MANIFEST.json").read_bytes()).hexdigest())

    def check(self, status, current=OMITTED):
        result = subprocess.run([*COMMAND, str(self.control)], capture_output=True, text=True,
                                input=json.dumps(self.current if current is OMITTED else current))
        codes = {"Compatible": 0, "Off": 1, "Paused": 3}
        self.assertEqual(result.returncode, codes[status], result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], status)
        self.assertTrue(report["reason"])
        self.assertTrue(report["next_action"])
        self.assertNotIn("sample/project", result.stdout + result.stderr)

    def test_enable_pause_and_remove_leave_history_intact(self):
        history = self.control.with_name("attempt.json")
        history.write_text("earlier attempt")
        self.check("Off")
        template = (EDITION / "templates/shadow-control.json").read_bytes()
        self.control.write_bytes(template)
        self.check("Paused")
        self.assertEqual(json.loads(template)["approved"].keys(), self.current.keys())
        self.control.write_text(json.dumps(self.approval))
        self.check("Compatible")
        self.assertEqual(json.loads(self.control.read_text()), self.approval)
        self.control.write_text(json.dumps(dict(self.approval, mode="paused")))
        self.check("Paused")
        self.control.unlink()
        self.check("Off")
        self.assertEqual(history.read_text(), "earlier attempt")

    def test_recheck_every_binding_and_the_running_edition(self):
        digest = subprocess.check_output([*COMMAND, "--manifest"], text=True).strip()
        self.assertEqual(digest, self.approval["manifest"])
        self.control.write_text(json.dumps(self.approval))
        for key in self.current:
            with self.subTest(key=key):
                self.check("Paused", {**self.current, key: "changed"})
        for override in (dict(manifest="old"), dict(consent=""), dict(mode="merge"), dict(merge=True)):
            with self.subTest(override=override):
                self.control.write_text(json.dumps({**self.approval, **override}))
                self.check("Paused")

    def test_repository_name_can_start_with_unknown(self):
        current = {**self.current, "repository": "unknowns/project"}
        self.control.write_text(json.dumps(dict(self.approval, approved=current)))
        self.check("Compatible", current)

    def test_missing_or_ambiguous_evidence_cannot_match_itself(self):
        self.control.write_text(json.dumps(self.approval))
        self.check("Paused", None)
        for bad in ({}, None, {**self.current, "skills": ""}, {**self.current, "host": True},
                    {**self.current, "runner": "unavailable — no inventory"}):
            self.control.write_text(json.dumps(dict(self.approval, approved=bad)))
            self.check("Paused", bad)
        for text in ("{", "[]", '{"mode":"paused",' + json.dumps(self.approval)[1:]):
            self.control.write_text(text)
            self.check("Paused")

    def test_wider_scope_requires_matching_explicit_owner_choice(self):
        legacy = {k: v for k, v in self.current.items() if k not in ("scope", "deployment")}
        self.control.write_text(json.dumps(dict(self.approval, approved=legacy)))
        self.check("Paused", legacy)
        current = dict(self.current, scope="application", deployment="on-merge")
        self.control.write_text(json.dumps(self.approval))
        self.check("Paused", current)
        self.control.write_text(json.dumps(dict(self.approval, approved=current)))
        self.check("Compatible", current)
        self.check("Paused", dict(current, deployment="manual"))
        for override in (dict(scope="routine"), dict(scope="auto"), dict(deployment="uncertain")):
            bad = {**current, **override}
            self.control.write_text(json.dumps(dict(self.approval, approved=bad)))
            self.check("Paused", bad)
