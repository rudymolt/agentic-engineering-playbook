# Conductor setup metadata and receipt qualification

Use the existing [setup interface](skill-provisioning.md#optional-conductor-setup-adoption).
Installation, setup receipt completeness and automatic-startup qualification are
separate results. A consumer receipt wrapper must not impose optional display
metadata requirements on the installer.

## Required inputs by route

| Route | Required inputs | Optional identity metadata |
| --- | --- | --- |
| Public launcher `setup` | Explicit `CONDUCTOR_IS_LOCAL=0` or `1`, valid source/adoption proof and the existing toolchain | Workspace name and ID |
| Adopted shell hook | Those inputs, regular launcher, Python 3.9+ and POSIX shell; Cloud also needs absolute HOME/XDG cache location | Workspace name and ID |
| Composed setup command | Hook inputs and `CONDUCTOR_WORKSPACE_PATH` to enter the workspace | Workspace name and ID |
| Strict consumer wrapper | Setup prerequisites and a valid workspace UUID captured during setup | Display name |
| Consumer wrapper with deferred identity | Setup prerequisites and an explicit record of unavailable identity | Display name and setup ID |
| Read-only agent check for an unbound receipt | Agent UUID and an independent UUID from the intended workspace record | Display name |

Keep existing source, inventory and dependency checks. Do not infer local/cloud
dispatch from paths or installed home skills. The installer does not validate
workspace IDs. The project supplies the receipt writer. The [Cloud inventory check](skill-provisioning.md#before-work-in-cloud)
checks the original evidence without modifying it.

Use `cloud-setup-receipt.json` in the absolute `CONDUCTOR_BASE_DIR` or, when
unset, the project's `.context`. Invalidate any prior receipt before running,
then atomically publish the result. For a bound receipt supply integer
`schema_version` 1, `route`
set to `managed`, UUID strings `invocation_id` and `workspace_id`,
`workspace_name` (empty string when unavailable), `hostname`,
`consumer_head`, `adopted_release_tag_object`, `adopted_release_commit`,
`command_sha256` of the wrapper bytes, timezone-aware ISO `start_utc` and
`end_utc`, integer `start_monotonic_ns` and `end_monotonic_ns`, and integer
`exit_code` for the entire command. Capture the workspace ID whenever
available, even when a display name is present. A legacy name-only receipt needs a writer
upgrade and a new workspace. A match means consistent local evidence.
Confirm the invocation and timing from host records separately. A stale
success from another run at the same revision can otherwise look current.

## When the host supplies identity only to the agent

The [Cloud environment reference](https://www.conductor.build/docs/cloud/environment-variables)
does not guarantee `CONDUCTOR_WORKSPACE_ID` during repository setup. Projects
can opt into the following contract for ordinary development. Adopt the writer,
portable checker and project instructions together. Leave the saved command,
release pin and custom installation steps intact during rehearsal.

1. In the wrapper, read and trim the setup ID. Keep schema 1 for a valid,
   nonzero UUID. Reject a malformed nonempty value. For an absent or blank ID
   use integer schema 2 and JSON `null` for `workspace_id`. All other fields,
   stale receipt invalidation, atomic publication and failure rules stay the same.
   Run the whole command and record its actual result even when identity is absent.
2. At first agent startup wait for the host's successful setup result for the
   current invocation. Obtain the intended UUID independently from the Conductor
   workspace link or host record. Never copy the agent variable into the expected
   value or use a name, hostname or session ID as a substitute. Stop if either
   identity or the host result is unavailable.
3. For ordinary work only, run the following from the project root. Replace the
   wrapper path and supply the independent UUID as `EXPECTED_WORKSPACE_ID`.

```sh
python3 -B .playbook/provision.pyz --project . \
  --receipt-command scripts/cloud-setup.sh \
  --allow-unbound-for-workspace "${EXPECTED_WORKSPACE_ID:?Use the host workspace record}" check-setup
```

Require exit 0, `complete: true`, `agent_workspace: matched` and no pending
transactions. Check the invocation and current host setup result separately.
The comparison checks the live agent's `CONDUCTOR_WORKSPACE_ID` against the
supplied UUID. Both IDs must use the standard hyphenated UUID form. Letter case
and surrounding whitespace are ignored. The checker cannot establish the provenance of a caller-supplied
value. A failed comparison, missing receipt, wrong revision, failed child,
wrong hash or incomplete inventory still blocks work.

| Original evidence | Setup workspace | Startup | Permitted use after the checks above |
| --- | --- | --- | --- |
| Schema 1, matching ID | `matched` | `receipt-matched` | Continue to the qualification checklist |
| Schema 2, explicit null ID | `unbound` | `unverified` | Ordinary development only |

A matching agent ID cannot bind an earlier installation to this workspace.
An unbound receipt cannot qualify automatic startup, admit a merge trial or
authorize releases or merges. Keep the original record unchanged. Never retry a
failed strict check with weaker requirements. The option is read-only and
requires `--receipt-command`. The strict route rejects all schema-2 receipts.

## Environment variation

Treat absent, empty and whitespace-only `CONDUCTOR_WORKSPACE_NAME` as unavailable.
Represent this absence explicitly in the consumer receipt format. Never invent
a name or store an ID in a field claiming to be a verified display name.

| Setup-process metadata | Installer with other prerequisites met | Strict consumer wrapper |
| --- | --- | --- |
| Name and valid ID | Proceed | Prepare receipt |
| Valid ID, name absent/empty/whitespace | Proceed | Prepare receipt with unavailable name |
| Invalid ID, with or without name | Proceed | Refuse preparation before child commands |
| ID absent/empty/whitespace, including name only | Proceed | Refuse preparation before child commands |

Preparation validates UUID syntax without contacting the host or adding API
credentials/network requirements. Syntax alone does not prove workspace binding.
A strict writer refuses an unavailable or invalid ID before child commands.

```text
Setup receipt needs a valid CONDUCTOR_WORKSPACE_ID from the setup process;
setup was not run. Restore the host-provided setup environment and retry.
```

Never print metadata values, credentials or an environment dump. Preparation
failure means child setup was not run, not that the installer failed. A separate
manual installation may succeed without a receipt but cannot prove automatic
startup. Missing optional names never trigger this preparation failure.

Preserve composed commands, exports, order and child failure status. Receipts
cover the complete configured command, including package installs/generation,
not just the skill installer. If finalization fails after child execution,
retain the child outcome and report the evidence failure separately; never turn
a failed child into success.

## Qualification checklist

1. Read the effective saved Cloud Setup field from the intended host. Tracked
   local TOML alone does not establish Cloud activation. Record the exact command,
   revision, adopted release/tag proof and host/tool versions privately.
2. Use a fresh workspace; retain automatic setup evidence before the first agent
   session or any manual installation/repair. Agent-process metadata does not
   establish what the setup process received.
3. Check the whole-command receipt, child statuses and unavailable-name encoding
   against the consumer writer/checker contract. Deliberately update both writer
   and checker for ID-based acceptance; do not silently relax a name-based check.
4. Require the strict check without an unbound allowance. Require exit 0,
   complete inventory and `startup: receipt-matched`. Compare the original captured
   ID with the authoritative host record for the actual workspace. A UUID-shaped value or name alone is insufficient. Mismatch
   or unavailable comparison evidence withholds binding and qualification. Never
   backfill an original missing ID from a later agent process.
5. Report installation, receipt completeness, workspace binding and automatic
   startup separately. Record host, release, runtime and restart limits. Existing
   discovery/invocation qualification gates still apply.

Fixture tests prove only the routes exercised. The installer matrix covers
identity independence, local/cloud dispatch, sh/bash composition, child failure
and unchanged adopted state/customizations. The checker tests cover both receipt schemas, agent mismatch,
strict refusal and unchanged evidence. Historical qualification keeps its original scope.

## Adoption and maintenance

Existing consumer wrappers need deliberate local repair or reviewed adoption.
Preserve custom scripts, composed commands and the complete provenance unit;
never overwrite customizations or automatically advance pins. Review writer and
checker together, including blank names, invalid/missing IDs, host mismatch and
child failures. Verify a published consumer fix before linking it; private
project records stay outside public documentation.

The motivating consumer repair is not verified as published here. No public
repair link or fresh automatic-startup support claim is supplied. Publication
and affected real-route qualification remain separate follow-ups; reviewed
guidance and installer tests may ship with this explicit limitation.

At monthly maintenance and explicit host, skill, model or settings upgrades,
compare upstream contracts, verify
compatibility and use reviewed adoption with customization/recovery preserved.
No per-turn update check or automatic pin change is added.
