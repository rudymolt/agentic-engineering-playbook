"""Offline maintainer rehearsal on a synthetic release and isolated project."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v0.5/scripts"))
import test_custom_skill_bindings
import test_provision_skills


class UpgradeRehearsal(unittest.TestCase):
    def setUp(self):
        self.release = test_provision_skills.ProvisionSkillsTest()
        self.addCleanup(self.release.doCleanups)
        self.release.setUp()
        self.job = test_custom_skill_bindings.CustomBindingTests()
        self.addCleanup(self.job.doCleanups)
        self.job.setUp()
        self.release.project = self.job.project
        self.command = self.release.command
        self.command("install")
        self.job.save_custom()
        self.config = self.job.project / ".playbook-config.json"
        self.saved = self.config.read_bytes()
        self.check_choice()
        self.skills = self.job.project / ".agents/skills"
        self.release.change_bundle()

    def check_choice(self):
        self.assertEqual(self.config.read_bytes(), self.saved)
        code, result = self.job.stage_entry()
        self.assertEqual(code, 0)
        self.assertFalse(result["launched"])
        self.assertEqual(result["routes"][0]["binding"]["source_id"], self.job.identity)

    def check_preview(self, expected):
        before = self.job.stored_bytes()
        preview = self.command("preview")
        self.assertEqual(self.job.stored_bytes(), before)
        statuses = [item["installation"] for item in preview["skills"] if item["name"] == "tdd"]
        self.assertEqual(statuses, [expected], "expected one TDD entry with the reviewed status")
        return preview

    def test_upgrade_replay_and_restore(self):
        original = self.job.stored_bytes()
        self.check_preview("update_available")
        applied = self.command("install")
        self.assertTrue(applied["complete"])
        self.assertEqual(applied["changed"], ["tdd"])
        self.assertIn("Reviewed fixture update", (self.skills / "tdd/tests.md").read_text())
        self.check_choice()

        updated = self.job.stored_bytes()
        repeated = self.command("install")
        self.assertTrue(repeated["complete"])
        self.assertEqual(repeated["changed"], [])
        self.assertEqual(self.job.stored_bytes(), updated)
        self.check_choice()

        self.assertTrue(self.command("recover")["recovery_complete"])
        restored = self.job.stored_bytes()
        self.assertEqual({p: b for p, b in restored.items() if self.skills in p.parents},
                         {p: b for p, b in original.items() if self.skills in p.parents})
        self.check_choice()

    def test_edited_skill_is_preserved(self):
        edited = self.skills / "tdd/tests.md"
        edited.write_text("Project-owned instructions\n")
        before = self.job.stored_bytes()
        self.assertFalse(self.check_preview("conflict")["complete"])
        self.assertFalse(self.command("install", code=2)["complete"])
        self.assertEqual(self.job.stored_bytes(), before)
        self.check_choice()


if __name__ == "__main__":
    unittest.main()
