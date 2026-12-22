"""Exercise the two explicit communication commands through project setup."""
from pathlib import Path
import shutil
import tempfile
import unittest

import template_base
import upstream_registry
from test_bootstrap_project import PLAYBOOK_ROOT, bootstrap_project, upgrade_project


class CommunicationSkillsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)

    def bootstrap(self):
        return bootstrap_project.bootstrap_project(
            self.project, PLAYBOOK_ROOT, project_name="Example", ui="no", ci="copy"
        )

    def test_standard_install_has_both_explicit_commands_on_each_host(self):
        self.assertEqual(self.bootstrap().manual_reviews, [])
        registry = upstream_registry.load()
        for name in ("bro", "in-your-own-words"):
            skill = self.project / ".agents/skills" / name
            self.assertTrue((self.project / ".claude/skills" / name).samefile(skill))
            prompt = (skill / "SKILL.md").read_text()
            self.assertIn("disable-model-invocation: true", prompt)
            self.assertEqual(registry.harness_name(name, "claude"), "/" + name)
            self.assertEqual(registry.harness_name(name, "codex"), "$" + name)
            self.assertEqual(prompt, (PLAYBOOK_ROOT / "v0.5/skills" / name / "SKILL.md").read_text())
            picker = (skill / "agents/openai.yaml").read_text()
            self.assertIn("allow_implicit_invocation: false", picker)
            self.assertIn("$" + name, picker)

    def previous_inventory(self):
        self.bootstrap()
        state = self.project / ".playbook-state.yml"
        text = state.read_text()
        record = template_base.read_provenance(text)
        for path in list(record["files"]):
            if Path(path).parts[2:3] in (("bro",), ("in-your-own-words",)):
                del record["files"][path]
        for name in ("bro", "in-your-own-words"):
            alias = self.project / ".claude/skills" / name
            if alias.is_symlink():
                alias.unlink()
            for base in (self.project, self.project / ".playbook-base"):
                shutil.rmtree(base / ".agents/skills" / name)
        state.write_text(template_base.upsert_provenance(text, record))

    def test_upgrade_adds_both_commands_then_preserves_customizations(self):
        self.previous_inventory()
        self.assertEqual(upgrade_project.upgrade_project(self.project).manual_reviews, [])
        for name in ("bro", "in-your-own-words"):
            path = self.project / ".agents/skills" / name / "SKILL.md"
            self.assertTrue(path.is_file(), path)
            self.assertTrue((self.project / ".claude/skills" / name).samefile(path.parent))
            path.write_text(path.read_text() + "\nLocal choice.\n")
        again = upgrade_project.upgrade_project(self.project)
        self.assertEqual(again.manual_reviews, [])
        self.assertEqual(again.changed_files, [])

    def test_private_installer_or_unowned_copy_stops_before_installation(self):
        self.previous_inventory()
        state = self.project / ".playbook-state.yml"
        before = state.read_bytes()
        for existing in (".agents/skills/bro", ".claude/skills/in-your-own-words",
                         ".playbook/personal-skills/bro", ".codex/skills/bro",
                         ".claude/skills/productivity/bro", ".agents/skills/custom/bro",
                         ".playbook-base/.agents/skills/bro"):
            with self.subTest(existing=existing):
                path = self.project / existing / "SKILL.md"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("My own instructions")
                for action in (self.bootstrap, lambda: upgrade_project.upgrade_project(self.project)):
                    report = action()
                    self.assertTrue(any(existing in msg for msg in report.manual_reviews))
                    self.assertEqual(report.changed_files, [])
                    self.assertEqual(path.read_text(), "My own instructions")
                    self.assertEqual(state.read_bytes(), before)
                path.unlink()
                path.parent.rmdir()

    def test_existing_cloud_alias_is_safe_but_unrelated_link_is_not(self):
        self.bootstrap()
        alias = self.project / ".claude/skills/bro"
        self.assertTrue(alias.is_symlink())
        self.assertEqual(upgrade_project.upgrade_project(self.project).manual_reviews, [])
        alias.unlink()
        alias.symlink_to("../../.agents/skills/other", target_is_directory=True)
        self.assertTrue(upgrade_project.upgrade_project(self.project).manual_reviews)
        self.assertTrue(alias.is_symlink())

    def test_linked_prompt_cannot_replace_a_managed_command(self):
        self.bootstrap()
        prompt = self.project / ".agents/skills/bro/SKILL.md"
        saved = self.project / "original"
        prompt.rename(saved)
        prompt.symlink_to(saved)
        self.assertTrue(upgrade_project.upgrade_project(self.project).manual_reviews)
        self.assertTrue(prompt.is_symlink())

    def test_unowned_linked_base_cannot_write_to_unrelated_file(self):
        checkpoint = self.project / ".playbook-base/.agents/skills/bro/SKILL.md"
        saved = self.project / "saved"
        saved.write_text("Keep these bytes.")
        for action in (self.bootstrap, lambda: upgrade_project.upgrade_project(self.project)):
            checkpoint.parent.mkdir(parents=True, exist_ok=True)
            checkpoint.symlink_to(saved)
            self.assertTrue(action().manual_reviews)
            self.assertEqual(saved.read_text(), "Keep these bytes.")
            checkpoint.unlink()
            checkpoint.parent.rmdir()
            self.previous_inventory()

    def test_partial_ownership_cannot_adopt_an_unrelated_picker(self):
        self.bootstrap()
        state = self.project / ".playbook-state.yml"
        text = state.read_text()
        record = template_base.read_provenance(text)
        picker = ".agents/skills/bro/agents/openai.yaml"
        del record["files"][picker]
        state.write_text(template_base.upsert_provenance(text, record))
        before = state.read_bytes()
        self.assertTrue(upgrade_project.upgrade_project(self.project).manual_reviews)
        self.assertEqual(state.read_bytes(), before)

    def test_linked_bucket_and_legacy_command_are_checked_before_bootstrap(self):
        bucket = self.project / ".codex/skills/work"
        bucket.parent.mkdir(parents=True)
        original = self.project / "personal/bro/SKILL.md"
        original.parent.mkdir(parents=True)
        original.write_text("Keep this skill")
        bucket.symlink_to("../../personal", target_is_directory=True)
        legacy = self.project / ".claude/commands/work/in-your-own-words.md"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("Keep this command")
        reviews = self.bootstrap().manual_reviews
        self.assertTrue(any(".codex/skills/work/bro" in message for message in reviews))
        self.assertTrue(any(".claude/commands/work/in-your-own-words.md" in message for message in reviews))
        self.assertFalse((self.project / ".agents/skills/bro").exists())
