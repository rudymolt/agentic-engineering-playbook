"""Startup acceptance for complete, portable Playbook-owned skill trees."""
import json
import os
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_conductor_setup as fixtures


class LocalSkillSetupTest(fixtures.SetupFixture):
    def setUp(self):
        super().setUp()
        self.adopt()

    def test_communication_commands_share_one_customized_copy_on_both_hosts(self):
        codex = self.project / ".agents/skills/bro/SKILL.md"
        custom = codex.read_bytes() + b"\nUse the project vocabulary.\n"
        codex.write_bytes(custom)
        self.assertTrue(self.setup_report("0")["complete"])
        for name in ("bro", "in-your-own-words"):
            canonical = self.project / ".agents/skills" / name
            claude = self.project / ".claude/skills" / name
            self.assertTrue(claude.samefile(canonical))
        self.assertEqual(codex.read_bytes(), custom)
        self.assertEqual(self.setup_report("0")["changed"], [])

    def test_cloud_repair_will_not_compete_with_a_separate_installer(self):
        prompt = self.project / ".agents/skills/bro/SKILL.md"
        prompt.unlink()
        private = self.project / ".playbook/personal-skills/bro/SKILL.md"
        private.parent.mkdir(parents=True)
        private.write_text("Owned elsewhere")
        result = self.setup_report("0", code=2)
        self.assertFalse(result["local_skills"]["complete"])
        self.assertFalse(prompt.exists())
        self.assertEqual(private.read_text(), "Owned elsewhere")

    def test_missing_managed_support_is_restored_before_complete(self):
        path = self.project/'.agents/skills/model-router/references/chat-prompts.md'
        expected=path.read_bytes()
        path.unlink()
        result=self.setup_report('0')
        self.assertTrue(result['complete'])
        self.assertTrue(path.is_file(), 'setup certified readiness with missing skill support')
        self.assertEqual(path.read_bytes(),expected)
        before=fixtures.snapshot(self.project)
        self.assertEqual(self.setup_report('0')['changed'],[])
        self.assertEqual(fixtures.snapshot(self.project),before)

    def test_relocated_source_preserves_customization_and_refreshes_merge_base(self):
        path=self.project/'.agents/skills/model-router/SKILL.md'
        path.write_text(path.read_text()+'\nProject customization retained.\n')
        old=self.source
        moved=self.root/'recovered-source'
        old.rename(moved)
        self.source=moved
        self.env['GIT_CONFIG_KEY_0']='url.'+moved.as_uri()+'.insteadOf'
        result=self.setup_report('0')
        self.assertTrue(result['complete'])
        text=path.read_text()
        self.assertIn(str(moved),text)
        self.assertNotIn(str(old),text)
        self.assertIn('Project customization retained.',text)
        base=self.project/'.playbook-base/.agents/skills/model-router/SKILL.md'
        self.assertIn(str(moved),base.read_text())
        self.assertNotIn('Project customization retained.',base.read_text())

    def test_missing_delivery_support_is_restored_under_its_recorded_lock(self):
        root=self.project/'.agents/skills/ai-playbook-deliver'
        lock=json.loads((root/'manifest-lock.yml').read_text())
        entry=next(e for e in lock['owned_files'] if e['path']!='SKILL.md')
        path=root/entry['path'];expected=path.read_bytes();path.unlink()
        self.assertTrue(self.setup_report('0')['complete'])
        self.assertTrue(path.is_file(),'setup ignored missing delivery-owned support')
        self.assertEqual(path.read_bytes(),expected)

    def test_bad_base_blocks_repair_and_preserves_customizations(self):
        path=self.project/'.agents/skills/model-router/references/chat-prompts.md'
        path.unlink()
        base=self.project/'.playbook-base/.agents/skills/model-router/references/chat-prompts.md'
        base.write_text('unexplained base edit')
        result=self.setup_report('0',code=2)
        self.assertFalse(result['complete'])
        self.assertFalse(path.exists())
        self.assertEqual(base.read_text(),'unexplained base edit')

if __name__=='__main__':unittest.main()
