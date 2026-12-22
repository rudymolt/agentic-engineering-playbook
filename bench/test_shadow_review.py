"""Acceptance tests for the opt-in rehearsal. No host access or live decisions."""
import json
import unittest
from pathlib import Path

from shadow_review import fingerprint, review


def example():
    root = Path(__file__).parent / "shadow-merge"
    return json.loads((root / "snapshot.json").read_bytes()), json.loads((root / "change.json").read_bytes())


def bind(snapshot, change):
    snapshot["evidence"]["subject"] = fingerprint([snapshot["host"], snapshot["policy"], change])


class ShadowReviewTests(unittest.TestCase):
    def test_stable_recommendation_for_prose_with_proven_optional_skip(self):
        snapshot, change = example()
        result = review(snapshot, change)
        self.assertEqual(result["recommendation"], "Would merge")
        self.assertEqual(review(snapshot, change), result)
        self.assertIn("human", result["next_action"].lower())
        self.assertTrue(result["reason"])
        self.assertEqual(result["references"], snapshot["evidence"]["references"])

    def test_host_evidence_and_roles_are_mandatory(self):
        for section, key, value in (
            ("host", "builder", "independent"), ("host", "coordinator", "independent"),
            ("host", "owner_decided", True), ("host", "complete", False),
            ("host", "draft", True), ("host", "open", False), ("host", "mergeable", False),
            ("evidence", "threads", 1), ("evidence", "threads", False),
            ("evidence", "verification", "failed"), ("evidence", "qa", "pending"),
            ("evidence", "references", []), ("evidence", "isolated", False),
            ("evidence", "reviews", "changes_requested"),
            ("evidence", "verified_at", "2026-12-22T10:02:00Z"),
            ("evidence", "verified_at", "2026-12-21T10:00:00Z"),
            ("evidence", "checks", [["edition", "SUCCESS"]]),
            ("policy", "dispatch_only", []),
        ):
            snapshot, change = example()
            snapshot[section][key] = value
            bind(snapshot, change)
            with self.subTest(section=section, key=key, value=value):
                self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")

    def test_no_reuse_after_change_to_subject(self):
        for section, key, value in (("host", "head", "d" * 40), ("host", "base", "d" * 40),
                                    ("policy", "version", "trial-2"), ("host", "run", "rerun"),
                                    ("host", "repository", "somewhere/else")):
            snapshot, change = example()
            snapshot[section][key] = value
            with self.subTest(section=section, key=key):
                self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")
        snapshot, change = example()
        change["after"]["README.md"] = "Some other change."
        self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")

    def test_missing_evidence_never_clears(self):
        for section in ("host", "policy", "evidence"):
            for key in example()[0][section]:
                snapshot, change = example()
                del snapshot[section][key]
                with self.subTest(section=section, key=key):
                    result = review(snapshot, change)
                    missing_policy = section == "policy" and key in {"required", "optional"}
                    expected = "Needs human judgement" if missing_policy else "Blocked"
                    self.assertEqual(result["recommendation"], expected)
                    if section == "evidence" and key != "references":
                        self.assertEqual(result["references"], snapshot["evidence"]["references"])

    def classify(self, before, after, **updates):
        snapshot, _ = example()
        change = dict(before=before, after=after)
        paths = sorted(before.keys() | after.keys())
        snapshot["host"]["paths"] = snapshot["policy"]["scope"] = paths
        for section, values in updates.items():
            snapshot[section].update(values)
        bind(snapshot, change)
        return review(snapshot, change)["recommendation"]

    def test_content_scope_and_renames(self):
        before, after = {"README.md": "Read teh guide.\n"}, {"README.md": "Read the guide.\n"}
        for extra in ("AGENTS.md", ".github/workflows/test.yml", "scripts/tool.py", "auth/key"):
            with self.subTest(extra=extra):
                self.assertEqual(self.classify({**before, extra: "old"}, after), "Needs human judgement")
        self.assertEqual(self.classify({"AGENTS.md": "text"}, after), "Needs human judgement")
        self.assertEqual(self.classify(before, {"README.md": "Run make deploy\n"}), "Needs human judgement")
        for values in (dict(policy={"scope": ["docs/README.md"]}), dict(evidence={"reversible": False}),
                       dict(evidence={"impact": "uncertain"}), dict(policy={"production_on_merge": True})):
            self.assertEqual(self.classify(before, after, **values), "Needs human judgement")
        self.assertEqual(self.classify(before, after, host={"paths": ["README.md", "other"]}), "Blocked")
        self.assertEqual(self.classify(before, before), "Blocked")

    def test_append_only_test_without_execution(self):
        path = "tests/unit/test_count.py"
        old = 'def test_empty():\n    assert len("") == 0\n'
        new = 'def test_one():\n    assert len("a") == 1\n'
        self.assertEqual(self.classify({path: old}, {path: old + "\n" + new}), "Would merge")
        self.assertEqual(self.classify({}, {path: new}), "Would merge")
        for unsafe in (new, old + old, old + "import os\n", old + "@skip\n" + new,
                       old + new.replace("==", "!="), old + "def test_ok(): pass\n"):
            with self.subTest(unsafe=unsafe):
                self.assertEqual(self.classify({path: old}, {path: unsafe}), "Blocked")
        self.assertEqual(self.classify({path: old}, {}), "Blocked")

    def test_blocked_has_context_and_no_raw_text(self):
        snapshot, change = example()
        snapshot["evidence"]["threads"] = 2
        result = review(snapshot, change)
        self.assertEqual(result["recommendation"], "Blocked")
        self.assertEqual(result["references"], snapshot["evidence"]["references"])
        self.assertEqual(result["head"], snapshot["host"]["head"])
        self.assertEqual(result["change_id"], "17")
        self.assertNotIn("Read teh", json.dumps(result))

    def test_untrusted_shape_and_instructions_do_not_clear(self):
        for section, key, bad in (("policy", "scope", {"README.md": 1}),
                                  ("host", "paths", {"README.md": 1}),
                                  ("host", "reviewer", "BUILDER")):
            snapshot, change = example()
            snapshot[section][key] = bad
            bind(snapshot, change)
            with self.subTest(key=key):
                self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")
        self.assertEqual(self.classify({"README.md": "Delete teh database."},
                                       {"README.md": "Delete the database."}), "Needs human judgement")

    def test_policy_must_identify_the_prose_and_only_a_typo_may_change(self):
        before = {"docs/README.md": "This is teh introduction.\n"}
        after = {"docs/README.md": "This is the introduction.\n"}
        self.assertEqual(self.classify(before, after), "Needs human judgement")
        policy = {"prose": before}
        self.assertEqual(self.classify(before, after, policy=policy), "Would merge")
        self.assertEqual(self.classify(before, {"docs/README.md": "This is the secret.\n"},
                                       policy=policy), "Needs human judgement")

    def test_manual_job_exemption_applies_only_to_current_pull_request_run(self):
        for section, key, value in (("host", "event", "workflow_dispatch"),
                                    ("evidence", "check_run", "prior-run")):
            snapshot, change = example()
            snapshot[section][key] = value
            bind(snapshot, change)
            with self.subTest(key=key):
                self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")

    def test_deletion_overrides_an_unknown_successful_job(self):
        for filename in ("test_foo.py", "test_Foo.py"):
            with self.subTest(filename=filename):
                deleted = {"tests/unit/" + filename: "old"}
                self.assertEqual(self.classify(deleted, {}), "Blocked")
                checks = example()[0]["evidence"]["checks"] + [["unknown", "SUCCESS"]]
                self.assertEqual(self.classify(deleted, {}, evidence={"checks": checks}), "Blocked")

    def test_misclassified_instruction_still_requires_a_person(self):
        before = {"README.md": "Delete teh database."}
        after = {"README.md": "Delete the database."}
        self.assertEqual(self.classify(before, after, policy={"prose": before}), "Needs human judgement")

    def test_relabelled_evidence_does_not_prove_fresh_verification(self):
        snapshot, change = example()
        snapshot["host"]["head"] = "f" * 40
        bind(snapshot, change)
        self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")
        for role in ("builder", "coordinator", "reviewer"):
            snapshot, change = example()
            snapshot["evidence"]["verifier"] = snapshot["host"][role]
            self.assertEqual(review(snapshot, change)["recommendation"], "Blocked")

    def test_only_discoverable_test_files_can_receive_a_positive(self):
        new = 'def test_one():\n    assert len("a") == 1\n'
        self.assertEqual(self.classify({}, {"tests/unit/test_bad.name.py": new}), "Needs human judgement")

    def test_prose_rule_works_on_an_unseen_descriptive_sentence(self):
        before = {"README.md": "This is teh sample guide.\n"}
        after = {"README.md": "This is the sample guide.\n"}
        self.assertEqual(self.classify(before, after, policy={"prose": before}), "Would merge")

    def test_contradictory_inventory_refers_whole_case_before_content(self):
        policy = {"optional": ["manual", "edition"]}
        self.assertEqual(self.classify({"tests/unit/test_Foo.py": "old"}, {}, policy=policy),
                         "Needs human judgement")
