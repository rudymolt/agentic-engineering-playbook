"""Setup composition through the public launcher, in disposable projects/homes."""
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = 'https://github.com/' + 'rudy' + 'molt/agentic-engineering-playbook.git'


def snapshot(root):
    return {str(p.relative_to(root)): (os.readlink(p) if p.is_symlink() else
                                     p.read_bytes() if p.is_file() else None,
                                     p.lstat().st_mode, p.lstat().st_mtime_ns)
            for p in root.rglob('*')}


class SetupFixture(unittest.TestCase):
    """One release per suite and an independent writable clone per test."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'release with spaces'
        self.project = self.root / 'consumer'
        self.home = self.root / 'home'
        self.project.mkdir(); self.home.mkdir()
        self.env = {**os.environ, 'HOME': str(self.home), 'PYTHONPATH': '',
                    'PYTHONDONTWRITEBYTECODE': '1', 'GIT_CONFIG_NOSYSTEM': '1',
                    'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_TERMINAL_PROMPT': '0',
                    'GIT_CONFIG_COUNT': '1',
                    'GIT_CONFIG_KEY_0': 'url.' + self.source.as_uri() + '.insteadOf',
                    'GIT_CONFIG_VALUE_0': PUBLIC}
        for name in ('CONDUCTOR_WORKSPACE_NAME', 'CONDUCTOR_WORKSPACE_ID'):
            self.env.pop(name, None)
        self.run_command(['git', 'clone', '-q', '--no-hardlinks', str(self.seed), str(self.source)])
        for args in (('remote', 'remove', 'origin'), ('config', 'user.name', 'Fixture'),
                     ('config', 'user.email', 'fixture@users.noreply.github.com')):
            self.run_command(['git', '-C', str(self.source), *args])

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.seed = Path(temporary.name)
        env = {**os.environ, 'HOME': temporary.name, 'GIT_CONFIG_NOSYSTEM': '1',
               'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_COUNT': '0'}
        shutil.copytree(ROOT / 'v0.5', cls.seed / 'v0.5',
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        shutil.copy2(ROOT / 'LICENSE', cls.seed / 'LICENSE')
        for args in (('init', '-q'), ('config', 'user.name', 'Fixture'),
                     ('config', 'user.email', 'fixture@users.noreply.github.com'),
                     ('add', '.'), ('commit', '-qm', 'Synthetic reviewed release'),
                     ('tag', '-a', 'v0.5.999', '-m', 'Synthetic release'), ('repack', '-adq')):
            subprocess.run(['git', '-C', str(cls.seed), *args], check=True, env=env, timeout=45)

    def run_command(self, command, *, env=None, cwd=None, code=0):
        run = subprocess.run(command, env=env or self.env, cwd=cwd or self.root,
                             capture_output=True, text=True, timeout=45)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run

    def setup_command(self, *extra, project=None, source=None, candidate=False):
        project = project or self.project
        entry = (self.source / 'v0.5/scripts/recover-playbook-source.py' if candidate
                 else project / '.playbook/provision.pyz')
        return [sys.executable, '-B', str(entry), '--project', str(project),
                '--source', str(source or self.source), *(['--candidate'] if candidate else []),
                *extra, 'setup']

    def setup_report(self, host, *extra, code=0, **kwargs):
        env = {**self.env, 'CONDUCTOR_IS_LOCAL': host}
        if host is None:
            del env['CONDUCTOR_IS_LOCAL']
        run = self.run_command(self.setup_command(*extra, **kwargs), env=env, code=code)
        return json.loads(run.stdout)

    def adopt(self, *extra):
        bootstrap = [sys.executable, '-B', str(self.source / 'v0.5/scripts/bootstrap-project.py'),
                     str(self.project), '--playbook-path', str(self.source),
                     '--project-name', 'Fixture', '--ui', 'no', '--ci', 'copy',
                     '--adopt-skills', *extra]
        preview = self.run_command(bootstrap)
        plan = json.loads(next(line.split(': ', 1)[1] for line in preview.stdout.splitlines()
                               if line.startswith('Skill inventory adoption: ')))
        self.run_command([*bootstrap, '--inventory-revision', plan['inventory_revision'], '--apply'])


class ConductorSetupTest(SetupFixture):
    def test_release_fixture_cannot_modify_seed_or_share_objects(self):
        self.assertFalse((self.source / "LICENSE").samefile(self.seed / "LICENSE"))
        self.run_command(["git", "-C", str(self.source), "tag", "-d", "v0.5.999"])
        self.run_command(["git", "-C", str(self.seed), "rev-parse", "v0.5.999"])
        self.assertFalse((self.source / ".git/objects/info/alternates").exists())
        for entry in (self.source / ".git/objects").rglob("*"):
            if entry.is_file():
                self.assertEqual(entry.stat().st_nlink, 1)

    def test_explicit_gstack_adoption_replays_only_in_cloud_and_reports_incomplete_offline(self):
        self.adopt('--adopt-gstack')
        state = (self.project / '.playbook-state.yml').read_text()
        self.assertIn('gstack_sha256', state)
        before, home = snapshot(self.project), snapshot(self.home)
        local = self.setup_report('1')
        self.assertEqual(local['gstack']['status'], 'local-discovery-only')
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)
        self.adopt()  # Existing explicit gstack choice survives later inventory adoption.
        self.assertIn('gstack_sha256', (self.project / '.playbook-state.yml').read_text())
        cloud = self.setup_report('0', '--offline', code=2)
        self.assertFalse(cloud['complete'])
        self.assertFalse(cloud['gstack']['runtime']['complete'])
        self.assertEqual(cloud['gstack']['discovery'], 'unverified')
        self.assertIn('repair', cloud['gstack'])

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_workspace_identity_metadata_does_not_gate_installation_or_hide_child_failure(self):
        import tomllib
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        (self.project / 'prior-setup.sh').write_text(
            'printf "project setup\\n"\nexit "${SETUP_TEST_STATUS:-0}"\n')
        original = 'sh ./prior-setup.sh'
        settings.write_text('[scripts]\nsetup = ' + json.dumps(original) + '\n')
        self.adopt('--conductor-setup')
        command = tomllib.loads(settings.read_text())['scripts']['setup']
        self.setup_report('0')  # Complete initial installation before preservation checks.
        before, home = snapshot(self.project), snapshot(self.home)
        workspace_id = '11111111-1111-4111-8111-111111111111'
        cases = (
            ('name-and-id', 'Fixture workspace', workspace_id),
            ('id-only', None, workspace_id),
            ('empty-name', '', workspace_id),
            ('whitespace-name', ' \t ', workspace_id),
            ('invalid-id', 'Fixture workspace', 'invalid'),
            ('unavailable', None, None),
            ('name-only', 'Fixture workspace', None),
            ('empty-id', None, ''),
            ('whitespace-id', None, ' \t '),
        )
        shells = [shutil.which('sh')]
        if shutil.which('bash'):
            shells.append(shutil.which('bash'))
        for label, name, identity in cases:
            for host in ('1', '0'):
                env = {**self.env, 'CONDUCTOR_IS_LOCAL': host,
                       'CONDUCTOR_WORKSPACE_PATH': str(self.project),
                       'SETUP_TEST_STATUS': '0'}
                for key, value in (('CONDUCTOR_WORKSPACE_NAME', name),
                                   ('CONDUCTOR_WORKSPACE_ID', identity)):
                    if value is not None:
                        env[key] = value
                with self.subTest(case=label, host=host, route='launcher'):
                    run = self.run_command(self.setup_command(), env=env)
                    report = json.loads(run.stdout)
                    self.assertEqual(report['setup']['action'], 'discover' if host == '1' else 'install')
                    if host == '0':
                        self.assertTrue(report['complete'])
                for shell in shells:
                    with self.subTest(case=label, host=host, shell=shell):
                        run = self.run_command([shell, '-c', command], cwd=self.project, env=env)
                        self.assertTrue(run.stdout.startswith('project setup\n'))
                        report = json.loads(run.stdout.partition('\n')[2])
                        self.assertEqual(report['setup']['action'], 'discover' if host == '1' else 'install')
                        if host == '0':
                            self.assertTrue(report['complete'])
                        self.assertEqual(report['setup']['host'], 'local' if host == '1' else 'cloud')
                        failed = self.run_command([shell, '-c', command], cwd=self.project,
                                                  env={**env, 'SETUP_TEST_STATUS': '7'}, code=7)
                        self.assertIn('Prior project setup failed', failed.stderr)
                        self.assertEqual(failed.stdout, 'project setup\n')
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)

    def test_invalid_gstack_cache_rejects_before_any_skill_writes(self):
        self.adopt('--adopt-gstack')
        before = snapshot(self.project)
        env = {**self.env, 'CONDUCTOR_IS_LOCAL': '0', 'XDG_CACHE_HOME': 'relative-cache'}
        result = json.loads(self.run_command(self.setup_command(), env=env, code=2).stdout)
        self.assertIn('absolute', result['error'])
        self.assertEqual(result['changed'], [])
        self.assertEqual(snapshot(self.project), before)

    def test_late_setup_exception_keeps_the_completed_install_report(self):
        self.adopt('--adopt-gstack')
        # Execute the same launcher entry with a late failure at the runtime boundary.
        # Source validation and the standard installation still use the real CLI.
        script = self.source / 'v0.5/scripts/recover-playbook-source.py'
        wrapper = ('import runpy,sys; sys.path.insert(0,' + repr(str(script.parent)) + '); '
                   'm=runpy.run_path(' + repr(str(script)) + '); '
                   'm["main"].__globals__["setup_gstack"]=lambda *a: (_ for _ in ()).throw(ValueError("late fixture failure")); '
                   'raise SystemExit(m["main"](sys.argv[1:]))')
        command = [sys.executable, '-B', '-c', wrapper, *self.setup_command()[3:]]
        env = {**self.env, 'CONDUCTOR_IS_LOCAL': '0', 'XDG_CACHE_HOME': str(self.home / '.cache')}
        result = json.loads(self.run_command(command, env=env, code=2).stdout)
        self.assertEqual(result['error'], 'late fixture failure')
        self.assertTrue(result['changed'])
        self.assertEqual(len(result['skills']), 20)
        self.assertTrue((self.project / '.agents/skills/improve-codebase-architecture/SKILL.md').is_file())

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_explicit_setup_adoption_composes_quoted_commands_exports_and_repeats(self):
        import tomllib
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        marker = self.root / 'prior setup; literal.txt'
        original = 'export SETUP_FIXTURE=kept\nprintf "%s\\n" "$SETUP_FIXTURE" >> ' + shlex.quote(str(marker))
        content = '# Project settings stay owned\n[scripts]\nsetup = ' + json.dumps(original) + '\nrun = "keep run"\n'
        settings.write_text(content)
        self.adopt('--conductor-setup')
        configured = settings.read_text()
        self.assertIn('# Project settings stay owned', configured)
        parsed = tomllib.loads(configured)
        self.assertEqual(parsed['scripts']['run'], 'keep run')
        self.assertTrue(parsed['scripts']['setup'].startswith(original + '\n'))
        self.assertTrue((self.project / '.playbook/conductor-setup.sh').is_file())
        before = snapshot(self.project)
        self.adopt('--conductor-setup')
        self.assertEqual(snapshot(self.project), before)
        home = snapshot(self.home)
        for host in ('1', '0'):
            run = self.run_command([shutil.which('sh'), '-c', parsed['scripts']['setup']],
                                   cwd=self.project, env={**self.env, 'CONDUCTOR_IS_LOCAL': host,
                                                         'CONDUCTOR_WORKSPACE_PATH': str(self.project)})
            self.assertEqual(json.loads(run.stdout)['setup']['host'], 'local' if host == '1' else 'cloud')
            if host == '1':
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)
        self.assertEqual(marker.read_text(), 'kept\nkept\n')

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_upgrade_setup_preview_is_read_only_and_preserves_multiline_settings(self):
        import tomllib
        self.adopt()
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        original = '# Owned\n[scripts]\nsetup = \'\'\'export FROM_PRIOR=yes\nprintf "prior\\n"\n\'\'\' # Retain setup context\narchive = "keep archive"\n[scripts.run.dev]\ncommand = "keep dev"\n'
        settings.write_text(original)
        command = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills', '--conductor-setup']
        before, home = snapshot(self.project), snapshot(self.home)
        preview = self.run_command([*command, '--plan'])
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)
        plan = json.loads(next(line.split(': ', 1)[1] for line in preview.stdout.splitlines()
                               if line.startswith('Skill inventory adoption: ')))
        self.assertIn('conductor_setup', plan)
        self.assertTrue(plan['conductor_setup']['setup_after'].startswith('export FROM_PRIOR=yes\n'))
        self.run_command([*command, '--apply-safe', '--inventory-revision', plan['inventory_revision']])
        parsed = tomllib.loads(settings.read_text())
        self.assertTrue(parsed['scripts']['setup'].startswith('export FROM_PRIOR=yes\nprintf "prior\\n"\n'))
        self.assertEqual(parsed['scripts']['archive'], 'keep archive')
        self.assertEqual(parsed['scripts']['run']['dev']['command'], 'keep dev')
        self.assertIn('# Owned', settings.read_text())
        self.assertIn('# Retain setup context', settings.read_text())
        before = snapshot(self.project)
        self.adopt('--conductor-setup')
        self.assertEqual(snapshot(self.project), before)

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_composed_setup_preserves_prior_failure_and_reports_missing_toolchain(self):
        import tomllib
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        settings.write_text('[scripts]\nsetup = "false"\n')
        self.adopt('--conductor-setup')
        command = tomllib.loads(settings.read_text())['scripts']['setup']
        before = snapshot(self.project)
        failed = self.run_command([shutil.which('sh'), '-c', command], cwd=self.project,
                         env={**self.env, 'CONDUCTOR_IS_LOCAL': '0',
                              'CONDUCTOR_WORKSPACE_PATH': str(self.project)}, code=1)
        self.assertIn('Prior project setup failed', failed.stderr)
        self.assertEqual(snapshot(self.project), before)
        hook = self.project / '.playbook/conductor-setup.sh'
        empty = self.root / 'empty-path'; empty.mkdir()
        run = self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                               env={**self.env, 'PATH': str(empty), 'CONDUCTOR_IS_LOCAL': '0'}, code=2)
        self.assertIn('Python 3.9+', run.stderr)
        self.assertNotIn('Traceback', run.stderr)
        self.assertEqual(snapshot(self.project), before)

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_setup_preview_refuses_legacy_linked_or_customized_inputs_without_writes(self):
        self.adopt('--conductor-setup')
        settings = self.project / '.conductor/settings.toml'
        script = self.project / '.playbook/conductor-setup.sh'
        original_settings, original_script = settings.read_bytes(), script.read_bytes()
        command = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills', '--conductor-setup', '--plan']
        for case in ('legacy', 'legacy-shared', 'linked', 'script', 'exit', 'suffix'):
            with self.subTest(case=case):
                settings.write_bytes(original_settings)
                script.write_bytes(original_script)
                legacy = self.project / ('.conductor/settings.json' if case == 'legacy-shared' else 'conductor.json')
                if case in ('legacy', 'legacy-shared'):
                    legacy.write_text('{"scripts":{"setup":"keep"}}')
                elif case == 'linked':
                    target = self.root / 'owned-settings.toml'
                    target.write_bytes(original_settings)
                    settings.unlink(); settings.symlink_to(target)
                elif case == 'script':
                    script.write_bytes(original_script + b'\n# user customization\n')
                elif case == 'exit':
                    settings.write_text('[scripts]\nsetup = "exit 0"\n')
                else:
                    settings.write_text(settings.read_text().replace('sh .playbook/conductor-setup.sh', 'sh custom-hook.sh'))
                before, home = snapshot(self.project), snapshot(self.home)
                rejected = self.run_command(command, code=2)
                self.assertIn('preserve', rejected.stderr)
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)
                if settings.is_symlink():
                    settings.unlink()
                if legacy.exists():
                    legacy.unlink()

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_failed_setup_apply_restores_hook_and_prior_adoption(self):
        self.adopt()
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        settings.write_text('[scripts]\nsetup = "keep project setup"\n')
        settings.chmod(0o444)
        self.addCleanup(lambda: settings.chmod(0o644) if settings.exists() else None)
        launcher = self.project / '.playbook/provision.pyz'
        launcher_before = launcher.read_bytes()
        before = snapshot(settings.parent)
        state = self.project / '.playbook-state.yml'
        record = next(s for s in state.read_text().splitlines() if s.startswith('skill_provisioning:'))
        command = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills', '--conductor-setup']
        # Privileged Linux qualification can override mode 0444. Drop those
        # capabilities in the CLI subprocess so the write really does fail.
        if sys.platform == 'linux' and os.access(settings, os.W_OK):
            command = ['setpriv', '--bounding-set=-all', '--inh-caps=-all',
                       '--ambient-caps=-all', *command]
        preview = self.run_command([*command, '--plan'])
        plan = json.loads(next(line.split(': ', 1)[1] for line in preview.stdout.splitlines()
                               if line.startswith('Skill inventory adoption: ')))
        failed = self.run_command(
            [*command, '--apply-safe', '--inventory-revision', plan['inventory_revision']], code=2)
        self.assertRegex(failed.stdout, rf'\[Errno {errno.EACCES}\].*settings\.toml')
        self.assertEqual(snapshot(settings.parent), before)
        self.assertEqual(launcher.read_bytes(), launcher_before)
        self.assertIn(record, state.read_text())
        self.assertFalse((self.project / '.playbook/conductor-setup.sh').exists())

    def test_alias_parent_links_and_existing_dangling_or_wrong_links_are_preserved(self):
        self.adopt()
        self.setup_report('0')
        alias = self.project / '.claude/skills/tdd'
        external = self.root / 'external-alias'
        external.mkdir(); (external / 'owned.txt').write_text('Keep external content\n')
        for destination in (external, self.root / 'missing-alias-target'):
            alias.unlink(); alias.symlink_to(destination, target_is_directory=True)
            before, outside = snapshot(self.project), snapshot(external)
            self.setup_report('0', code=2)
            self.assertEqual(snapshot(self.project), before)
            self.assertEqual(snapshot(external), outside)
        skills = self.project / '.claude/skills'
        skills.rename(self.root / 'saved-aliases')
        skills.symlink_to(external, target_is_directory=True)
        before, outside = snapshot(self.project), snapshot(external)
        self.setup_report('0', code=2)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(external), outside)

    def test_missing_source_dependency_reports_repair_without_traceback_or_mutation(self):
        (self.source / 'v0.5/scripts/provisioning_state.py').unlink()
        for args in (('add', '.'), ('commit', '-qm', 'Fixture with missing runtime dependency'),
                     ('tag', '-fa', 'v0.5.999', '-m', 'Missing dependency fixture')):
            self.run_command(['git', '-C', str(self.source), *args])
        self.adopt()
        before, home = snapshot(self.project), snapshot(self.home)
        refused = self.setup_report('0', code=2)
        self.assertIn('provisioner failed', refused['repair'])
        self.assertNotIn('Traceback', json.dumps(refused))
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)

    @unittest.skipIf(sys.version_info < (3, 11), 'shared settings inspection requires Python 3.11+')
    def test_shared_maintainer_settings_use_candidate_without_consumer_bootstrap(self):
        import tomllib
        settings = tomllib.loads((ROOT / '.conductor/settings.toml').read_text())
        self.assertEqual(settings['$schema'], 'https://conductor.build/schemas/settings.repo.schema.json')
        self.assertNotEqual(self.source, ROOT)
        for host in ('1', '0'):
            run = self.run_command([shutil.which('sh'), '-c', settings['scripts']['setup']],
                                   cwd=self.source, env={**self.env, 'CONDUCTOR_IS_LOCAL': host})
            self.assertEqual(json.loads(run.stdout)['source']['kind'], 'maintainer-candidate')
            self.assertFalse((self.source / '.playbook-state.yml').exists())
            self.assertFalse((self.source / '.playbook/provision.pyz').exists())

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_local_hook_names_missing_source_and_reuses_an_explicitly_recovered_exact_cache(self):
        self.adopt('--conductor-setup')
        recorded = str(self.source)
        remote = self.root / 'teammate remote; literal'
        self.source.rename(remote)
        env = {**self.env, 'GIT_CONFIG_KEY_0': 'url.' + remote.as_uri() + '.insteadOf'}
        hook = self.project / '.playbook/conductor-setup.sh'
        local = {**env, 'CONDUCTOR_IS_LOCAL': '1'}
        before, home = snapshot(self.project), snapshot(self.home)
        refused = json.loads(self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                              env=local, code=2).stdout)
        self.assertIn(recorded, refused['repair'])
        self.assertIn('--acquire', refused['repair'])
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))
        # The printed repair is an explicit, separate recovery; setup itself never downloads.
        cache = self.home / '.cache/agentic-engineering-playbook/sources'
        self.run_command([sys.executable, '-B', str(self.project / '.playbook/provision.pyz'),
                          '--project', str(self.project), '--source', recorded, '--acquire',
                          '--cache-dir', str(cache), 'preview'], env=env)
        self.assertEqual(snapshot(self.project), before)
        home = snapshot(self.home)
        report = json.loads(self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                             env=local).stdout)
        self.assertEqual(report['source_resolution']['mode'], 'reused')
        self.assertTrue(report['source_resolution']['path'].startswith(str(cache.resolve())))
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))

    def test_moved_recorded_source_falls_back_to_the_verified_exact_cache(self):
        self.adopt('--conductor-setup')
        hook = self.project / '.playbook/conductor-setup.sh'
        (self.source / 'later.md').write_text('Later development\n')
        for args in (('add', '.'), ('commit', '-qm', 'Move the recorded checkout')):
            self.run_command(['git', '-C', str(self.source), *args])
        local = {**self.env, 'CONDUCTOR_IS_LOCAL': '1'}
        before, home = snapshot(self.project), snapshot(self.home)
        refused = json.loads(self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                              env=local, code=2).stdout)
        self.assertIn('--acquire', refused['repair'])
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))
        cloud = json.loads(self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                            env={**self.env, 'CONDUCTOR_IS_LOCAL': '0'}).stdout)
        self.assertTrue(cloud['complete'])
        self.assertEqual(cloud['source_resolution']['mode'], 'acquired')
        self.assertTrue((self.source / 'later.md').is_file())
        before, home = snapshot(self.project), snapshot(self.home)
        report = json.loads(self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                             env=local).stdout)
        self.assertEqual(report['source_resolution']['path'], cloud['source_resolution']['path'])
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))

    def test_recovery_prunes_only_owned_dangling_aliases_and_wires_delivery(self):
        self.adopt()
        self.assertTrue((self.project / '.agents/skills/ai-playbook-deliver/SKILL.md').is_file())
        self.setup_report('0')
        self.assertEqual(os.readlink(self.project / '.claude/skills/ai-playbook-deliver'),
                         '../../.agents/skills/ai-playbook-deliver')
        user_link = self.project / '.claude/skills/user-owned'
        user_link.symlink_to('../../elsewhere/user-owned')
        self.run_command([sys.executable, '-B', str(self.project / '.playbook/provision.pyz'),
                          '--project', str(self.project), '--source', str(self.source), 'recover'])
        aliases = self.project / '.claude/skills'
        dangling = [p.name for p in aliases.iterdir() if p.is_symlink() and not p.exists()]
        self.assertEqual(dangling, ['user-owned'])
        self.assertEqual(os.readlink(user_link), '../../elsewhere/user-owned')
        self.assertTrue((aliases / 'ai-playbook-deliver').exists())
        self.setup_report('0')
        self.assertTrue((aliases / 'tdd/SKILL.md').is_file())

    def test_fresh_cloud_content_conflict_wires_other_skills_and_completes_after_retention(self):
        self.adopt()
        bundled = self.source / 'v0.5/bundles/mattpocock-skills'
        conflict = self.project / '.agents/skills/tdd'
        shutil.copytree(bundled / 'tdd', conflict)
        shutil.copy2(bundled / 'LICENSE', conflict / 'LICENSE')
        custom = conflict / 'tests.md'
        custom.write_bytes(custom.read_bytes() + b'\nCommitted project guidance\n')
        custom.chmod(0o640)
        for args in (('init', '-q'), ('config', 'user.name', 'Fixture'),
                     ('config', 'user.email', 'fixture@users.noreply.github.com'),
                     ('add', '.agents/skills/tdd'), ('commit', '-qm', 'Fresh customization')):
            self.run_command(['git', '-C', str(self.project), *args])
        legacy = self.project / '.claude/commands/code-review.md'
        legacy.parent.mkdir(parents=True)
        legacy.write_bytes(b'Keep this Claude command')
        (self.home / 'keep.txt').write_bytes(b'Preserve home')
        before, home = snapshot(self.project), snapshot(self.home)
        self.setup_report('1')
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))
        preserved = snapshot(conflict)
        partial = self.setup_report('0', code=2)
        self.assertFalse(partial['complete'])
        self.assertFalse(partial['installation_complete'])
        self.assertEqual(next(r['installation'] for r in partial['skills'] if r['name'] == 'tdd'), 'conflict')
        aliases = {r['path']: r for r in partial['discovery_aliases'] if r['runtime'] == 'claude'}
        self.assertEqual(aliases['.claude/skills/grilling']['status'], 'linked')
        self.assertEqual(aliases['.claude/skills/tdd']['status'], 'withheld')
        self.assertIn('retain --skill tdd', partial['repair'])
        self.assertIn('.claude/skills/tdd', partial['repair'])
        self.assertIn('.claude/skills/code-review', partial['repair'])
        self.assertFalse((self.project / '.claude/skills/tdd').exists())
        for row in partial['skills']:
            if row['name'] in ('tdd', 'code-review'):
                continue
            alias = self.project / '.claude/skills' / row['name']
            self.assertTrue(alias.is_symlink())
            target = self.project / '.agents/skills' / row['name']
            self.assertEqual(snapshot(alias), snapshot(target))
        self.assertEqual(snapshot(conflict), preserved)
        self.assertEqual(snapshot(self.home), home)
        before = snapshot(self.project)
        self.assertEqual(self.setup_report('0', code=2)['changed'], [])
        self.assertEqual(snapshot(self.project), before)
        self.setup_report('1')
        self.assertEqual(snapshot(self.project), before)
        self.run_command([sys.executable, '-B', str(self.project / '.playbook/provision.pyz'),
                          '--project', str(self.project), '--source', str(self.source),
                          'retain', '--skill', 'tdd'])
        legacy.rename(self.project / 'saved-command.md')
        completed = self.setup_report('0')
        self.assertTrue(completed['complete'])
        self.assertTrue((self.project / '.claude/skills/tdd').is_symlink())
        self.assertEqual(snapshot(conflict), preserved)
        before = snapshot(self.project)
        self.assertEqual(self.setup_report('0')['changed'], [])
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)

    def test_cloud_rerun_after_later_edit_keeps_installation_history_and_aliases(self):
        self.adopt()
        self.setup_report('0')
        state = self.project / '.agents/.skill-provisioning/state.json'
        recorded = state.read_bytes()
        edited = self.project / '.agents/skills/grilling/SKILL.md'
        edited.write_bytes(edited.read_bytes() + b'\nLater VM-only edit\n')
        before = snapshot(self.project)
        refused = self.setup_report('0', code=2)
        self.assertIn('grilling', refused['error'])
        self.assertEqual(state.read_bytes(), recorded)
        self.assertEqual(snapshot(self.project), before)
        grilling = [r for r in refused['discovery_aliases'] if r['path'].endswith('/grilling')]
        self.assertEqual({(r['runtime'], r['status']) for r in grilling},
                         {('codex', 'withheld'), ('claude', 'withheld')})
        self.assertEqual(next(r['endpoint'] for r in grilling if r['runtime'] == 'claude'), 'linked')

    def test_withheld_skill_reports_existing_alias_and_partial_install_prunes_owned_links(self):
        self.adopt()
        bundled = self.source / 'v0.5/bundles/mattpocock-skills'
        conflict = self.project / '.agents/skills/tdd'
        shutil.copytree(bundled / 'tdd', conflict)
        shutil.copy2(bundled / 'LICENSE', conflict / 'LICENSE')
        (conflict / 'tests.md').write_text('Committed project guidance\n')
        alias = self.project / '.claude/skills/tdd'
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.symlink_to('../../.agents/skills/tdd', target_is_directory=True)
        partial = self.setup_report('0', code=2)
        rows = {(r['runtime'], r['path']): r for r in partial['discovery_aliases']}
        self.assertEqual(rows[('codex', '.agents/skills/tdd')]['status'], 'withheld')
        self.assertEqual(rows[('claude', '.claude/skills/tdd')]['endpoint'], 'linked')
        self.assertEqual(os.readlink(alias), '../../.agents/skills/tdd')
        retired = self.project / '.claude/skills/retired-skill'
        retired.symlink_to('../../.agents/skills/retired-skill')
        user = self.project / '.claude/skills/user-link'
        user.symlink_to('../../elsewhere/user-link')
        pruned = json.loads(self.run_command(
            [sys.executable, '-B', str(self.project / '.playbook/provision.pyz'), '--project',
             str(self.project), '--source', str(self.source), 'install'], code=2).stdout)
        self.assertIn('.claude/skills/retired-skill', pruned['changed'])
        self.assertFalse(retired.is_symlink())
        self.assertEqual(os.readlink(user), '../../elsewhere/user-link')
        self.assertEqual(os.readlink(alias), '../../.agents/skills/tdd')
        self.assertEqual((conflict / 'tests.md').read_text(), 'Committed project guidance\n')

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_refused_cloud_setup_still_reports_skills_at_the_older_release(self):
        self.adopt('--conductor-setup')
        self.setup_report('0')
        changed = self.source / 'v0.5/bundles/mattpocock-skills/tdd/tests.md'
        changed.write_bytes(changed.read_bytes() + b'\nNext reviewed release\n')
        manifest_path = self.source / 'v0.5/bundles/mattpocock-skills/integrity.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['files']['tdd/tests.md'] = {'sha256': hashlib.sha256(changed.read_bytes()).hexdigest(),
                                             'size': len(changed.read_bytes())}
        manifest_path.write_text(json.dumps(manifest))
        for args in (('add', '.'), ('commit', '-qm', 'Next synthetic release'),
                     ('tag', '-a', 'v0.5.1000', '-m', 'Next synthetic release')):
            self.run_command(['git', '-C', str(self.source), *args])
        upgrade = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills']
        plan = json.loads(next(line.split(': ', 1)[1] for line in
                               self.run_command([*upgrade, '--plan']).stdout.splitlines()
                               if line.startswith('Skill inventory adoption: ')))
        self.run_command([*upgrade, '--apply-safe', '--inventory-revision', plan['inventory_revision']])
        edited = self.project / '.agents/skills/grilling/SKILL.md'
        edited.write_bytes(edited.read_bytes() + b'\nLater VM-only edit\n')
        before = snapshot(self.project)
        refused = self.setup_report('0', code=2)
        self.assertIn('grilling', refused['error'])
        rows = {(r['runtime'], r['path']): r['status'] for r in refused['discovery_aliases']}
        self.assertEqual(rows[('codex', '.agents/skills/tdd')], 'canonical')
        self.assertEqual(rows[('claude', '.claude/skills/tdd')], 'linked')
        self.assertEqual(snapshot(self.project), before)

    def test_cloud_setup_withholds_only_conflicting_claude_aliases(self):
        self.adopt()
        legacy = self.project / '.claude/commands/tdd.md'
        legacy.parent.mkdir(parents=True)
        legacy.write_text('Keep the project command\n')
        refused = self.setup_report('0', code=2)
        self.assertTrue(refused['installation_complete'])
        self.assertFalse(refused['complete'])
        self.assertIn('tdd', refused['repair'])
        rows = {a['path']: a['status'] for a in refused['discovery_aliases'] if a['runtime'] == 'claude'}
        self.assertEqual(rows.pop('.claude/skills/tdd'), 'conflict')
        self.assertTrue(rows and set(rows.values()) == {'linked'}, rows)
        self.assertTrue((self.project / '.claude/skills/grilling').is_symlink())
        self.assertFalse((self.project / '.claude/skills/tdd').exists())
        self.assertEqual(legacy.read_text(), 'Keep the project command\n')
        before = snapshot(self.project)
        self.assertEqual(self.setup_report('0', code=2)['changed'], [])
        self.assertEqual(snapshot(self.project), before)

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_adopt_only_upgrade_refreshes_pristine_hook_and_keeps_setup_reconcilable(self):
        self.adopt('--conductor-setup')
        hook = self.project / '.playbook/conductor-setup.sh'
        released = self.source / 'v0.5/scripts/conductor-setup.sh'
        released.write_bytes(released.read_bytes() + b'# Next reviewed release\n')
        for args in (('add', '.'), ('commit', '-qm', 'Next synthetic release'),
                     ('tag', '-a', 'v0.5.1000', '-m', 'Next synthetic release')):
            self.run_command(['git', '-C', str(self.source), *args])
        upgrade = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills']
        for extra in ((), ('--conductor-setup',)):
            with self.subTest(extra=extra):
                plan = json.loads(next(line.split(': ', 1)[1] for line in
                                       self.run_command([*upgrade, *extra, '--plan']).stdout.splitlines()
                                       if line.startswith('Skill inventory adoption: ')))
                self.run_command([*upgrade, *extra, '--apply-safe', '--inventory-revision',
                                  plan['inventory_revision']])
                self.assertEqual(hook.read_bytes(), released.read_bytes())
        hook.write_bytes(hook.read_bytes() + b'# user customization\n')
        customized = snapshot(self.project)
        rejected = self.run_command([*upgrade, '--conductor-setup', '--plan'], code=2)
        self.assertIn('customized conductor-setup.sh', rejected.stderr)
        self.assertEqual(snapshot(self.project), customized)

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_composition_keeps_non_ascii_and_names_unscannable_or_undecodable_setup(self):
        import tomllib
        settings = self.project / '.conductor/settings.toml'
        settings.parent.mkdir()
        original = 'printf "%s\\n" "\U0001F680 ready"'
        settings.write_text('[scripts]\nsetup = ' + json.dumps(original, ensure_ascii=False) + '\n')
        self.adopt('--conductor-setup')
        self.assertTrue(tomllib.loads(settings.read_text())['scripts']['setup'].startswith(original + '\n'))
        command = [sys.executable, '-B', str(self.source / 'v0.5/scripts/upgrade-project.py'),
                   str(self.project), '--adopt-skills', '--conductor-setup', '--plan']
        heredoc = "[scripts]\nsetup = '''cat <<EOF\nO'Brien\nEOF\n'''\n"
        for case, content, expected in (('heredoc', heredoc, 'project helper'),
                                        ('encoding', b'[scripts]\nsetup = "caf\xe9"\n', 'UTF-8'),
                                        ('shared-json', None, '.conductor/settings.json')):
            with self.subTest(case=case):
                if case == 'shared-json':
                    (self.project / '.conductor/settings.json').write_text('{"scripts":{"setup":"keep"}}')
                elif isinstance(content, bytes):
                    settings.write_bytes(content)
                else:
                    settings.write_text(content)
                before = snapshot(self.project)
                rejected = self.run_command(command, code=2)
                self.assertIn(expected, rejected.stderr)
                self.assertNotIn('Traceback', rejected.stderr)
                self.assertEqual(snapshot(self.project), before)

    def test_consumer_action_without_source_gets_consumer_repair(self):
        self.adopt()
        report = json.loads(self.run_command(
            [sys.executable, '-B', str(self.project / '.playbook/provision.pyz'), '--project',
             str(self.project), 'retain', '--skill', 'tdd'], code=2).stdout)
        self.assertIn('--source', report['repair'])
        self.assertNotIn('candidate', report['repair'])

    def python39(self):
        for candidate in ('python3.9', '/usr/bin/python3'):
            path = shutil.which(candidate)
            if path and subprocess.run([path, '-c', 'import sys; sys.exit(sys.version_info[:2] != (3, 9))'],
                                       capture_output=True).returncode == 0:
                return path
        return None

    def test_maintainer_cloud_setup_runs_on_python_3_9_like_conductor_cloud(self):
        python = self.python39()
        if python is None:
            self.skipTest('Python 3.9 unavailable; Conductor Cloud currently provides 3.9')
        shim = self.root / 'python39-bin'
        shim.mkdir()
        (shim / 'python3').symlink_to(python)
        env = {**self.env, 'CONDUCTOR_IS_LOCAL': '0', 'PATH': str(shim) + os.pathsep + self.env['PATH']}
        hook = ['sh', 'v0.5/scripts/conductor-setup.sh', '--candidate']
        report = json.loads(self.run_command(hook, cwd=self.source, env=env).stdout)
        self.assertTrue(report['complete'])
        self.assertEqual(report['source']['kind'], 'maintainer-candidate')
        self.assertTrue((self.source / '.claude/skills/tdd/tests.md').is_file())
        self.assertEqual(json.loads(self.run_command(hook, cwd=self.source, env=env).stdout)['changed'], [])

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_consumer_hook_restores_and_discovers_on_python_3_9_like_conductor_cloud(self):
        python = self.python39()
        if python is None:
            self.skipTest('Python 3.9 unavailable; Conductor Cloud currently provides 3.9')
        self.adopt('--conductor-setup')
        shim = self.root / 'python39-bin'
        shim.mkdir()
        (shim / 'python3').symlink_to(python)
        env = {**self.env, 'PATH': str(shim) + os.pathsep + self.env['PATH']}
        hook = ['sh', '.playbook/conductor-setup.sh']
        before, home = snapshot(self.project), snapshot(self.home)
        local = json.loads(self.run_command(hook, cwd=self.project, env={**env, 'CONDUCTOR_IS_LOCAL': '1'}).stdout)
        self.assertEqual(local['setup']['host'], 'local')
        self.assertEqual((snapshot(self.project), snapshot(self.home)), (before, home))
        cloud = json.loads(self.run_command(hook, cwd=self.project, env={**env, 'CONDUCTOR_IS_LOCAL': '0'}).stdout)
        self.assertTrue(cloud['complete'])
        self.assertTrue((self.project / '.claude/skills/grill-with-docs/agents/openai.yaml').is_file())

    @unittest.skipIf(sys.version_info < (3, 11), 'shared settings inspection requires Python 3.11+')
    def test_maintainer_cloud_setup_output_keeps_the_candidate_checkout_clean(self):
        import tomllib
        settings = tomllib.loads((ROOT / '.conductor/settings.toml').read_text())
        shutil.copy2(ROOT / '.gitignore', self.source / '.gitignore')
        for args in (('add', '.gitignore'), ('commit', '-qm', 'Root ignore rules')):
            self.run_command(['git', '-C', str(self.source), *args])
        cloud = {**self.env, 'CONDUCTOR_IS_LOCAL': '0'}
        for _ in range(2):
            run = self.run_command([shutil.which('sh'), '-c', settings['scripts']['setup']],
                                   cwd=self.source, env=cloud)
            self.assertFalse(json.loads(run.stdout)['source']['dirty'])
        self.assertTrue((self.source / '.claude/skills/tdd').is_symlink())
        status = self.run_command(['git', '-C', str(self.source), 'status', '--porcelain',
                                   '--untracked-files=all'])
        self.assertEqual(status.stdout, '')

    @unittest.skipIf(sys.version_info < (3, 11), 'setup configuration parsing requires Python 3.11+')
    def test_adopted_hook_local_refuses_missing_source_and_cloud_restores_exact_release(self):
        self.adopt('--conductor-setup')
        remote = self.root / 'offline source; literal'
        self.source.rename(remote)
        env = {**self.env, 'GIT_CONFIG_KEY_0': 'url.' + remote.as_uri() + '.insteadOf'}
        hook = self.project / '.playbook/conductor-setup.sh'
        before, home = snapshot(self.project), snapshot(self.home)
        local = self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                 env={**env, 'CONDUCTOR_IS_LOCAL': '1'}, code=2)
        self.assertIn('source is missing', local.stdout)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)
        cloud = self.run_command([shutil.which('sh'), str(hook)], cwd=self.project,
                                 env={**env, 'CONDUCTOR_IS_LOCAL': '0'})
        report = json.loads(cloud.stdout)
        self.assertTrue(report['complete'])
        self.assertEqual(report['source_resolution']['mode'], 'acquired')
        self.assertTrue((self.project / '.claude/skills/tdd/tests.md').is_file())
        import template_base
        state = (self.project / '.playbook-state.yml').read_text()
        original = template_base.read_provenance(before['.playbook-state.yml'][0].decode())
        refreshed = template_base.read_provenance(state)
        self.assertNotEqual(refreshed, original)
        # Relocation refreshes rendered skill bases, never adoption or user choices.
        self.assertEqual(template_base.upsert_provenance(state, original),
                         before['.playbook-state.yml'][0].decode())
        self.assertEqual({**refreshed, 'files': original['files']}, original)
        self.assertEqual(refreshed['files'].keys(), original['files'].keys())
        for path, entry in refreshed['files'].items():
            if entry == original['files'][path]:
                continue
            self.assertTrue(path.startswith('.agents/skills/'))
            self.assertEqual({**entry, 'base_sha256': original['files'][path]['base_sha256']},
                             original['files'][path])
            relocated = before[path][0].replace(str(self.source.resolve()).encode(),
                                                report['source_resolution']['path'].encode())
            self.assertEqual((self.project / path).read_bytes(), relocated)
            self.assertEqual((self.project / '.playbook-base' / path).read_bytes(), relocated)
            self.assertEqual(entry['base_sha256'], hashlib.sha256(relocated).hexdigest())

    def test_adopted_setup_composes_existing_work_and_dispatches_by_actual_host(self):
        self.adopt()
        state = self.project / '.playbook-state.yml'
        adopted = state.read_bytes()
        # A local source must survive the same setup command used by Cloud.
        local = self.home / '.agents/skills/tdd'
        bundle = self.source / 'v0.5/bundles/mattpocock-skills'
        shutil.copytree(bundle / 'tdd', local)
        shutil.copy2(bundle / 'LICENSE', local / 'LICENSE')
        before_home, before_project = snapshot(self.home), snapshot(self.project)
        previous_work = self.root / 'existing-setup.log'
        launcher = self.project / '.playbook/provision.pyz'
        command = [sys.executable, '-B', str(launcher), '--project', '.',
                   '--source', str(self.source), 'setup']
        # Keep the project's own setup in its original noninteractive shell.
        setup = ('printf "prior setup\\n" >> ' + shlex.quote(str(previous_work))
                 + ' && ' + shlex.join(command))
        shell = shutil.which('sh')
        if shell is None:
            self.skipTest('noninteractive POSIX shell unavailable')
        local_run = self.run_command([shell, '-c', setup], cwd=self.project,
                                     env={**self.env, 'CONDUCTOR_IS_LOCAL': '1'})
        local_report = json.loads(local_run.stdout)
        self.assertEqual(local_report['setup'], {'host': 'local', 'action': 'discover'})
        self.assertEqual(local_report['changed'], [])
        self.assertEqual(local_report['runtime_resolution'], 'unverified')
        tdd = next(s for s in local_report['local_sources'] if s['name'] == 'tdd')
        self.assertEqual(tdd['status'], 'exact')
        self.assertEqual(snapshot(self.project), before_project)
        self.assertEqual(snapshot(self.home), before_home)
        self.assertEqual(previous_work.read_text(), 'prior setup\n')

        cloud_run = self.run_command([shell, '-c', setup], cwd=self.project,
                                     env={**self.env, 'CONDUCTOR_IS_LOCAL': '0'})
        cloud_report = json.loads(cloud_run.stdout)
        self.assertEqual(cloud_report['setup'], {'host': 'cloud', 'action': 'install'})
        self.assertTrue(cloud_report['complete'])
        self.assertEqual(len(cloud_report['skills']), 20)
        for skill in cloud_report['skills']:
            canonical = self.project / '.agents/skills' / skill['name']
            alias = self.project / '.claude/skills' / skill['name']
            self.assertTrue(alias.is_symlink())
            self.assertEqual(alias.resolve(), canonical.resolve())
        self.assertEqual((self.project / '.claude/skills/pr/CREDITS.md').read_bytes(),
                         (bundle / 'pr/CREDITS.md').read_bytes())
        self.assertEqual(cloud_report['source']['kind'], 'verified-release')
        self.assertTrue(all(s['qualification'] == 'unverified' for s in cloud_report['skills']))
        self.assertTrue((self.project / '.agents/skills/tdd/tests.md').is_file())
        self.assertTrue((self.project / '.agents/skills/tdd/LICENSE').is_file())
        self.assertEqual(state.read_bytes(), adopted)
        self.assertEqual(snapshot(self.home), before_home)
        installed = snapshot(self.project)
        repeat = self.run_command([shell, '-c', setup], cwd=self.project,
                                  env={**self.env, 'CONDUCTOR_IS_LOCAL': '0'})
        self.assertEqual(json.loads(repeat.stdout)['changed'], [])
        self.assertEqual(snapshot(self.project), installed)
        self.assertEqual(previous_work.read_text(), 'prior setup\n' * 3)

    def check_shell(self, name):
        shell = shutil.which(name)
        if shell is None:
            self.skipTest(name + ' unavailable; portable dispatch is covered with sh')
        self.adopt()
        for host in ('1', '0'):
            run = self.run_command([shell, '-c', shlex.join(self.setup_command())],
                                   env={**self.env, 'CONDUCTOR_IS_LOCAL': host},
                                   cwd=self.project)
            self.assertEqual(json.loads(run.stdout)['setup']['host'],
                             'local' if host == '1' else 'cloud')

    def test_setup_in_available_noninteractive_bash(self):
        self.check_shell('bash')

    def test_setup_in_available_noninteractive_zsh(self):
        self.check_shell('zsh')

    def test_cloud_setup_links_whole_skill_directories_and_preserves_conflicting_aliases(self):
        self.adopt()
        installed = self.setup_report('0')
        alias = self.project / '.claude/skills/tdd'
        self.assertTrue(alias.is_symlink())
        self.assertEqual(os.readlink(alias), '../../.agents/skills/tdd')
        target = self.project / '.agents/skills/tdd'
        for name in ('SKILL.md', 'tests.md', 'mocking.md', 'LICENSE', 'agents/openai.yaml'):
            self.assertEqual((alias / name).read_bytes(), (target / name).read_bytes())
        self.assertEqual((self.project / '.claude/skills/grill-with-docs/../grilling/SKILL.md').read_bytes(),
                         (self.project / '.agents/skills/grilling/SKILL.md').read_bytes())
        self.assertTrue(any(a['runtime'] == 'codex' and a['status'] == 'canonical'
                            for a in installed['discovery_aliases']))
        before, home = snapshot(self.project), snapshot(self.home)
        self.assertEqual(self.setup_report('0')['changed'], [])
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)
        alias.unlink()
        alias.mkdir(); (alias / 'owned.txt').write_text('Keep unknown alias content\n')
        before = snapshot(self.project)
        refused = self.setup_report('0', code=2)
        self.assertTrue(refused['installation_complete'])
        self.assertFalse(refused['complete'])
        self.assertTrue(any(a['status'] == 'conflict' and a['path'] == '.claude/skills/tdd'
                            for a in refused['discovery_aliases']))
        self.assertEqual(snapshot(self.project), before)
        self.setup_report('1')
        self.assertEqual(snapshot(self.project), before)

    def test_explicit_maintainer_candidate_setup_never_creates_consumer_state(self):
        before_home = snapshot(self.home)
        before_source = snapshot(self.source)
        local = self.setup_report('1', project=self.source, candidate=True)
        self.assertEqual(local['source']['kind'], 'maintainer-candidate')
        self.assertEqual(local['changed'], [])
        self.assertEqual(snapshot(self.source), before_source)
        self.assertEqual(snapshot(self.home), before_home)

        # The flag must not turn a consumer into a candidate installation.
        self.adopt()
        before = snapshot(self.project)
        refused = self.setup_report('0', candidate=True, code=2)
        self.assertIn('maintainer', refused['repair'])
        self.assertEqual(snapshot(self.project), before)
        cloud = self.setup_report('0', project=self.source, candidate=True)
        self.assertTrue(cloud['complete'])
        self.assertEqual(cloud['source']['kind'], 'maintainer-candidate')
        self.assertIsNone(cloud['source']['release'])
        self.assertFalse((self.source / '.playbook-state.yml').exists())
        self.assertFalse((self.source / '.playbook/provision.pyz').exists())
        self.assertFalse((self.source / '.playbook-config.json').exists())
        self.assertTrue(all(s['qualification'] == 'unverified' for s in cloud['skills']))
        installed = snapshot(self.source)
        repeat = self.setup_report('0', project=self.source, candidate=True)
        self.assertEqual(repeat['changed'], [])
        self.assertEqual(snapshot(self.source), installed)
        self.assertEqual(snapshot(self.home), before_home)

    def test_setup_requires_the_adopted_inventory_and_exact_launcher_before_writes(self):
        self.adopt()
        state = self.project / '.playbook-state.yml'
        launcher = self.project / '.playbook/provision.pyz'
        original_state, original_launcher = state.read_text(), launcher.read_bytes()
        line = next(s for s in original_state.splitlines() if s.startswith('skill_provisioning:'))
        record = json.loads(line.split(': ', 1)[1])
        for case in ('absent', 'malformed', 'duplicate-record', 'duplicate-field',
                     'launcher-proof', 'bundle-proof', 'changed-launcher',
                     'changed-launcher-and-proof', 'linked-launcher'):
            with self.subTest(case=case):
                state.write_text(original_state)
                if launcher.is_symlink():
                    launcher.unlink()
                launcher.write_bytes(original_launcher)
                changed = dict(record)
                if case == 'absent':
                    state.write_text(original_state.replace(line + '\n', ''))
                elif case == 'malformed':
                    state.write_text(original_state.replace(line, 'skill_provisioning: []'))
                elif case == 'duplicate-record':
                    state.write_text(original_state + line + '\n')
                elif case == 'duplicate-field':
                    duplicate = line[:-1] + ', "local_policy": "discover"}'
                    state.write_text(original_state.replace(line, duplicate))
                elif case in ('launcher-proof', 'bundle-proof'):
                    changed['launcher_sha256' if case == 'launcher-proof' else 'bundle_sha256'] = '0' * 64
                    state.write_text(original_state.replace(line, 'skill_provisioning: ' + json.dumps(changed)))
                elif case in ('changed-launcher', 'changed-launcher-and-proof'):
                    launcher.write_bytes(original_launcher + b'\n# modified launcher\n')
                    if case == 'changed-launcher-and-proof':
                        changed['launcher_sha256'] = hashlib.sha256(launcher.read_bytes()).hexdigest()
                        state.write_text(original_state.replace(line, 'skill_provisioning: ' + json.dumps(changed)))
                else:
                    external = self.root / 'linked-launcher.pyz'
                    external.write_bytes(original_launcher)
                    launcher.unlink(); launcher.symlink_to(external)
                before, home = snapshot(self.project), snapshot(self.home)
                refused = self.setup_report('0', code=2)
                self.assertFalse(refused['complete'])
                self.assertEqual(refused['changed'], [])
                self.assertTrue(refused['repair'])
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)

    def test_setup_refuses_missing_host_and_local_acquisition_without_changes(self):
        self.adopt()
        before, home = snapshot(self.project), snapshot(self.home)
        for host in (None, '', 'true', 'local', '2', ' 0'):
            with self.subTest(host=host):
                refused = self.setup_report(host, code=2)
                self.assertIn('CONDUCTOR_IS_LOCAL', refused['repair'])
                self.assertEqual(refused['changed'], [])
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)
        cache = self.root / 'unused-cache'
        missing = self.root / 'absent-source'
        refused = self.setup_report('1', '--acquire', '--cache-dir', str(cache),
                                    '--repository', str(self.source), source=missing, code=2)
        self.assertIn('local discovery never acquires', refused['repair'])
        self.assertFalse(cache.exists())
        missing_source = self.setup_report('1', '--cache-dir', str(cache), source=missing, code=2)
        self.assertIn('source is missing', missing_source['repair'])
        self.assertFalse(cache.exists())
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(snapshot(self.home), home)

    def test_setup_cannot_be_combined_with_launcher_export_or_skill_selection(self):
        self.adopt()
        exported = self.root / 'must-not-exist.pyz'
        before, home = snapshot(self.project), snapshot(self.home)
        for host in ('1', '0'):
            for extra in (('--write-launcher', str(exported)), ('--skill', 'tdd')):
                with self.subTest(host=host, extra=extra):
                    refused = self.setup_report(host, *extra, code=2)
                    self.assertIn('setup', refused['repair'])
                    self.assertFalse(exported.exists())
                    self.assertEqual(snapshot(self.project), before)
                    self.assertEqual(snapshot(self.home), home)

    def test_cloud_setup_recovers_only_the_adopted_source_and_reuses_it_offline(self):
        self.adopt()
        state = self.project / '.playbook-state.yml'
        adopted = state.read_bytes()
        commit = self.run_command(['git', '-C', str(self.source), 'rev-parse', 'HEAD']).stdout.strip()
        # A later remote release is not an automatic setup upgrade.
        (self.source / 'future.txt').write_text('Later source, not adopted\n')
        for args in (('add', '.'), ('commit', '-qm', 'Later fixture source'),
                     ('tag', '-a', 'v0.5.1000', '-m', 'Later fixture release')):
            self.run_command(['git', '-C', str(self.source), *args])
        missing, cache = self.root / 'absent-source', self.root / 'exact-source-cache'
        home = snapshot(self.home)
        restored = self.setup_report('0', '--acquire', '--cache-dir', str(cache),
                                     '--repository', str(self.source), source=missing)
        self.assertTrue(restored['complete'])
        self.assertEqual(restored['source']['commit'], commit)
        self.assertEqual(restored['source_resolution']['mode'], 'acquired')
        self.assertFalse((Path(restored['source_resolution']['path']) / 'future.txt').exists())
        import template_base
        refreshed = template_base.read_provenance(state.read_text())
        original = template_base.read_provenance(adopted.decode())
        self.assertNotEqual(refreshed, original)
        self.assertEqual(template_base.upsert_provenance(state.read_text(), original), adopted.decode())
        project, cached = snapshot(self.project), snapshot(cache)
        offline = self.root / 'offline-repository'
        for host, acquire in (('0', ['--acquire']), ('1', [])):
            repeated = self.setup_report(host, *acquire, '--cache-dir', str(cache),
                                        '--repository', str(offline), source=missing)
            self.assertEqual(repeated['source_resolution']['mode'], 'reused')
            self.assertEqual(repeated['changed'], [])
            self.assertEqual(snapshot(self.project), project)
            self.assertEqual(snapshot(cache), cached)
            self.assertEqual(snapshot(self.home), home)

    def test_cloud_setup_source_failures_leave_adoption_and_customizations_repairable(self):
        self.adopt()
        (self.project / 'custom.md').write_text('Retain project ownership\n')
        state = self.project / '.playbook-state.yml'
        adopted = state.read_text()
        for case in ('missing-proof', 'wrong-commit', 'offline', 'moved-tag'):
            with self.subTest(case=case):
                state.write_text(adopted)
                if case == 'missing-proof':
                    state.write_text(re.sub(r'^playbook_release_commit:.*$',
                                           'playbook_release_commit: null', adopted, flags=re.M))
                elif case == 'wrong-commit':
                    state.write_text(re.sub(r'^playbook_release_commit:.*$',
                                           'playbook_release_commit: "' + '0' * 40 + '"', adopted, flags=re.M))
                elif case == 'moved-tag':
                    self.run_command(['git', '-C', str(self.source), 'tag', '-fa',
                                      'v0.5.999', '-m', 'Deliberately moved fixture tag'])
                before, home = snapshot(self.project), snapshot(self.home)
                cache = self.root / ('failed-cache-' + case)
                repository = self.root / 'offline' if case == 'offline' else self.source
                refused = self.setup_report('0', '--acquire', '--cache-dir', str(cache),
                                            '--repository', str(repository),
                                            source=self.root / 'absent-source', code=2)
                self.assertFalse(refused['complete'])
                self.assertEqual(refused['changed'], [])
                self.assertTrue(refused['repair'])
                self.assertFalse(refused['adoption_changed'])
                self.assertEqual(snapshot(self.project), before)
                self.assertEqual(snapshot(self.home), home)
                self.assertEqual(list(cache.iterdir()) if cache.exists() else [], [])

    def test_setup_preserves_retained_content_and_reports_conflicts_without_disabling_other_skills(self):
        self.adopt()
        self.setup_report('0')
        for args in (('init', '-q'), ('config', 'user.name', 'Fixture'),
                     ('config', 'user.email', 'fixture@users.noreply.github.com')):
            self.run_command(['git', '-C', str(self.project), *args])
        custom = self.project / '.agents/skills/tdd/tests.md'
        custom.write_bytes(custom.read_bytes() + b'\nRetained project guidance\n')
        for args in (('add', '.agents/skills'), ('commit', '-qm', 'Retain fixture customization')):
            self.run_command(['git', '-C', str(self.project), *args])
        retain = self.setup_command('--skill', 'tdd')[:-1] + ['retain']
        self.run_command(retain)
        before = custom.read_bytes()
        repeated = self.setup_report('0')
        row = next(s for s in repeated['skills'] if s['name'] == 'tdd')
        self.assertEqual(row['installation'], 'customized')
        self.assertEqual(row['qualification'], 'unverified')
        self.assertEqual(custom.read_bytes(), before)
        custom.write_bytes(before + b'\nLater unretained edit\n')
        project, home = snapshot(self.project), snapshot(self.home)
        refused = self.setup_report('0', code=2)
        self.assertFalse(refused['complete'])
        self.assertIn('retain', refused['repair'])
        self.assertEqual(next(s for s in refused['skills'] if s['name'] == 'tdd')['installation'], 'conflict')
        unaffected = next(s for s in refused['skills'] if s['name'] == 'code-review')
        self.assertEqual(unaffected['installation'], 'installed')
        self.assertFalse(unaffected['embedded_compatible'])
        self.assertTrue(unaffected['fallback'])
        after = snapshot(self.project)
        # Only the honest partial-installation record and its parent's mtime change.
        records = {'.agents/.skill-provisioning', '.agents/.skill-provisioning/state.json'}
        self.assertEqual({p: v for p, v in after.items() if p not in records},
                         {p: v for p, v in project.items() if p not in records})
        project = after
        self.assertEqual(self.setup_report('0', code=2)['changed'], [])
        self.assertEqual(snapshot(self.project), project)
        self.assertEqual(snapshot(self.home), home)
        local = self.setup_report('1')
        self.assertTrue(all(not r['launched'] for r in local['job_routes'].values()))
        self.assertEqual(snapshot(self.project), project)
        self.assertEqual(snapshot(self.home), home)



if __name__ == '__main__':
    unittest.main()
