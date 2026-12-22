# 10 · Ship and deploy

> This stage owns the steps from a green slice to verified production, including PR evidence and release closeout.

**This stage in one breath:** Take the green slice from merge to verified-in-production, then close out the feature's planning docs. Output: shipped, release-noted, doc-closed.

---

## When to run

After stages 07, 08, and 09 are complete for a slice or feature, and the user says ship — or when a stage 07 build loop finishes its final review and the user picks a ship option from the menu below.

Shipping assumes the work was built on a feature branch. If work accidentally happened on `main`, move it to a feature branch before opening the PR, but treat that as recovery rather than the normal workflow.

For an active [shadow trial](shadow-merge.md), check private intake even
for one-line changes that skipped alignment. Recheck compatibility and
current evidence. Show ordinary gate results and deployment effects.
Raise safety findings immediately. Record the owner's initial choice before
revealing the private recommendation for the same revision. Track the final
action separately. The human performs every trial merge. Exclude
automated lanes from the trial and never forward a shadow recommendation
to the live bridge.

## The ship menu

When the work is ready to ship (all slices built, final review passed), offer typed options rather than assuming scope:

> Ready to ship. Choose:
>
> - Type **ship PR** — open the pull request and run the full gate check; then you merge in GitHub.
> - Type **deliver to PR** — after an approved envelope, let `/ai-playbook-deliver` own Build → Verify → QA → exact PR handback; it stops before merge.
> - Type **K4.1 merge** — only for an admitted eligible lane with current standing authority; launch a fresh process-attested merge session for the exact PR head.
> - Type **ship and clean up** — open the PR and run the gates; once you've merged, I'll prune merged and gone-remote branches and reconcile `main` so the repo is clean for the next feature.
> - Type **clean up only** — skip shipping; prune merged/gone branches and reconcile `main` now.
> - Type **stop here** — leave everything as-is.

Rules the menu never overrides: **the merge is the human's act unless the exact
PR independently passes an admitted K4.1 fresh-session contract** (gate check
item 2 below); branch pruning checks the host's PR state before deleting
anything Git ancestry alone cannot prove merged (squash merges hide ancestry);
and clean-up touches branches and `main` only — it never archives a live
planning folder, because **doc-close fires on feature ship, not slice ship**
(see the doc-close ritual below).

## The sequence

### 1. Release engineer and command ownership

Start with explicit user intent from the menu above. Verify what the active
host resolves before invoking any release workflow. Check the project and
user skills, host commands, built-ins, selected version and the exact installed
source against the reviewed installation record. Record the host, command,
source digest and ownership result. A directory name or default prompt
cannot establish ownership.

| Observed route | Decision |
| --- | --- |
| A reviewed prefixed installation uniquely owns the resolved endpoint | Use `/gstack-ship` in Claude or `$gstack-ship` in Codex only within the approved scope. |
| A reviewed installation uniquely owns legacy `/ship` | Use it only when the host confirms that no built-in, command or second skill shadows it. |
| Missing command, competing aliases, changed source, unsupported version or unknown resolution | Use manual stage 10 below. Never guess which alias wins. |

The pinned package declares `gstack-ship` on both hosts. The managed Claude
directory remains `ship` and the Codex directory remains `gstack-ship`.
Both managed copies require explicit invocation. Recheck resolution after a host, package or settings change.
Installation, implicit invocation settings and a green review grant no
publication, merge or deployment authority.

**Manual stage 10**

Confirm the feature branch is based on current `main`, run tests, audit coverage, push, open PR.

Commit messages and PR descriptions lead with the value or why, then the what. Never submit a bare file changelog. This reinforces the dependency rule: every new dependency is named and justified in the PR description.

After the PR opens, the human project owner reviews and merges it manually in GitHub. See `../50-how-to-write-code-with-ai.html` (interactive HTML — open in a browser) for the human-side workflow.

An agent-authored PR body carries a short structured trail: risk assessment, what was tested (commands/flows), and findings fixed plus how each was verified — not just a summary.

Optional `/pr` (Matt, v1.3.2) helps describe the change: choose a small visual
when useful, show before/after evidence, and explain rollback difficulty and
affected consumers. Preserve the repository's PR template and required review
trail; stage 10 owns publication and merge authority. This presentation practice
comes from [Matt's pr skill](https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/pr/SKILL.md),
whose visual guidance credits Dex Horthy / Humanlayer's `show-me`.

### 2. `/land-and-deploy` — Release Engineer

The user explicitly invokes this skill after selecting the merge and deploy scope. It merges the PR, waits for CI and deploy, and verifies production health.

### 3. `/canary` — SRE

Post-deploy monitoring loop. Watches the production signals for the time window your project defines (typically 15–60 minutes after deploy). If signals fail, follow the recovery authority rule below: execute an already-authorized exact recovery action when its gates hold, or request the uncovered decision while investigating safely.

### 4. `/benchmark` — Performance Engineer

Baseline page-load times and Core Web Vitals. Used at later cadences to detect regression.

## Persistent-data recovery gate

Apply this gate before a release or mutation that affects persistent data or
creates a risk requiring data recovery: schema/data-shape changes, bulk edits,
deletions, and application behavior that changes stored data even without
migration files. Presentation-only deployments do not require backup/restore
verification by default; an explicitly stricter project policy still applies.
This gate also applies in local and shared environments where the operation
has that risk. Preview isolation is checked separately below.

1. **Plan capability and resource limits early.** Use
   [Check C.2](00-prereqs.md#check-c2--operation-capabilities) during planning to
   identify target access, backup and isolated-restoration capabilities. Under
   [foundations §1](../00-foundations.md#1-the-collaboration-contract), an
   authorized operation includes necessary backup, isolated restore verification,
   scoped retries, verification-input repairs and owned-copy cleanup within its
   scope, target, effects and limits. Use existing approved resource/cost limits
   for necessary temporary resources. If incremental cost cannot be bounded
   within those limits, request one concrete estimate/ceiling decision early and
   retain it across retries/handoffs; block dependent resource creation until
   settled. Unknown cost is not zero cost.
2. **Identify the recovery point.** Establish the actual affected store and
   environment through target-specific evidence, not credential presence or a
   variable name. Create a timestamped backup under the authorized operation and
   identify its retained recovery point, source target, captured scope and time.
   Record the retention-policy reference and the recovery method to be tested.
3. **Actually restore it in isolation.** Restore that identified recovery point
   into a disposable target owned by this verification operation. Confirm its
   isolation from live data and external effects before restoring or testing;
   a restore test must not send live notifications or mutate another environment.
   Check affected schema/data integrity and relevant read/smoke behavior to
   demonstrate usability. Scale checks to the change; a full application
   regression suite is not automatic for each restore test. Backup API success
   or an unexecuted restore command is insufficient. Retain redacted target and
   recovery-point identifiers, coverage, timestamps, executed checks and results
   in the existing verification record. Failed or missing proof blocks the
   dependent release/mutation; repair or retry only within existing authority
   and cumulative failure guards.
4. **Establish current recovery coverage immediately before the change.**
   Reconfirm the actual release/mutation target, successful restoration evidence
   and coverage of its actual pre-change state. Show how intervening writes will
   be preserved or replayed, with evidence appropriate to the selected recovery
   method. A recent backup timestamp or early access check alone does not prove
   coverage. A changed recovery point/method needs corresponding restoration
   evidence; stale or failed evidence blocks the dependent action. If coverage
   requires a maintenance/write-pause window, propose its concrete scope and
   obtain that decision unless already authorized, then verify coverage within
   it. Deployment authority alone permits neither downtime nor data loss.
5. **Clean up only the owned disposable copy.** Record ownership and exact
   resource identity before cleanup; remove only this operation's disposable
   verification copy within the approved scope. Retain the identifiable backup
   under its existing retention policy. Backup authority grants no deletion of
   retained backups or unrelated resources. Carry any cleanup failure as a named
   blocker with its resource/cost exposure; a retry or handoff does not reset it.

Keep a compact record of authorization provenance/scope, actual target, runner,
capability result, recovery point, restoration result, current coverage, resource
limits and pending requests in the plan/verification record. Use the
[pickup brief](pickup-brief.md) when handing off. Revalidate changed capabilities
without re-requesting unchanged authority or weakening fresh Verify independence.
Unrelated work can continue while dependent verification, mutation or release is
blocked. This procedure confers no broader credentials, changed target,
unauthorized migration, unapproved spending or merge authority.

### Recovery authority after a failed change

Before rollback or live restoration, compare the exact proposed action, target,
effects (including writes lost or replayed), downtime and limits with existing
authorization. Reuse valid authority for that exact action and proceed only
with current capability and applicable recovery evidence. Otherwise request
only the uncovered decision and keep that recovery action blocked while safe
investigation continues. Backup permission and a successful rehearsal do not
authorize live restoration, loss of subsequent writes or a different target.
Stop, hard limits, quotas and cumulative failure/no-progress guards still apply.
This rule governs both canary recovery and [stage 11](11-debug.md).

## Shipping a migration (schema or data-shape changes)

Promoted from Sample Athletics case-study folklore to rule (V0.2.7):

1. **Backup and isolated restoration precede migration.** Apply the persistent-data recovery gate above, including current target and pre-change/write coverage, locally and in any shared environment. The migration itself must also be authorized.
2. **The rollback has actually been executed.** Every migration ships with a rollback that has been run against a copy of real(istic) data — written-but-never-run rollbacks are untested code on the worst possible path. Rehearse: apply → roll back → re-apply.
3. **Migration and dependent code ship separately** where the stack allows: the migration lands first (backwards-compatible), the code that requires it second — each individually revertable. A failed migration follows stage 11 with a rehearsed recovery option subject to the recovery authority rule above.

Isolated backup restoration and apply → roll back → re-apply prove different
things. Neither substitutes for the other or authorizes a live migration/recovery.

## The gate check (before anything ships)

The project's `ci-gates.md` defines the minimum machine-enforced gates for agent-authored PRs (tests, lint/typecheck, dependency advisories, secrets scan, one human approval). Before shipping:

1. Confirm every gate is green, or that the human has recorded an explicit override in the PR (who, why, which gate). A silent skip is a blocked ship.
2. The merge itself is the human's act unless the project explicitly admitted
   K4.1 and a new transcript-free session independently persists an allow
   decision, rechecks host/Mission Control state, and uses the exact expected
   head. Builders and coordinators never merge. K4.1 stops at merge and claims
   no Tier B/C, non-bypass, deploy, or release authority. Never approve your
   own PR or edit CI config to turn a gate green.
3. No `ci-gates.md` in the project? Run the gates manually, record the results in the PR description, and propose bootstrapping the file.
4. Never force-push over remote commits you have not reconciled. A push that would discard commits the run did not incorporate stops and asks.
5. **Preview deployment gate.** When the hosting provider builds a preview deployment per PR (Vercel, Netlify, and similar), verify it before the merge: wait for the preview build, confirm the preview environment is isolated from production (especially database and email/notification secrets), and run a smoke test against the preview URL. No merge until the preview and smoke test pass. Projects without preview deployments record that in the ship notes and rely on the local verification ladder plus post-merge `/canary`.
6. **Overdue architecture cadence.** An insist-level overdue architecture review runs before the merge, not after it (stage 06's timing rule) — deferring it past the merge turns its findings into a follow-up PR. A nudge-level overdue is surfaced but does not block the ship.
7. **Review conversations.** Read current PR review threads and comments before declaring the PR ready to merge. For each actionable finding, fix it and verify the updated head; for a stale or incorrect claim, reply with the evidence. Resolve addressed threads in the PR host. If a thread needs human action or cannot be resolved with the available permission, report its link as a remaining merge blocker.
8. **Verification timing.** During PR iteration, run focused checks for the changed surface. A documentation-only edit needs its relevant Markdown, link, public-content/privacy, and generated-file checks; do not restart a long repository-wide suite after each small edit. Run all required full gates on the final candidate before shipping. If the candidate changes afterward, refresh any gate that must attest the final head.
9. **Persistent-data recovery.** When actual data risk triggers the gate above,
   require retained recovery-point identity, successful isolated restoration and
   current pre-change/write coverage immediately before release/mutation. If
   merge triggers that action automatically, establish the evidence before merge;
   a separately authorized deploy refreshes it at that boundary. Record the
   presentation-only exception when applicable and honor stricter project policy.

## The doc-close ritual (mandatory at this stage)

> **Scope clarification (V0.2.1):** doc-close fires when a **feature** ships — that is when its planning folder closes. Shipping an individual *slice* updates `last_run.ship` and the slice counters but does **not** trigger doc-close; the planning folder stays live while the feature has open slices. (Benchmarked agents reading the raw state files reasonably concluded otherwise; this paragraph and the cadence guard in `playbook-cadences.yml` remove the ambiguity.)

Before `/canary` exits, run the **canonical doc-close ritual** in `../30-document-lifecycle.md` — eleven steps, from the opening `git status --short` to the intentional doc-close commit. The list lives there and only there; this stage adds nothing to it.

Feature closeout is durable work, not a conversational reminder. When the feature reaches production, create or update its `pending_closeouts` entry immediately. Mark `production_verified` after the production check and `doc_close: complete` after the ritual. Leave the entry present for stage 12 even when doc-close completes.

Closeout mechanics: the merged feature branch is closed scope, but do not open a branch per closeout step either. Doc-close, its release metadata, and a same-session stage 12 feature retro share **one fresh closeout branch and one PR** (see the closeout rule in `../30-document-lifecycle.md`). With the ritual's current-release pointers committed in that PR, `/ship-release` tags after a single merge instead of discovering missing metadata afterwards.

## State update

> **V0.5:** after applying this update, set `last_updated`, recompute the `status:` block at the top of `.playbook-state.yml` (headline, overdue cadences, features by stage), and set `status.computed_at`. Every state write sets `last_updated` — not just `/whats-next`. Update `planning/STATUS.md` / `archive/STATUS.md` too if this stage opened, closed, or archived a feature folder. The recompute is scriptable: ``python3 {playbook-path}/v0.5/scripts/compute-status.py .`` — recompute by hand only if the project cannot run Python.

```yaml
counters:
  features_shipped_total: +1
last_run:
  ship: {ISO timestamp}           # latest slice or feature delivery
  feature_ship: {ISO timestamp}   # set only when the whole feature ships
  doc_close: {ISO timestamp}   # days_since_last_doc_close is derived from this; no stored counter to reset
pending_closeouts:
  - feature_slug: {feature-slug}
    title: {feature title}
    shipped_at: {ISO timestamp}
    production_verified: true
    doc_close: complete
    retro: pending
active_features:
  # remove the shipped feature
```

Return the terminal routing block after recomputing status:

```yaml
playbook_result:
  outcome: complete
  next_stage: 12-retro-and-learn
  required_actions: [feature-retro]
```

This example follows the state block above, where production verification and doc-close are complete. Earlier exits preserve the ordered remainder and route to its first action: `[production-verification, doc-close, feature-retro]`, then `[doc-close, feature-retro]`, then `[feature-retro]`. The coordinator consumes this block before suggesting unrelated work.

---

## Next

- Shipped and verified → open `12-retro-and-learn.md` (runs after every shipped feature)
- Doc-close due → follow `../30-document-lifecycle.md`
- Deploy failed → open `11-debug.md`
- Unsure → run `/whats-next`
