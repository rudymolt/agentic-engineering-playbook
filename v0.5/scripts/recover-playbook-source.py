#!/usr/bin/env python3
"""Reach the public provisioner through the consumer's exact adopted release."""
from __future__ import annotations

import argparse
import io
import os
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import zipfile

import release_provenance as provenance
import skill_adoption as adoption
import conductor_setup
from playbook_state import parse_scalar, top_level_scalar_value
import upstream_bundle as bundle


class SourceError(ValueError):
    """An exact adopted source needs explicit recovery, never an upgrade."""


def adopted_proof(project):
    state = project / '.playbook-state.yml'
    if not state.is_file():
        raise SourceError('adopted proof must be a regular file; preserve the nonregular or missing .playbook-state.yml endpoint and restore a readable regular adoption record')
    text = state.read_text()
    keys = ('playbook_release', 'playbook_release_tag_object', 'playbook_release_commit')
    values = []
    for key in keys:
        if len(re.findall(r'^' + key + r':', text, re.M)) != 1:
            raise SourceError('missing or ambiguous adopted release proof; restore the recorded release, annotated tag object and commit')
        values.append(parse_scalar(top_level_scalar_value(text, key) or 'null'))
    release, tag, commit = values
    if (not isinstance(release, str) or not provenance.RELEASE_TAG.fullmatch(release)
            or any(not isinstance(v, str) or not re.fullmatch('[0-9a-f]{40}', v) for v in (tag, commit))):
        raise SourceError('missing or invalid adopted release proof; restore the recorded release, annotated tag object and commit')
    return release, tag, commit


def validate_source(source, proof):
    if not provenance.local_checkout_matches_release(source, *proof):
        raise SourceError(f'source {source} does not match the clean adopted release, annotated tag object and commit; restore it or explicitly recover to a separate location')
    if not (source / 'v0.5' / bundle.BUNDLE / 'integrity.json').is_file():
        raise SourceError('adopted release lacks the skill bundle; explicitly upgrade through the existing migration gate')
    bundle.load(source / 'v0.5')
    cli = source / 'v0.5/scripts/provision-skills.py'
    if cli.is_symlink() or not cli.is_file():
        raise SourceError('adopted release lacks its regular public provisioner; explicitly upgrade or restore that release')
    return cli


def launcher_bytes():
    """Package the same provenance/reader code, not another release resolver."""
    scripts = Path(__file__).resolve().parent
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        entries = {'__main__.py': b'from source_recovery import main\nraise SystemExit(main())\n',
                   'source_recovery.py': Path(__file__).read_bytes(),
                   'LICENSE': (scripts.parents[1] / 'LICENSE').read_bytes(),
                   'conductor-setup.sh': (scripts / 'conductor-setup.sh').read_bytes()}
        for name in ('release_provenance.py', 'playbook_state.py', 'upstream_bundle.py',
                     'upstream_registry.py', 'skill_adoption.py', 'playbook_config.py', 'conductor_setup.py'):
            entries[name] = (scripts / name).read_bytes()
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name)
            info.external_attr = 0o644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    return output.getvalue()


def write_launcher(destination):
    data = launcher_bytes()
    if destination.is_symlink():
        raise SourceError('launcher destination is linked; preserve and reconcile it explicitly')
    if destination.exists():
        if not destination.is_file():
            raise SourceError('launcher destination must be a regular file; preserve the nonregular endpoint and choose another output')
        if destination.read_bytes() != data:
            raise SourceError('launcher destination differs; preserve customizations and choose another output')
        return False
    with destination.open('xb') as stream:
        stream.write(data)
    return True


def acquisition_git(directory, *args):
    try:
        run = subprocess.run(['git', '-c', 'core.hooksPath=' + os.devnull,
                              '-c', 'core.fsmonitor=false', '-C', str(directory), *args],
                             capture_output=True, timeout=30,
                             env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'})
    except (OSError, subprocess.TimeoutExpired):
        raise SourceError('exact release acquisition unavailable or timed out; restore repository access and retry explicitly') from None
    if run.returncode:
        raise SourceError('exact release acquisition unavailable; check repository access and the adopted tag, then retry explicitly')


def missing_source(args, project, reason='is missing'):
    cache = shlex.quote(str(args.cache_dir) if args.cache_dir is not None else '<separate cache>')
    recover = (f'python3 .playbook/provision.pyz --project {shlex.quote(str(project))} --source '
               f'{shlex.quote(str(args.source))} --acquire --cache-dir {cache} preview')
    return SourceError(f'configured source {reason}: {args.source}; restore that exact checkout, or recover '
                       f'it explicitly with: {recover}. Local discovery never downloads; setup then '
                       'reuses the verified cache')


def resolve_source(args, project, proof):
    source = args.source.resolve()
    reason = 'is missing'
    if source.exists() or args.source.is_symlink():
        try:
            validate_source(source, proof)
            return source, 'reused'
        except SourceError:
            if args.cache_dir is None:
                raise
        # The configured checkout stays untouched; only the separate exact cache may serve.
        reason = 'differs from the adopted release'
    if args.cache_dir is None:
        raise missing_source(args, project)
    try:
        return cached_source(args, project, proof, reason)
    except SourceError as error:
        if reason == 'is missing':
            raise
        raise SourceError(f'configured source {reason} and is preserved: {args.source}; {error}; '
                          'restore that exact checkout or retry the explicit recovery') from None


def cached_source(args, project, proof, reason):
    cache = args.cache_dir.resolve()
    if cache.is_relative_to(project) or args.cache_dir.is_symlink():
        raise SourceError('exact source cache must be an unlinked directory outside the consumer project and its customizations')
    release, tag, commit = proof
    target = cache / (release + '-' + tag + '-' + commit)
    if target.is_symlink():
        raise SourceError('cached source is linked; preserve it and explicitly choose a separate cache')
    if target.exists():
        validate_source(target, proof)
        return target, 'reused'
    if not args.acquire:
        raise missing_source(args, project, reason)
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.recover-', dir=cache) as temporary:
        checkout = Path(temporary) / 'checkout'
        checkout.mkdir()
        acquisition_git(checkout, 'init', '--quiet', '--template=')
        acquisition_git(checkout, 'fetch', '--no-tags', '--depth=1', '--', args.repository,
                        'refs/tags/' + release + ':refs/tags/' + release)
        if (provenance.git_output(checkout, 'cat-file', '-t', 'refs/tags/' + release) != 'tag'
                or provenance.git_output(checkout, 'rev-parse', 'refs/tags/' + release) != tag
                or provenance.git_output(checkout, 'rev-parse', 'refs/tags/' + release + '^{}') != commit):
            raise SourceError('fetched tag object or commit differs from adopted proof; preserve adoption and reconcile the moved tag or wrong source')
        acquisition_git(checkout, 'checkout', '--quiet', '--detach', commit)
        validate_source(checkout, proof)
        checkout.rename(target)
    return target, 'acquired'


def join_repair(first, second):
    first = (first or '').strip()
    return (first if first.endswith(('.', ';')) else first + '.') + ' ' + second if first else second


def invoke(command):
    run = subprocess.run(command, capture_output=True, text=True)
    try:
        result = json.loads(run.stdout)
        if not isinstance(result, dict):
            raise ValueError('object required')
    except ValueError:
        raise SourceError('verified release provisioner failed without a JSON report; inspect that release and restore its supported interface') from None
    return result, run.returncode


def setup_cache():
    cache = Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache')
    if not cache.is_absolute():
        raise SourceError('Cloud setup requires absolute HOME/XDG_CACHE_HOME')
    return cache / 'agentic-engineering-playbook'


def setup_runtime_store(args):
    store = args.runtime_store or setup_cache() / 'runtimes'
    if not store.is_absolute():
        raise SourceError('gstack setup requires an absolute --runtime-store')
    return store


def setup_gstack(args, setup, command):
    if setup['host'] == 'local':
        return {'status': 'local-discovery-only', 'complete': False,
                'discovery': 'unverified', 'qualification': 'unverified', 'changed': []}
    store = setup_runtime_store(args)
    runtime_command = [*command, '--runtime-store', str(store)]
    if setup['action'] == 'check':
        checked, code = invoke([*runtime_command, '--offline', 'check-gstack'])
        if code:
            checked['complete'] = False
        return checked
    prepared, code = invoke([*runtime_command, *(['--offline'] if args.offline else []), 'prepare-runtime'])
    if code or not prepared.get('runtime', {}).get('complete'):
        return prepared
    activated, _ = invoke([*runtime_command, 'install-gstack'])
    activated['runtime_preparation'] = prepared
    return activated


def verify_receipt(project, command, proof):
    """Compare a managed wrapper's whole-command receipt with the current checkout."""
    from datetime import datetime, timezone
    import hashlib
    import socket
    import time
    import uuid
    from playbook_config import strict_json

    base = Path(os.environ.get('CONDUCTOR_BASE_DIR') or project / '.context')
    receipt = base / 'cloud-setup-receipt.json'
    script = project / command
    if (not base.is_absolute() or base.is_symlink() or receipt.is_symlink() or not receipt.is_file()
            or not script.is_file() or script.is_symlink() or not script.resolve().is_relative_to(project)):
        raise SourceError('Missing Cloud setup receipt or wrapper. Wait for setup to finish, then retry. '
                          'If still missing, check the managed command and setup log.')
    try:
        data = strict_json(receipt.read_text())
        workspace = uuid.UUID(os.environ.get('CONDUCTOR_WORKSPACE_ID', '').strip())
        head = provenance.git_output(project, 'rev-parse', 'HEAD')
        start, end = (datetime.fromisoformat(data[key].replace('Z', '+00:00'))
                      for key in ('start_utc', 'end_utc'))
        first, last = data['start_monotonic_ns'], data['end_monotonic_ns']
        valid = (type(data['schema_version']) is int and data['schema_version'] == 1
                 and data['route'] == 'managed' and uuid.UUID(data['invocation_id']).int
                 and workspace.int and uuid.UUID(data['workspace_id']) == workspace
                 and data['hostname'] == socket.gethostname()
                 and head and head == data['consumer_head']
                 and data['adopted_release_tag_object'] == proof[1]
                 and data['adopted_release_commit'] == proof[2]
                 and data['command_sha256'] == hashlib.sha256(script.read_bytes()).hexdigest()
                 and type(first) is int and type(last) is int and 0 <= first <= last <= time.monotonic_ns()
                 and start <= end <= datetime.now(timezone.utc)
                 and type(data['exit_code']) is int and data['exit_code'] == 0)
    except (OSError, ValueError, KeyError, AttributeError, TypeError, OverflowError):
        valid = False
    if not valid:
        raise SourceError('Cloud setup receipt failed or does not match. Check the original workspace ID, '
                          'revision, release, wrapper and setup log. Never backfill a missing ID.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-launcher', type=Path, help='explicit portable zipapp output; preserves existing differing files')
    parser.add_argument('--acquire', action='store_true', help='explicit exact recovery; forbidden with local discovery')
    parser.add_argument('--candidate', action='store_true',
                        help='explicit setup of the maintainer checkout, never a consumer adoption')
    parser.add_argument('--receipt-command', type=Path, help='require a matching managed Cloud setup receipt for this wrapper script')
    parser.add_argument('--project', type=Path)
    parser.add_argument('--source', type=Path, help='configured checkout; never rewritten')
    parser.add_argument('--cache-dir', type=Path, help='separate exact-release storage')
    parser.add_argument('--runtime-store', type=Path, help='separate gstack runtime storage for adopted Cloud setup')
    parser.add_argument('--offline', action='store_true', help='setup may reuse exact source/runtime caches but never acquire or build')
    parser.add_argument('--repository', default=provenance.PUBLIC_REPOSITORY, help='acquisition transport, never release authority')
    parser.add_argument('action', nargs='?', default='discover', choices=('discover', 'preview', 'install', 'check', 'recover', 'retain', 'fallback', 'setup', 'check-setup', 'protect-setup'))
    parser.add_argument('--skill')
    parser.add_argument('--custom-bindings-dir', type=Path)
    args = parser.parse_args(argv)
    result = {'complete': False, 'changed': []}
    try:
        setup = None
        record = None
        protecting = args.action == 'protect-setup'
        checking = protecting or args.action == 'check-setup'
        if args.receipt_command and not checking:
            raise SourceError('--receipt-command requires check-setup or protect-setup')
        if checking:
            result['startup'] = 'unverified'
            if (os.environ.get('CONDUCTOR_IS_LOCAL') != '0' or args.candidate or args.acquire
                    or args.write_launcher or args.custom_bindings_dir or args.skill):
                raise SourceError('check-setup requires an adopted Cloud project and offline inventory only')
            if args.cache_dir is None:
                args.cache_dir = setup_cache() / 'sources'
        if not checking and (args.runtime_store is not None or args.offline) and args.action != 'setup':
            raise SourceError('--runtime-store and --offline require setup')
        if args.offline:
            args.acquire = False
        if checking or args.action == 'setup':
            if args.write_launcher is not None or args.skill is not None:
                raise SourceError('setup only replays inventory or discovers sources; run launcher export, '
                                  'retention or fallback as separate explicit commands')
            host = os.environ.get('CONDUCTOR_IS_LOCAL')
            if host not in ('0', '1'):
                raise SourceError('Conductor setup requires CONDUCTOR_IS_LOCAL=1 (local) or 0 (Cloud); '
                                  'restore the host-provided environment and retry setup')
            args.action = 'check' if checking else ('discover' if host == '1' else 'install')
            setup = {'host': 'local' if host == '1' else 'cloud', 'action': args.action}
        if args.write_launcher is not None:
            changed = write_launcher(args.write_launcher)
            print(json.dumps({'launcher': str(args.write_launcher), 'changed': changed}))
            return 0
        if args.project is None:
            raise SourceError('provide --project and the configured --source, or explicitly --write-launcher')
        if args.source is None and setup is not None and not args.candidate:
            state_file = args.project / '.playbook-state.yml'
            text = state_file.read_text() if state_file.is_file() else ''
            # Same rendered state-header location used by upgrade's recorded_playbook_root.
            matches = re.findall(r'^# Updated by stage files \(see (/.+?)/v0\.[345]/10-process/\*\)', text, re.M)
            if len(matches) != 1:
                raise SourceError('setup requires the recorded Playbook location in the state header; restore the rendered header or pass explicit --source')
            args.source = Path(matches[0])
        if args.source is None:
            raise SourceError('provide --project and the configured --source' + (
                '; candidate setup requires its explicit checkout' if args.candidate else ''))
        if args.acquire and args.action == 'discover':
            raise SourceError('local discovery never acquires source; select explicit --acquire with preview/install/check or recovery')
        project = args.project.resolve()
        if args.candidate:
            source = args.source.resolve()
            state = project / '.playbook-state.yml'
            if setup is None or project != source or state.exists() or state.is_symlink():
                raise SourceError('--candidate is only for explicit maintainer setup in its own checkout '
                                  'without consumer state; preserve consumer adoption and use its recorded release')
            if args.acquire or args.cache_dir is not None:
                raise SourceError('maintainer candidate setup never acquires a release; restore the candidate checkout')
            cli = source / 'v0.5/scripts/provision-skills.py'
            if cli.is_symlink() or not cli.is_file():
                raise SourceError('maintainer candidate lacks its regular provisioner; restore the candidate checkout')
            identity_args = ['--candidate']
            resolution = {'mode': 'maintainer-candidate', 'adoption_changed': False}
        else:
            proof = adopted_proof(project)
            if args.receipt_command:
                verify_receipt(project, args.receipt_command, proof)
            record = adoption.setup_record(project) if setup is not None else None
            source, mode = resolve_source(args, project, proof)
            cli = validate_source(source, proof)
            if record is not None:
                adoption.validate_setup_inventory(project, source, proof, record)
            release, tag, commit = proof
            identity_args = ['--release', release, '--tag-object', tag, '--commit', commit]
            resolution = {'mode': mode, 'path': str(source), 'release': release,
                          'tag_object': tag, 'commit': commit, 'adoption_changed': False}
        base_command = [sys.executable, '-B', str(cli), '--project', str(project), '--source', str(source),
                        *identity_args]
        command = [*base_command, args.action]
        if args.skill is not None:
            command += ['--skill', args.skill]
        if args.custom_bindings_dir is not None:
            command += ['--custom-bindings-dir', str(args.custom_bindings_dir)]
        if setup is not None and setup['host'] == 'cloud' and record is not None and 'gstack_sha256' in record:
            setup_runtime_store(args)  # Reject invalid configuration before installation.
        result, exit_code = invoke(command)
        # A partial install still exits 2; prune whenever installation itself settled.
        if (args.action in ('install', 'recover') and 'error' not in result
                and not result.get('transaction_pending', True)):
            result['changed'] = [*result.get('changed', []), *conductor_setup.prune_aliases(project)]
        if setup is not None and record is not None and setup['host'] == 'cloud':
            local, local_code = invoke([*base_command, 'check-local' if checking else 'install-local'])
            result['local_skills'] = local
            result['changed'] = [*result.get('changed', []), *local.get('changed', [])]
            if local_code or not local.get('complete'):
                result['complete'] = False
                result['repair'] = join_repair(result.get('repair'), local.get('repair') or 'Restore the adopted local skill inventory.')
                exit_code = 2
        result['source_resolution'] = resolution
        if setup is not None:
            result['setup'] = setup
            if record is not None and 'gstack_sha256' in record:
                gstack = setup_gstack(args, setup, base_command)
                result['gstack'] = gstack
                result['changed'] = [*result.get('changed', []), *gstack.get('changed', [])]
                if setup['host'] == 'cloud' and not gstack.get('complete', False):
                    result['complete'] = False
                    result['repair'] = join_repair(result.get('repair'), gstack.get('repair') or 'Restore the adopted gstack runtime and host inventory, then retry setup.')
                    exit_code = 2
            _, packages, registry = bundle.load(source / 'v0.5')
            names = set(packages) | {name for name, skill in registry.skills.items()
                                     if skill.status == 'current' and registry.packages[skill.package].kind == 'local'}
            names.add('ai-playbook-deliver')  # Manifest-owned delivery skill, when bootstrap installed it.
            if result.get('local_skills', {}).get('complete') is False:
                names -= {row['name'] for row in result['local_skills'].get('skills', []) if row.get('conflicts')}
            withheld = []
            settled = ('error' not in result and not result.get('transaction_pending', True)
                       and result.get('local_skills', {}).get('complete') is not False)
            if setup['host'] == 'cloud':
                installed = {s['name'] for s in result.get('skills', [])
                             if s['installation'] in ('installed', 'customized')}
                # Pending or refused installs keep their own repair; only content conflicts are withheld then.
                withheld = [s for s in result.get('skills', []) if s['name'] not in installed
                            and (settled or s['installation'] == 'conflict')]
                names -= {s['name'] for s in withheld}
                if settled:
                    names -= set(packages) - installed
            rows, changed, conflicts = conductor_setup.discovery_aliases(
                project, names, apply=not checking and setup['host'] == 'cloud' and settled)
            if checking:
                result['startup'] = 'receipt-matched' if args.receipt_command else 'unverified'
                missing = [r['path'] for r in rows if r['status'] == 'missing']
                if missing or exit_code or not result.get('complete') or not settled:
                    result['complete'] = False
                    exit_code = 2
                    detail = 'Missing aliases: ' + ', '.join(missing) + '. ' if missing else ''
                    result['repair'] = join_repair(result.get('repair'), detail +
                        'Wait for Cloud setup to finish and check again. If still incomplete, preserve edits, '
                        'inspect setup logs and rerun the approved setup. Start a fresh session after late setup.')
            for skill in withheld:
                alias = project / '.claude/skills' / skill['name']
                endpoint = ('linked' if alias.is_symlink() and os.readlink(alias) == '../../.agents/skills/' + skill['name']
                            else 'other' if alias.exists() or alias.is_symlink() else 'absent')
                rows.append({'runtime': 'codex', 'path': '.agents/skills/' + skill['name'],
                             'status': 'withheld', 'installation': skill['installation'],
                             'qualification': 'unverified'})
                # An existing endpoint is preserved; it resolves to unqualified project content.
                rows.append({'runtime': 'claude', 'path': '.claude/skills/' + skill['name'],
                             'status': 'withheld', 'endpoint': endpoint, 'qualification': 'unverified',
                             'repair_choices': skill['repair_choices']})
            result['discovery_aliases'] = rows
            result['changed'] = [*result.get('changed', []), *changed]
            if setup['host'] == 'cloud':
                result['installation_complete'] = result.get('complete', False)
                if withheld:
                    repairs = ['.claude/skills/' + s['name'] + ': ' +
                               ' '.join(s['repair_choices'] or ['Restore this skill through install.'])
                               for s in withheld]
                    result['repair'] = join_repair(result.get('repair'), 'Withheld aliases: ' + ' '.join(repairs))
                if conflicts:
                    endpoints = ', '.join(r['path'] for r in rows if r['status'] == 'conflict')
                    result['complete'] = False
                    result['repair'] = join_repair(result.get('repair'),
                                                   'Preserve conflicting Claude skill/command endpoints or linked discovery parents; explicitly reconcile '
                                                   + endpoints + ' before retrying. Other aliases and canonical Codex files remain available; '
                                                   'actual invocation is unverified.')
                    print(json.dumps(result, indent=2, sort_keys=True))
                    return 2
        if checking and not exit_code and result.get('complete'):
            paths = conductor_setup.cleanup_paths(result)
            result['cleanup_paths'] = paths
            if protecting:
                result['changed'] = conductor_setup.protect_cleanup(project, paths)
        print(json.dumps(result, indent=2, sort_keys=True))
        return exit_code
    except (SourceError, OSError, ValueError, RuntimeError) as error:
        message = str(error) if isinstance(error, ValueError) else 'cannot access the adopted source or release proof; restore readable inputs and retry'
        print(json.dumps({**result, 'complete': False, 'error': message,
                          'repair': message, 'adoption_changed': False}, indent=2))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
