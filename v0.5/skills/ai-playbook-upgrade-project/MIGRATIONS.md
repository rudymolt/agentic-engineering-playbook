# Matt v1.3.1 domain glossary migration

For Conductor receipt-wrapper repairs, follow the
[workspace metadata adoption contract](../../scripts/conductor-workspace-metadata.md#adoption-and-maintenance).
Review writer/checker changes together, preserve customizations and the complete
provenance unit, and retain existing pins until deliberate adoption. Guidance
updates do not repair a consumer wrapper or establish automatic startup.

This same-edition migration is detected from filenames and provenance even when
`playbook_version` already says V0.5.0. Complete it before switching Matt's skills.
`DESIGN-GLOSSARY.md` and `design-glossary/` remain the separate UI vocabulary.

## Preview and managed root glossary

Run the read-only preview from the destination pinned release checkout:

```bash
python3 PUBLIC_STABLE_CHECKOUT/v0.5/scripts/upgrade-project.py PROJECT --plan-glossary
```

Inspect the project's definitions, active domain links, tracker configuration,
and any broader custom material in CONTEXT.md. Preserve vocabulary verbatim;
split broader material only through a reviewed project edit. Show the rename and
any manual items in the upgrade skill's existing approval step.

For a managed root glossary with a verified pristine base, `--apply-safe` moves
CONTEXT.md and its `.playbook-base/` snapshot to GLOSSARY.md and transfers the
provenance entry. The normal three-way merge then updates template wording and
managed entry-file references. Unrelated state and user definitions are retained.
Missing/edited bases, both-name collisions, symlinks or unknown provenance stop
before ordinary upgrade work. Restore the recorded base from version control;
never replace a missing base with guessed content.

A temporary `.playbook-base/.glossary-migration.json` records the original bytes
while the rename is in progress. Keep it local while interrupted; rerun the same
command to finish. Recovery accepts only the recorded before/after bytes. If a
file changed in the meantime, reconcile it against the receipt with the project
owner before retrying. Successful completion removes the receipt. Rollback uses
the pre-upgrade project checkpoint, including state, bases and installed skills.

## User-owned maps, broader context and filename collisions

These are tier 3. The upgrader deliberately does not infer map ownership or domain
boundaries from prose. Review the map and every referenced context with the owner:

1. Preserve the original files in version control. Move CONTEXT-MAP.md to
   GLOSSARY-MAP.md and each mapped CONTEXT.md to its sibling GLOSSARY.md. If both
   names exist, reconcile their definitions into one authoritative glossary;
   retain broader custom material in an appropriate project document.
2. Update the map links and active consumers: AGENTS.md, CLAUDE.md,
   docs/agents/domain.md, active planning links and any custom domain loaders.
   Keep tracker labels, ADRs, model choices and accepted decisions intact.
3. If a managed root CONTEXT.md was manually renamed, leave its recorded base
   and provenance intact, then run `--apply-safe --adopt-current GLOSSARY.md`
   after the owner accepts the new file. This explicit adoption transfers the
   old record and resets the base to the current template after review. A missing
   or edited old base still needs restoration; the adoption flag does not bypass it.
   Mapped files without managed provenance remain project-owned and need no
   invented provenance entries.
4. Run the upgrade again, require no unresolved review and a no-change second
   run, then run the cold capability check. For a mapped project the domain
   prerequisite is GLOSSARY-MAP.md plus all resolved mapped glossaries.

Matt v1.3.1 removed the dedicated merge-conflict skill without a replacement.
Old installations may retain the file; remove or archive it only as an explicit
host cleanup after checking local edits. New conflict work uses the procedure in
`91-delegation-track.md`; no default command depends on the retired skill.

---

# Transition to the public V0.5 edition

The private V0.4.2 release is the source for this public V0.5 edition. Some V0.4.2 projects record `playbook_version: V0.4.0` because the installed template version is an edition stamp; both V0.4.0 and V0.4.2 are accepted as V0.4 starting stamps. A V0.3 project first uses the private migration bridge to V0.4. No direct public V0.3 upgrade is provided.

## Preparation

Pin a public V0.5 release tag in a separate stable checkout. Keep the private checkout available until each project has completed the transition. Confirm the project has a clean or intentionally preserved working tree and committed `.playbook-base/` pristine files. Run the skill's read-only plan before applying changes.

## Safe transition

```bash
python3 PUBLIC_STABLE_CHECKOUT/v0.5/scripts/upgrade-project.py PROJECT --apply-safe
python3 PUBLIC_STABLE_CHECKOUT/v0.5/scripts/compute-status.py PROJECT --check
```

The upgrader uses the project's recorded pristine bases to three-way merge managed files. It must preserve project-written content, retarget active playbook instructions from the old checkout to the public checkout, and produce a no-change second run. It updates the state and cadence file references without discarding project counters, decisions, or timestamps. A conflict, edited/missing base, or remaining old checkout reference produces `manual review:` and blocks the V0.5 stamp. Resolve the exact file, then rerun; use `--adopt-current FILE` only after accepting that file's final content.

After a clean run, verify that project `CLAUDE.md` and project `AGENTS.md` point at the public stable checkout, `.playbook-state.yml` says `playbook_version: V0.5.0` for the edition and records the verified installed release separately (for example `playbook_release: v0.5.2`), `prereqs_required: true`, and the second run changes nothing. If release proof is unavailable, `playbook_release: null` means unknown; do not infer an older release from `V0.5.0`. Run stage 00's cold path before resuming feature work. The project owner decides when to remove the old checkout; the upgrade tool does not delete it.

## Development checkout

Use a second checkout of public `main` for changes. Keep application projects pointed at the stable release checkout until a later upgrade is deliberately run. Do not retarget a project to the moving development checkout.


## Communication commands

Bootstrap and upgrade install `bro` and `in-your-own-words` under
`.agents/skills/` from the playbook itself. Both require an explicit request.
Setup links the same directories into `.claude/skills/` for Claude.
Use the [discovery checks](../../10-process/00-prereqs.md) to verify
the command resolves to the intended source. Check user-level skills too.

When preview reports an existing command, keep the previous version active
until the owner approves a migration. Back up the existing files and
installer history outside discovery. Compare edits, retire only those two
entries from any separate installer and move conflicting copies aside
before retrying. Keep other personal skills intact. Do not run two installers
for the same name. Restore the prior checkout, inventory and installer together
if reverting. Reapply approved customisations to the managed copies and
verify a second upgrade makes no changes.

After host reload, try both [commands](../README.md#ask-for-a-clearer-explanation)
on each host. Check that the goal restatement can be corrected and that
simplification preserves any risk or unanswered decision. Recheck command
ownership after updates to the playbook, upstream skills or host settings.

## Independent retro commands

Upgrade installs the local `matt-retro` adapter, its pinned full workflow and
MIT notice through the existing managed-skill mechanism. It exposes
`/matt-retro` in Claude and `$matt-retro` in Codex. gstack's existing `/retro`
(or `$gstack-retro`) stays separately callable. Customized local adapter files
use ordinary base-aware merge/review; preserve any pre-existing unowned skill.

If Matt's upstream bare `retro` was installed independently, inventory all
active project/user roots and runtime-advertised entries before rollout. Resolve
which provider each command loads; review customized content before explicitly
reconciling duplicate entries. The playbook upgrader does not rewrite upstream
installer lockfiles or remove user-owned skill directories. Re-run stage 00 cold
and confirm both distinct commands after the host reloads skill discovery.

## Portable skill inventory adoption

Use the existing tiered preview/Apply workflow with `--adopt-skills` and its
exact `--inventory-revision` to adopt a release-bundled inventory. Follow the
[adoption reference](../../scripts/skill-provisioning.md#adopt-through-bootstrap-or-upgrade)
for state/launcher ownership, refusal and recovery. Existing consumers receive
no fleet migration; required review withholds the new stamp. A prior bundleless
release needs deliberate upgrade to a verified bundled release. Review newer
local sources independently through Configure; they never silently advance the
Cloud proof. Apply monthly maintenance and affected compatibility checks before
adopting source, runtime, model or settings changes, retaining customizations and
separate runtime qualification. Automatic Conductor setup remains later work.

## Ordinary-build checkpoint adoption

Review the budget-floor section in project instructions before certification,
including `CLAUDE.md`, `AGENTS.md` and any project-local overrides. Foundations
[§11](../../00-foundations.md#11-the-budget-floor) owns the ordinary estimates
and the distinction from selected hard limits. In the read-only upgrade plan,
classify each inherited estimate, explicitly retained cap and ambiguous legacy
instruction; show its current wording and proposed disposition. A generic
`--plan` receipt alone does not establish that this review happened.

- Pristine inherited examples: accept the managed template's new estimates
  through the existing three-way merge and preview its diff.
- Explicitly retained hard caps: preserve their exact values and stopping
  behavior. Record the owner's deliberate retention in the existing reviewed
  project instructions. An estimate update never grants conversion authority.
- Legacy hard-stop wording or unclear intent (for example, “budget 60 calls”):
  preserve the text and report a tier-3 review. Ask the owner to choose reviewed
  conversion to estimates or deliberate retention as hard caps. Never infer the
  choice from this edition's defaults or another project's preference.

Resolve conflicts with a minimal reviewed edit. For conversion, use the current
ordinary estimate wording while retaining retry/no-progress guards, protected
ceilings and other project decisions. For retention, keep the selected cap and
state that reaching it stops the run. Only after owner acceptance use the
existing `--adopt-current CLAUDE.md` (or the affected managed file) with
`--apply-safe`. This records the current upstream base while preserving the
accepted project content; it does not make that content pristine. Missing or
edited bases still require their ordinary provenance review.

An unresolved review retains prior edition and release certification, including
tag-object and commit proof. Safe edits may remain visible. After resolution,
rerun the public upgrade command and require a second run with no changed files
for both conversion and retention. Check custom instructions and failure guards
in the resulting diff; do not certify from a generic preview or exit code alone.

## Managed gstack 1.111.2.0

Keep the prior adopted release, its runtime and both host journals until
verification succeeds. Never run upstream setup or uninstall against managed
skills. The upstream uninstaller can remove edited generated files.

1. Preview the [managed inventories](../../bundles/gstack/README.md) on both
   hosts. Expect 33 Claude and 32 Codex skills. The old `cso` notice retires
   on both hosts. Keep security review in stage 08.
2. Save conflicting files outside discovery and reconcile local changes
   before retrying. Only an unchanged managed copy may be retired. Keep
   personal installations separate and preserve the originals.
3. Apply through the adopted release and run `check-gstack`. Require a second
   install with no changes. Verify ownership of `/gstack-ship` or
   `$gstack-ship` before explicit invocation. Use manual stage 10 on ambiguity.
4. For rollback, restore the prior release and runtime first, then use its
   `recover-gstack` and `check-gstack`. Reconcile edits before recovery.
   If a retired copy was already missing, follow the reinstall guidance below.

## gstack debugging and landing

gstack retired `/investigate` in 1.98.0.0. On adoption of 1.101.0.0, route
saved debug instructions to Matt’s `/diagnosing-bugs` or the stage 11 manual
procedure. Preview both host inventories and reconcile customized retired
copies before applying. Run `/land-and-deploy` only on explicit user invocation.

To roll back across pins, restore the previous adopted Playbook release and its
recorded runtime, then run that release’s `recover-gstack`. If a retired endpoint
was already absent when the upgrade ran, the journal has no copy of that endpoint.
In that case, use the prior release’s `install-gstack` and `check-gstack` to
reinstall and verify its complete inventory. Keep any customized copy you moved
outside host discovery.
