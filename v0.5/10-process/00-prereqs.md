# 00 · Prereqs

> Run before any other stage. Normal sessions take the short warm path; bootstrap, upgrades, and capability changes take the cold path. Halt only when a required capability has no verified route.

**This stage in one breath:** Select warm or cold, verify every required capability has a structural, tool-assisted, or manual route, and report the active profile. Output: a pass, or a named missing capability that blocks dependent work while independent work can continue.

---

## Before the warm or cold path

In Conductor Cloud with an adopted inventory, confirm the whole setup step
succeeded and run the [offline inventory check](../scripts/skill-provisioning.md#before-work-in-cloud)
before work. Preserve local changes and installation history. A session that
started during setup needs a fresh skill catalogue. Other hosts and projects
without inventory adoption continue below.

## Choose the path

Take the **cold path** when `prereqs_required` is true or missing; `last_run.prereqs`, `decisions.capability_profile`, `capability_routes`, or `capability_routes.verified_at` is missing; the recorded playbook edition is behind the installed edition; a required file is missing; the host/runtime/tool installation changed; the project changed capability profile; or the previous prereq run failed. Before taking the warm path, run `python3 {playbook-path}/v0.5/scripts/release_provenance.py {playbook-path} --local-check {playbook_release} --tag-object {playbook_release_tag_object} --commit {playbook_release_commit}` when all three recorded values exist. This offline check requires a clean checkout still at the exact verified tag object and commit; failure or missing proof takes the cold path. An unknown release is reported as unknown, not as an older release. Bootstrap and `/ai-playbook-upgrade-project` set `prereqs_required: true` when an installation changes, so even a same-day upgrade cannot take the warm path accidentally.

## Warm path — normal session

1. Confirm the nine required root entries still exist: `CLAUDE.md`, `AGENTS.md`, `GLOSSARY.md`, `.playbook-state.yml`, `playbook-cadences.yml`, `planning/`, `archive/`, `planning/STATUS.md`, `archive/STATUS.md`.
2. Confirm `playbook_version` matches the installed edition (V0.5.0 for this edition), the offline checkout check passed, and no cold-path trigger above fired. Name `playbook_release` separately when reporting status.
3. Confirm every capability needed by today's work still has a non-empty route under `capability_routes`; read [`prereqs-capability-profiles.md`](prereqs-capability-profiles.md) only when a route is unclear.
4. Apply Check C.2 when today's work needs operation capabilities, Check D for high-stakes work, and the three cheap Check E security checks.
5. Set `last_run.prereqs` to now and recompute the status block; leave `capability_routes.verified_at` unchanged because only the cold audit rewrites the inventory.

Pass with: *“Prereqs verified (warm — {core|accelerated|extended}; required lanes covered; safety {on|off}).”* A missing root entry or changed capability routes to cold; a required lane with no route blocks dependent work, not work independent of that lane.

---

## Cold path — bootstrap, upgrade, or capability change

Read [`prereqs-capability-profiles.md`](prereqs-capability-profiles.md). Select **core**, **accelerated**, or **extended**; record it in `.playbook-state.yml → decisions.capability_profile`; and record the actual structural, tool-assisted, or manual route for every required lane under `capability_routes`. Then run Checks A–E, including C.2 when relevant. Package names choose the route; required capability lanes decide pass/fail.

## Check A — Matt Pocock accelerator inventory

Check every supported agent-runtime location before declaring a skill unavailable:

- Project roots: `.claude/skills/`, `.codex/skills/`, `.agents/skills/`.
- User roots: `~/.claude/skills/`, `~/.codex/skills/`, `~/.agents/skills/`.
- Runtime-advertised skills in the current session.

At stage 01, a missing configured playbook path is a source-location finding,
not evidence that the alignment procedure or a named skill is unavailable.
Require an accessible alternative checkout to be clean and match the recorded
verified tag object and commit before using its guidance or helpers. A missing
record or mismatch goes through Check C's owner/upgrade route; edition equality
alone is insufficient. Then inspect only the skill candidates relevant to the
selected alignment option in the roots above. Report which sources were checked before
claiming a manual fallback is necessary. An explicit user choice of manual
alignment needs no skill-absence claim.

The path list below mirrors upstream's bucketed Claude layout. A flattened install at
`~/.agents/skills/<name>/SKILL.md` or `.agents/skills/<name>/SKILL.md` counts name-for-name;
that is the layout verified on this host.

<!-- generated: upstream/check-a -->
```
.claude/skills/engineering/grill-with-docs/SKILL.md
.claude/skills/engineering/setup-matt-pocock-skills/SKILL.md
.claude/skills/engineering/to-spec/SKILL.md
.claude/skills/engineering/to-tickets/SKILL.md
.claude/skills/engineering/implement/SKILL.md
.claude/skills/engineering/triage/SKILL.md
.claude/skills/engineering/tdd/SKILL.md
.claude/skills/engineering/diagnosing-bugs/SKILL.md
.claude/skills/engineering/improve-codebase-architecture/SKILL.md
.claude/skills/engineering/prototype/SKILL.md
.claude/skills/engineering/domain-modeling/SKILL.md
.claude/skills/engineering/codebase-design/SKILL.md
.claude/skills/engineering/code-review/SKILL.md
.claude/skills/engineering/research/SKILL.md
.claude/skills/engineering/wayfinder/SKILL.md
.claude/skills/productivity/grill-me/SKILL.md
.claude/skills/productivity/handoff/SKILL.md
.claude/skills/productivity/grilling/SKILL.md
.claude/skills/productivity/writing-for-agents/SKILL.md
.claude/skills/engineering/pr/SKILL.md
```
<!-- /generated: upstream/check-a -->

In upstream v1.0.0, `/diagnose` was renamed `/diagnosing-bugs`, `write-a-skill` was replaced by `writing-great-skills`, and `caveman`/`zoom-out` were removed. In v1.1.0, `/to-prd` was renamed `/to-spec`; `/to-plan` and `/to-issues` were merged into `/to-tickets`; `/implement` and `/wayfinder` were added. In v1.2.0, `writing-great-skills` was renamed `/writing-for-agents` with no alias. Old paths count only as upgrade compatibility; new work cites current names.

For upstream skill invocation, verify both harness surfaces when present: Claude Code uses `disable-model-invocation: true`; Codex uses `agents/openai.yaml → policy.allow_implicit_invocation: false`. A user-invoked skill sets both, while a model-invoked skill omits both. `/writing-for-agents` is model-invoked as of v1.2.2. Codex `agents/openai.yaml` also carries picker metadata; its presence does not by itself change authority.

If a Matt skill is unavailable, name the manual route from the capability profile. Offer `npx skills@1.7.1 add https://github.com/mattpocock/skills/tree/v1.3.2` when the user wants the accelerated profile; after installation, `/setup-matt-pocock-skills` can configure tracker/domain files. The cold path passes without the package only when every required lane has an explicit manual route.

The installer command above pins both CLI 1.7.1 and Matt's v1.3.2 tag. Select
only the registered skills needed by the project; optional `/pr` is extended.
Matt's full retro is provided by the default-installed local `/matt-retro`
adapter (`$matt-retro` in Codex); gstack keeps `/retro` (`$gstack-retro`). Exclude
Matt's bare `retro` from this upstream installer selection. Before rollout, check
the active project/user skill roots and runtime discovery for existing duplicate
`retro` entries. If Matt's bare entry is already installed, preserve customized
content and reconcile its scope with the human before removing or renaming it;
verify each resolved command points to the intended provider. Do not select
`implement-spec` as the playbook build controller.
Preview with `--list` before installing, preserve customized installed files and
record per-skill bytes against commit `d1478fcb140db0b93c0c8df17bcfd311844749d0`.
Avoid a generic update command that advances the installation beyond this pin.
Existing projects first follow the [domain migration](../skills/ai-playbook-upgrade-project/MIGRATIONS.md).

When the user runs `/setup-matt-pocock-skills` in an existing project, start
from its tracker instructions, triage label mapping, PR intake setting and domain
layout. Preview edits against those files. Keep local choices unless the user
selects a change. For GitHub or GitLab, check that the CLI resolves the intended
owner and repo before creating labels. Preview any new remote and missing mapped
labels with the user before writing them. A legacy `CONTEXT.md` rename goes
through the domain migration above, including its collision checks.

## Check B — gstack accelerator inventory

Check project/user `.claude`, `.codex`, and `.agents` skill roots plus runtime-advertised skills. Check for any of these skill commands being available to the agent:

<!-- generated: upstream/check-b -->
```
/office-hours        /plan-ceo-review     /plan-eng-review     /plan-design-review
/plan-devex-review   /autoplan            /design-consultation /design-shotgun
/design-html         /design-review       /review              /devex-review
/qa                  /qa-only             /gstack-ship         /land-and-deploy
/canary              /benchmark           /browse              /open-gstack-browser
/setup-browser-cookies                    /setup-deploy        /setup-gbrain
/retro               /document-release    /document-generate   /codex
/careful             /freeze              /guard               /unfreeze
/gstack-upgrade      /learn
```
<!-- /generated: upstream/check-b -->

The pinned package declares 33 Claude skills. Codex gets 32 because the Claude
wrapper for Codex is excluded. Use [stage 08](08-review.md) for security review.
Keep personal installations separate. Never run upstream setup or uninstall
against [managed copies](../bundles/gstack/README.md).
For shipping, follow the [stage 10 ownership check](10-ship-and-deploy.md#1-release-engineer-and-command-ownership).
The package list does not identify which command a host will execute.

If gstack is unavailable, select the manual stage procedures for the required lanes and report a **core** profile. For a user-selected local install, use the [reviewed gstack release](https://github.com/garrytan/gstack/releases/tag/v1.111.2.0) and verify the checkout against the registry commit before setup. For managed projects, use the adopted release’s provisioner. Persistent memory (`/setup-gbrain`) and role-specific reviews are extended capabilities, not universal prerequisites.

Package presence is not sufficient for an embedded review route. For every stage-08/09
upstream reviewer that today's work may use, resolve the installed `SKILL.md` that the
current runtime would execute and run:

```bash
python3 {playbook-path}/v0.5/scripts/check-upstream-compatibility.py \
  --skill {manifest-key} --source {resolved-SKILL.md} \
  --fallback "{owning manual or adapter route}"
```

Exit 0 permits only the exact embedded entry point printed for the declared report-only
source. Exit 2 means use the named fallback;
it is a safe capability selection, not a failed prerequisite. Exit 1 means the manifest
itself is invalid and blocks the accelerated route until maintenance repairs it. Record the
result under the affected `capability_routes` lane. Do not invoke an unknown, incompatible,
missing, or source-drifted reviewer to discover its behaviour at feature time.

## Check B.1 — artifact write lane

Verify that the active browser/QA/design tool can persist screenshots or reports. When a home-directory report path is sandboxed, use a repository path or temporary directory and reference the evidence from the report. The lane passes when the evidence is durable and reviewable, regardless of its default output directory. For a project that explicitly adopted a verification harness, also confirm the selected `verify-<app>` route and evidence destination are available; this optional route is not a universal Cloud prerequisite.

## Check C — project bootstrap and version

Verify the nine required root entries from the warm path. Confirm `ci-gates.md` exists or the project records an explicit human deferral.

A missing required entry does not pass by inspection alone: restore uncustomised boilerplate through bootstrap or the upgrade tiers while preserving project content. Halt when restoration needs a human-owned choice that has not been made.

Compare `playbook_version` with the installed **edition** (V0.5.0 for this edition), never with a changelog release heading. For the **installed release**, run `python3 {playbook-path}/v0.5/scripts/release_provenance.py {playbook-path}` against the selected checkout and compare its verified release tag, tag object, and commit with `playbook_release`, `playbook_release_tag_object`, and `playbook_release_commit`. If any value differs, offer `/ai-playbook-upgrade-project` for a reviewed installation change; an upgrade may wait until a clean boundary, but the nudge is recorded. If proof is unavailable, report `installed release: unknown (unverified source)` and ask the project owner to check its pinned checkout. An unverified source needs the cold prerequisite path on later sessions until release provenance is established; this protects against silent in-place checkout changes. Do not infer a release from the path, changelog, or edition stamp, and do not call the project behind on that evidence alone. Ordinary warm sessions use the local check without re-querying the public tag.

For UI projects, verify `DESIGN-GLOSSARY.md` (or a split `design-glossary/`), `ui-kitchen-sink.html`, and `frontend-design-language-guide.html`. A missing UI artefact routes to the bootstrap choice in `../20-frontend-track.md` before UI implementation. A recorded `decisions.no_ui: true` skips this branch.

## Check C.1 — model-routing route

Verify `capability_routes.model_routing` names the actual route available in this host: current tab, automatic sidecar, or manual Conductor new-tab handoff. Confirm discovery/authentication, requested-versus-runtime-reported model identity evidence, permission strength, fresh Verify context, handoff delivery, and one fallback. Generated model self-description does not count as identity evidence. Read [`../93-model-routing-track.md`](../93-model-routing-track.md) only when model routing is needed or the route changed. Add `.playbook-routing/` to the project `.gitignore`; it holds local cross-tab handoffs, never durable feature docs. When resuming a cross-session, worker, or host handoff, reconcile the supplied [pickup brief](pickup-brief.md) before treating its route or evidence as current.

Before approving an unattended route, check the exact Build, Verify, repair
and any separate QA model and effort with each selected runner. For Codex,
check `codex --version`, `codex login status` and the app server's `model/list`.
If `gpt-6.3-astra` is missing, check the [CLI release notes](https://learn.chatgpt.com/docs/changelog)
and account availability. Report the observed version and missing identity,
then offer a client update and rediscovery or an explicit alternative.
A model visible in another host cannot establish local sidecar access.

## Check C.2 — operation capabilities

When planned work needs a shared database, bulk-data operation, deployment or
external verifier, check its dependencies during planning, before dependent
work. This is conditional discovery, not a cloud audit for unrelated sessions.

1. Identify the intended environment and actual resource target, provider/tool,
   runner and required operations. Check application and direct database targets
   agree where both exist; confirm Preview isolation from production when used.
   For data risk, identify a usable backup and isolated-restoration route under
   [stage 10](10-ship-and-deploy.md#persistent-data-recovery-gate).
2. Inspect existing authentication and scoped capabilities privately through
   the intended tool/runner. Use safe status or scoped read probes without
   exposing credential values. Sufficient project-scoped access passes even if
   global listing is denied. A variable's presence, including a write-only
   variable, proves neither its value nor the target or operation capability.
   Treat unproved capability as unknown; these probes grant no mutation authority.
3. Preflight the **exact selected verifier** early. Coordinator authentication
   does not prove verifier authentication. Use its working login without another
   sign-in request. An existing alternate host route must preserve the selected
   model, fresh independent context and required permission boundary; otherwise
   follow [model routing](../93-model-routing-track.md) to select a route.
4. For a gap, record one precise private-setup request: failed capability,
   intended target/runner, redacted evidence, required setup and blocked work.
   Keep that unchanged request pending across retries/handoffs. Continue only
   independent work. Recheck affected evidence after a runner, VM, target,
   credential or relevant tooling change; update a changed gap rather than
   repeating an unchanged request. New capability evidence never enlarges authority.

Complete this check when each needed capability has evidence or a named blocker
in the existing plan/verification record. Blocked dependencies do not pass the
overall prerequisite gate. Early evidence does not replace stage 10's final
target and recovery-coverage check immediately before mutation/release.

At the existing monthly [maintenance checkpoint](../MAINTENANCE.md) and explicit
software, skill, model, setting or provider upgrades, review changed capability
contracts and compatibility. Adopt reviewed pins through the existing
[upgrade preview/migration route](../skills/ai-playbook-upgrade-project/SKILL.md),
preserving user customizations and recoverable prior configuration; revalidate
affected routes after adoption. No per-turn upstream check is added.

## Check D — high-stakes safety route

For production code, customer data, or frozen reference tiers, prefer structural controls such as `/guard`, host sandbox/permission profiles, or an equivalent read/write boundary. When the host lacks them, state the allowed edit directory, require human approval for destructive operations, and use a separate read-only or human verifier. Halt when neither structural controls nor that manual boundary can be maintained.

## Check E — security floor

1. `.gitignore` covers `.env`, `.env.*`, and the stack's local credential carriers.
2. A quick tracked-file scan finds no obvious assigned API keys, secrets, tokens, or passwords. A hit follows the incident rule in `../00-foundations.md` §10: report it to a human and stop; history cleanup follows the human's replacement, never precedes it.
3. The stack's lockfile is present and tracked when the ecosystem uses one.

This floor is silent when green.

---

## When all checks pass

Set `capability_routes.verified_at` and `last_run.prereqs` to now, set `prereqs_required: false`, recompute the status block, and state: *“Prereqs verified (cold — {core|accelerated|extended}; required lanes covered; optional accelerators: {available/missing}; safety {on|off}).”* Then await the user's request.

## Provenance

<!-- generated: upstream/provenance -->
The Matt Pocock accelerator inventory and behaviour contracts were verified on 2026-12-13 against the released `mattpocock/skills` v1.3.2 tag. This source review does not qualify a host installation. The gstack inventory was last verified on 2026-12-14 against the reviewed source at 1.111.2.0 (a3f7389). Embedded reviewer source audits are dated 2026-11-18, 2026-11-19, 2026-12-14; every inspected upstream workflow currently falls back to a playbook-owned route. Host capability claims were verified on 2026-07-09 against the first-party sources linked in `prereqs-capability-profiles.md`. Maintainers re-check released-source inventory through `../MAINTENANCE.md`.
<!-- /generated: upstream/provenance -->

For mapped domains, `GLOSSARY-MAP.md` plus every resolved mapped glossary satisfies
the domain entry prerequisite. Do not create a competing root glossary.

The separate monthly released-source comparison completed on 2026-12-13;
next due 2027-01-13. See the [dated maintenance analysis](../../analysis/2026-12-13-upstream-drift.md)
for candidate-source drift, removed/renamed commands and manual fallbacks.
Matt source adoption is recorded separately from historical host-audit dates;
the comparison and source review do not qualify installed skills or upgrade a host.

---

## Next

- All checks pass, user described a feature → open `01-align.md`
- All checks pass, user reported a bug → open `11-debug.md`
- All checks pass, user said ship/deploy → open `10-ship-and-deploy.md`
- Project behind the installed edition or verified release → offer `/ai-playbook-upgrade-project`
- Required capability has no route → name the lane and block dependent work; continue only independent work
- Unsure → run `/whats-next`
