"""Exercise the shipped consumer launcher in disposable Cloud checkouts."""
from datetime import datetime, timezone
import hashlib
import json
import socket
import unittest
import uuid

from test_conductor_setup import SetupFixture, snapshot


class CloudReadinessTest(SetupFixture):
    def check(self, *extra, code=0, action='check-setup'):
        command = [*self.setup_command(*extra)[:-1], action]
        run = self.run_command(command, env={**self.env, 'CONDUCTOR_IS_LOCAL': '0'}, code=code)
        return json.loads(run.stdout)

    def test_cleanup_protection_is_explicit_scoped_and_repeatable(self):
        self.adopt()

        def git(*args):
            return self.run_command(['git', *args], cwd=self.project).stdout

        git('init', '-q')
        git('add', '.')
        lock = '.agents/skills/ai-playbook-deliver/manifest-lock.yml'
        git('rm', '--cached', lock)
        self.env['CONDUCTOR_BASE_DIR'] = str(self.project / 'evidence')
        receipt = self.project / 'evidence/cloud-setup-receipt.json'
        receipt.parent.mkdir()
        receipt.write_text('example')
        self.setup_report('0')
        exclude = self.project / '.git/info/exclude'
        exclude.write_text('# keep this\n/custom')
        unrelated = self.project / '.agents/skills/project-only/SKILL.md'
        unrelated.parent.mkdir()
        unrelated.write_text('project code')
        self.assertIn('.agents/.skill-provisioning', git('clean', '-nd'))
        self.check(action='protect-setup')
        self.assertTrue(exclude.read_text().startswith('# keep this\n/custom\n'))
        self.assertIn('project-only', git('clean', '-nd'))
        unrelated.unlink()
        before = snapshot(self.project)
        self.check(action='protect-setup')
        self.assertEqual(snapshot(self.project), before)
        git('clean', '-fd')  # Disposable fixture only.
        self.assertTrue(receipt.is_file())
        self.assertTrue((self.project / lock).is_file())
        self.assertTrue(self.check()['complete'])

    def managed_receipt(self):
        self.adopt()
        self.setup_report('0')
        self.run_command(['git', 'init', '-q'], cwd=self.project)
        self.run_command(['git', '-c', 'user.name=Fixture', '-c',
                          'user.email=fixture@users.noreply.github.com', 'commit',
                          '--allow-empty', '-qm', 'fixture'], cwd=self.project)
        head = self.run_command(['git', 'rev-parse', 'HEAD'], cwd=self.project).stdout.strip()
        identity = str(uuid.uuid4())
        self.env.update(CONDUCTOR_BASE_DIR=str(self.home), CONDUCTOR_WORKSPACE_ID=identity)
        args = ('--receipt-command', 'startup.sh')
        script = self.project / 'startup.sh'
        script.write_text('exit 0\n')
        path = self.home / 'cloud-setup-receipt.json'
        self.assertIn('receipt', self.check(*args, code=2)['repair'])
        proof = self.check()['source_resolution']
        now = datetime.now(timezone.utc).isoformat()
        receipt = dict(schema_version=1, route='managed', invocation_id=str(uuid.uuid4()),
                       consumer_head=head, command_sha256=hashlib.sha256(script.read_bytes()).hexdigest(),
                       workspace_id=identity, workspace_name='', hostname=socket.gethostname(), exit_code=0,
                       adopted_release_commit=proof['commit'], adopted_release_tag_object=proof['tag_object'],
                       start_utc=now, end_utc=now, start_monotonic_ns=1, end_monotonic_ns=2)
        return path, receipt, args

    def test_agent_identity_is_separate_from_a_missing_setup_identity(self):
        path, receipt, args = self.managed_receipt()
        identity = receipt['workspace_id']
        agent = (*args, '--allow-unbound-for-workspace', f' {identity.upper()} ')
        deferred = dict(receipt, schema_version=2, workspace_id=None)
        path.write_text(json.dumps(deferred))
        before = snapshot(self.project), snapshot(self.home)
        self.check(*args, code=2)  # Strict qualification never accepts an unbound receipt.
        result = self.check(*agent)
        self.assertTrue(result['complete'])
        self.assertEqual(result['startup'], 'unverified')
        self.assertEqual(result['agent_workspace'], 'matched')
        self.assertEqual(result['setup_workspace'], 'unbound')
        self.assertEqual(result['changed'], [])
        self.assertEqual((snapshot(self.project), snapshot(self.home)), before)

    def test_agent_check_never_overrides_a_bad_receipt_or_mismatched_identity(self):
        path, receipt, args = self.managed_receipt()
        identity = receipt['workspace_id']
        option = ('--allow-unbound-for-workspace', identity)
        deferred = dict(receipt, schema_version=2, workspace_id=None)
        path.write_text(json.dumps(deferred))
        self.check(*option, code=2)
        self.check(*args, *option, code=2, action='protect-setup')
        for expected in (str(uuid.uuid4()), identity + '----', identity[:5] + 'urn:' + identity[5:]):
            with self.subTest(expected=expected):
                self.check(*args, option[0], expected, code=2)
        for actual in ('', 'invalid', str(uuid.UUID(int=0)), str(uuid.uuid4()), '{' + identity):
            with self.subTest(actual=actual):
                self.env['CONDUCTOR_WORKSPACE_ID'] = actual
                self.check(*args, *option, code=2)
        self.env['CONDUCTOR_WORKSPACE_ID'] = identity
        for key, value in (('schema_version', 1), ('schema_version', 3),
                           ('workspace_id', ''), ('workspace_id', identity),
                           ('exit_code', 1), ('hostname', 'different.invalid'),
                           ('consumer_head', '0' * 40), ('command_sha256', '0' * 64),
                           ('adopted_release_tag_object', '0' * 40), ('end_monotonic_ns', 0)):
            with self.subTest(key=key, value=value):
                path.write_text(json.dumps({**deferred, key: value}))
                self.assertFalse(self.check(*args, *option, code=2)['complete'])
        path.write_text(json.dumps(dict(receipt, workspace_id=str(uuid.uuid4()))))
        self.check(*args, *option, code=2)
        path.write_text(json.dumps(receipt))
        self.assertEqual(self.check(*args, *option)['startup'], 'receipt-matched')

    def test_managed_receipt_must_match_this_workspace_command_and_release(self):
        path, receipt, args = self.managed_receipt()
        script = self.project / 'startup.sh'
        for key, value in (('workspace_id', ''), ('workspace_id', str(uuid.uuid4())),
                           ('workspace_name', None), ('exit_code', 1), ('consumer_head', '0' * 40),
                           ('adopted_release_commit', '0' * 40), ('end_monotonic_ns', 0)):
            with self.subTest(key=key):
                path.write_text(json.dumps({**receipt, key: value}))
                self.assertIn('receipt', self.check(*args, code=2)['repair'])
        path.write_text(json.dumps(receipt))
        self.assertEqual(self.check(*args)['startup'], 'receipt-matched')
        script.write_text('exit 1\n')
        self.assertIn('receipt', self.check(*args, code=2)['repair'])

    def test_missing_gstack_is_reported_without_creating_runtime_or_protection(self):
        self.adopt('--adopt-gstack')
        store = self.root / 'empty'
        self.setup_report('0', '--offline', '--runtime-store', str(self.root / 'prepare'), code=2)
        before = snapshot(self.project)
        result = self.check('--runtime-store', str(store), action='protect-setup', code=2)
        self.assertFalse(result['complete'])
        self.assertFalse(result['gstack']['runtime']['complete'])
        self.assertEqual(snapshot(self.project), before)
        self.assertFalse(store.exists())

    def test_missing_shared_skill_and_unsafe_git_metadata_are_preserved(self):
        self.adopt()
        installed = self.setup_report('0')
        self.run_command(['git', 'init', '-q'], cwd=self.project)
        exclude = self.project / '.git/info/exclude'
        exclude.unlink(missing_ok=True)
        target = self.root / 'outside'
        target.write_text('unrelated')
        exclude.symlink_to(target)
        self.assertIn('standalone', self.check(action='protect-setup', code=2)['repair'])
        self.assertEqual(target.read_text(), 'unrelated')
        exclude.unlink()
        self.assertIn('untracked adoption', self.check(action='protect-setup', code=2)['repair'])
        head = self.project / '.git/HEAD'
        copy = self.root / 'saved-head'
        head.rename(copy)
        head.symlink_to(copy)
        self.assertIn('standalone', self.check(action='protect-setup', code=2)['repair'])
        self.assertFalse(exclude.exists())
        head.unlink()
        copy.rename(head)
        skill = self.project / '.agents/skills' / installed['skills'][0]['name'] / 'SKILL.md'
        skill.unlink()
        before = snapshot(self.project)
        self.assertFalse(self.check(code=2)['complete'])
        self.assertEqual(snapshot(self.project), before)

    def test_cannot_acquire_or_write_a_launcher_when_checking(self):
        self.adopt()
        before = snapshot(self.project)
        for args in (('--acquire',), ('--write-launcher', str(self.project / 'new.pyz'))):
            self.assertFalse(self.check(*args, code=2)['complete'])
        self.assertEqual(snapshot(self.project), before)

    def test_missing_promised_blob_is_never_fetched_by_a_check(self):
        self.adopt()

        def git(*args):
            return self.run_command(['git', *args], cwd=self.project).stdout.strip()

        git('init', '-q')
        path = '.agents/skills/bro/SKILL.md'
        git('add', path)
        git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@users.noreply.github.com',
            'commit', '-qm', 'fixture')
        self.setup_report('0')
        remote = self.root / 'mirror'
        git('clone', '--bare', '--no-local', '.', str(remote))
        git('remote', 'add', 'origin', remote.as_uri())
        git('config', 'remote.origin.promisor', 'true')
        git('config', 'remote.origin.partialclonefilter', 'blob:none')
        oid = git('rev-parse', 'HEAD:' + path)
        objects = self.project / '.git/objects'
        (objects / oid[:2] / oid[2:]).unlink()
        (self.project / path).unlink()
        before = snapshot(objects)
        self.check(code=2)
        self.assertEqual(snapshot(objects), before)

    def test_inventory_is_read_only_before_and_after_late_setup_and_alias_loss(self):
        self.adopt()
        before = snapshot(self.project)
        cold = self.check(code=2)
        self.assertFalse(cold['complete'])
        self.assertTrue(cold['repair'])
        self.assertEqual(snapshot(self.project), before)
        self.setup_report('0')
        ready = snapshot(self.project)
        result = self.check()
        self.assertTrue(result['complete'])
        self.assertTrue(result['local_skills']['complete'])
        self.assertEqual(result['startup'], 'unverified')
        self.assertEqual(snapshot(self.project), ready)
        alias = next(p for p in (self.project / '.claude/skills').iterdir() if p.is_symlink())
        alias.unlink()
        damaged = snapshot(self.project)
        report = self.check(code=2)
        self.assertTrue(report['installation_complete'])
        self.assertIn(alias.name, report['repair'])
        self.assertEqual(snapshot(self.project), damaged)


if __name__ == '__main__':
    unittest.main()
