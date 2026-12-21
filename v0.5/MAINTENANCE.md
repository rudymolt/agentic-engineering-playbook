# V0.5 maintainer cadence

> Maintainer-only procedure for upstream drift and release batching. Projects bootstrapped from the playbook do not copy this file or add these cadences to `playbook-cadences.yml`.

## Monthly upstream drift check

The **repository maintainer** owns this comparison. `.playbook-maintenance.yml` records `last_verified` and `next_due`; the weekly `.github/workflows/playbook-maintenance.yml` due-state check surfaces an overdue monthly comparison within seven days. The canonical release-readiness command also fails once `next_due` is reached.

Run once per month, and before a playbook release that changes an upstream skill contract.

0. Run `python3 v0.5/scripts/audit-upstream-installed.py` on the maintainer host and paste its
   report into the month's analysis note. It compares the installed skills and the gstack checkout
   with the pins in `upstream-skills.json`, re-derives every embedded reviewer digest, and lists
   skills installed but not registered (adoption candidates) and stale copies of renamed skills.
   It reports only; the decisions below remain human.

Run the [reviewed model checks](#reviewed-model-guidance) monthly.
Compare provider releases and retirements, CLI compatibility, model IDs,
effort controls and price changes. Record evidence and proposed migrations
in the monthly review. Preserve approved runs and custom settings.
The maintenance workflow checks sources on the first of the month and
on manual dispatch. The weekly due-state check runs independently.

For each proposed gstack pin, repeat the [managed migration checks](../analysis/2026-12-14-gstack-migration.md)
in disposable projects. Verify the exact release, both generated inventories,
load-time helpers, licenses and embedded review fallbacks. Test conflict
preservation, replay and rollback with both runtimes available. Keep upstream
setup and uninstall out of managed projects.

## Evaluate affected behavior before adoption

During the monthly comparison, identify which jobs could change. If nothing
affects behavior, record why and skip the experiment. Before recommending
a new skill, adapter, model, runner or setting, compare the current and
candidate versions on those jobs. Use the same inputs and permissions,
changing one variable at a time. Preserve the original release and runtime.

| Change | First evidence to collect |
| --- | --- |
| Matt Pocock skills | Rehearse a clean upgrade and a conflicting edit. For TDD or retro, check that the proposed regression test catches a later skip and accepts the intact log pair. |
| gstack review or QA | Verify exact-source report-only eligibility before invocation. Check both host inventories and runtime recovery. A manual fallback proves only the manual procedure. |
| pstack source or local harness | Identify the affected local adaptation. Replay its mapped behavior, including a failed action after healthy readiness. An upstream change alone leaves the local copy intact. |
| Model, effort, runner or settings | Verify actual identity and permissions. Recheck route availability at Apply, cancellation and approved jobs after a default change. If the old setup is unavailable, label the new evidence as a separate baseline. |

Use the [offline rehearsal](../bench/review-cases/UPGRADES.md) for the
affected rows. Repeat relevant actions on the actual candidate in disposable
projects. Check what the host loads after restart. Preserve project edits,
approved jobs, notices and rollback. Before retiring a local adaptation,
demonstrate equivalent behavior and recovery with a customized installation.

Only consider a [paired agent comparison](../bench/review-cases/README.md)
when deterministic checks cannot answer a question about judgment.
Agree on the budget first. Keep results advisory and outside ordinary CI.

Record the following in the existing dated analysis note for each change.

- **Scope** — date, current and candidate identities, affected jobs and
  hosts, relevant model, settings and permissions.
- **Evidence** — cases and commands, expected and observed outcomes on
  each version, evidence locations, exclusions and limits. Separate
  fixture results from installed-host observations.
- **Recovery** — edited files, saved choices, replay and rollback results.
- **Decision** — recommend, retain or defer, with reasons, unresolved
  risks, next check and maintainer disposition.

Reject a use that loses edits, bypasses approval or changes a report-only
job into a writer, even if it catches more defects. Keep the compatible
pin on a regression or inconclusive result. If it is unavailable, block
the affected job and offer the explicit manual route. A successful rehearsal
never applies an upgrade or advances the maintenance clock.

## Generated inventories

After editing `upstream-skills.json`, run `python3 v0.5/scripts/generate-upstream-inventory.py`
and commit the registry and generated inventories together.

1. Open the authoritative release page for each upstream dependency.
2. Compare the released/tagged skill tree with stage 00's accelerator inventory and the stage map.
3. Compare behaviour, not names alone: inputs, outputs, invocation ownership, dependencies, and removed/renamed commands. Update `upstream-integrations.json` only from the exact released or installed source that was inspected.
4. Re-check the release page on the day the sync is finalised. Main-branch trees and raw CDNs can lead or lag the released artefact.
5. If nothing diverged, update the verification date in stage 00 provenance plus `last_verified` and `next_due` in `.playbook-maintenance.yml`. If something diverged, update those dates and open one dated analysis note that identifies the source version, affected stages, correctness risk, and proposed batch.

For every embedded reviewer, run `scripts/check-upstream-compatibility.py` against the
resolved installed `SKILL.md`. A compatible result requires an official report-only mode
and the exact recorded digest. An incompatible or changed result keeps the manual route;
do not promote it by editing the digest alone. Exercise compatibility changes in a
disposable repository before recording them.

Completion criterion: every installed upstream command named by the live playbook is accounted for as current, renamed with compatibility, optional, or removed; the source versions, behavioural verdicts, source digests, fallbacks, and next due date are recorded; and `python3 v0.5/scripts/check-upstream-drift.py` passes. That checker now validates the integration manifest as well as the due date.

An integration entry's `last_verified` is the date that exact installed source was audited
for embedded behaviour. It does not advance `.playbook-maintenance.yml`: that file records
the separate released/tagged-source comparison, which still runs monthly and before a
release containing an upstream contract change.

## Release lanes

Classify each upstream-driven change before assigning a playbook version:

| Lane | Trigger | Timing |
|---|---|---|
| **Correctness** | Current guidance would make an agent run the wrong loop, violate an invariant, or fail a required install | Ship the smallest safe correction immediately |
| **Maintenance batch** | Vocabulary, provenance, ergonomics, optional integrations, or several compatible small changes | Batch normally no more than weekly |

The changelog `Why` paragraph names the lane. An explicit human request to release overrides the suggested calendar timing, but not verification or release invariants.

## Reviewed model guidance

`v0.5/model-guidance.json` is the only source of provider task-fit guidance. Each
entry records the model, tasks, risks, official source URL, section heading,
source locator and review date. Structured records carry a maintainer
summary and SHA-256 of the normalized provider text. For `linked_paragraph`
hash the immediate linked paragraph, for `model_card` the entire model
link, and for `matrix_row` the three rendered cells joined with ` | `.
Use the parser's `Node.render()` and UTF-8. Confirm wording, scope and
identity before reviewing a new digest. Legacy paragraph records remain valid. Live retrieval confirms or
withdraws entries; it never creates one.

Before each release, and when a provider changes its model-selection page, run
`python3 v0.5/scripts/check-model-guidance.py --pricing`. It checks Standard
input and output prices for each reviewed OpenAI model, fetches the official pages and
exits non-zero for any entry the current page no longer confirms. Use
`--page URL=FILE` to check retained page bytes offline. For a withdrawn entry,
read the page in full, then update or remove the entry in a reviewed PR. Add an
entry only from an explicit, unconditional provider statement whose surrounding
section was read in full; record the review date.

## Per-release evidence

Run the public release-readiness suite and record its result with the release.
The private historical benchmark runs are not part of this repository or a
public release gate. Add a public benchmark only after its fixtures and outputs
have their own privacy review.

## Source authority

- Release page and tagged source define what users can install now.
- Upstream `main` is an early-warning source, not a released contract.
- Cached repository pages and raw CDNs are corroboration, never the sole basis for declaring a release present or absent.
- Local installed skill files define what the current host will actually execute; record a version mismatch rather than silently blending behaviours.
- `upstream-integrations.json` is the executable allowlist for embedded behaviour; package presence alone never proves compatibility.

## Skill-quality audit

When a local skill changes:

1. Apply the invocation and information-hierarchy rules in `skills/README.md`.
2. Run `python3 v0.5/scripts/check-skill-metadata.py`.
3. Run the canonical `python3 v0.5/scripts/verify-playbook.py` release-readiness command.
4. Review the skill's completion criteria, references, and guardrails against the changed behaviour.

The audit is complete when metadata and prose agree on invocation ownership, every branch has a checkable completion criterion, and conditional reference is behind a pointer rather than on every run.

## Bundled project inventory

[Project provisioning](scripts/skill-provisioning.md) packages complete selected
upstream directories from the existing registry. Check this bundle during the
monthly review and before adopting source, runtime, model, or setting changes.
Review dependency closure, both invocation policies, licenses, compatibility,
and retained customization/recovery behavior. Regenerate the bundle record and
edition manifest in the reviewed change, run the canonical verifier, and retain
actual runtime qualification separately. Ordinary provisioning never updates
pins or adopts a newer source automatically.
