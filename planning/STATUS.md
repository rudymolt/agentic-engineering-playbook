# Planning status

active_features: 5

## Active features

- [Review wording](review-wording/spec.md) — `in-flight` · Phase 3.
  [Trial results](review-wording/slices.md) support keeping the current wording.

- [Upgrade evaluation](upgrade-evaluation/spec.md) — `in-flight` · Phase 5.
  [Rehearsal and maintenance](upgrade-evaluation/slices.md) use isolated projects.

- [Skill choice continuity](skill-choice-continuity/spec.md) — `in-flight` · Phase 4.
  [S1](skill-choice-continuity/slices.md) follows cancellation, Apply and changed source.

- [Offline review cases](review-cases/spec.md) — `in-flight` · Phase 2.
  [Preparation and scoring](review-cases/slices.md) use synthetic examples only.

- [CI skip coverage](ci-skip-coverage/spec.md) — `in-flight` · Phase 1 of the
  [playbook evaluation plan](../analysis/2026-12-20-playbook-evaluation-plan.md).
  [S1](ci-skip-coverage/slices.md) covers all skip positions in both jobs.

## Completed work

[CI performance and verification coverage](retros/2026-12-15-ci-verification.md)
shipped in `1632c48`. The [timing ledger](../bench/test-runtime/REVIEW-LEDGER.md)
tracks the baseline. The [investigation](../bench/test-runtime/VERIFICATION-FOLLOWUP.md)
records the remaining experiments and their limits.

[Maintainer checks and security review](retros/2026-12-14-maintainer-checks.md)
shipped in two parts, `7685153` and `e4c6fff`. The [archive](../archive/2026-12-14-maintainer-checks/slices.md)
records the checks. The [timing review](../bench/test-runtime/DELIVERY-REVIEW.md)
separates the accepted October results from possible future experiments.

The [seven retrospective closeouts](retros/2026-12-12-maintainer-closeouts.md)
record the published changes, remaining measurements and qualification limits.
See the [archive index](../archive/STATUS.md) for the original plans.

Playbook configuration UI: S8 accepted on `05de2a0` and shipped
in PR #20 as `0a3770e` on 2026-10-08. Planning artifacts archived; durable feature
entry points are [Configure](../v0.5/skills/ai-playbook-configure/SKILL.md),
[configuration boundary](../v0.5/scripts/playbook-config.md) and
[skill bindings](../v0.5/scripts/skill-bindings.md).

## Pending closeouts

This maintainer checkout intentionally has no root `.playbook-state.yml`.
The stage-10 closeout state is mirrored here; no consumer runtime state is created.

```yaml
last_updated: 2026-12-15T18:20:30Z
counters:
  features_shipped_total: 16
last_run:
  ship: 2026-12-15T17:26:45Z
  feature_ship: 2026-12-15T17:26:45Z
  doc_close: 2026-12-15T18:20:30Z
  retro: 2026-12-15T18:20:30Z
pending_closeouts: []
```

## Historical closeout notes

Counts and ownership below describe the time of each original closeout.

Conductor workspace metadata shipped in PR #58 as `4dd4f1a` on 15 November
2026. The published tree matches independently reviewed and fully verified
candidate `16bcadc`; noreply author/committer readback passes. Production
verification covers the published repository only. Doc-close and the
[feature retro](retros/2026-11-15-conductor-workspace-metadata.md) share this
closeout PR. No new release tag, consumer adoption or live startup support is
implied. Seven unrelated active features retain their existing ownership.

Consumer workflow reliability shipped publicly in PR #54 as `ba708b2` on
8 November 2026, with the reviewed v0.5.6 release. Published-source verification,
independent installed-consumer adoption and five-gate live qualification passed.
The [durable report](../docs/cloud-skill-provisioning/checkpoint-and-startup-qualification.md)
keeps native invocation, restart, historical incident and privacy limits explicit.
Doc-close and the [feature retro](retros/2026-11-09-consumer-workflow-reliability.md)
share this single closeout PR. Public production verification means the published
repository/release; private application deployment remains separately owned.
Only this feature is removed; seven other active features remain unchanged.



Cloud skill provisioning shipped in PR #48 as `b2262ef` on 2026-10-27.
Its tree matches the final independently reviewed and fully verified candidate;
post-merge noreply identity readback passes. Main CI `40447115724` passed
both required jobs. Production verification covers the published maintainer
repository and the retained effective-setup evidence; no consumer upgrade is
implied. This feature's completed production/doc-close/retro entry is cleared;
its release-consumer CLI follow-up is also complete. Doc-close and the
[feature retrospective](retros/2026-10-27-cloud-skill-provisioning.md) merged
in PR #49 as `a3540cf`. V0.5.3 is published as an annotated tag and non-draft
Latest Release. The [consumer report](../docs/cloud-skill-provisioning/consumer-qualification.md)
records passing adoption, exact-release recovery, offline replay and retained
recreation checks. Actual consumer Cloud/runtime invocation remains untested;
[maintainer runtime evidence](../docs/cloud-skill-provisioning/runtime-qualification.md)
keeps its existing scope.

Capability and existing authority shipped in PR #46 as `8f6a2f0` on 2026-10-25.
The merge tree matches final candidate `a3b732c`; noreply merge identities and
both required main CI jobs are verified. Production verification means the
published repository, not an installed consumer upgrade. Doc-close and the
[feature retrospective](retros/2026-10-25-capability-and-authority.md) are
complete on this closeout branch, awaiting human merge. Its pending closeout
is cleared here; all other feature closeouts retain their existing ownership.
The [closeout record](../archive/2026-10-25-deployment-capability-and-authority/closeout.md)
preserves review exceptions, CI repair evidence and release limits. Current
release pointers stay at V0.5.2; the feature remains under Unreleased.

Checkpoint performance shipped in PR #41 as `20eeb04` on 2026-10-13.
Its tree matches verified head `084857c`; noreply merge identities are verified.
Complete final tests and required PR CI passed. Doc-close and the
[feature retrospective](retros/2026-10-13-checkpoint-performance.md) are
complete in this release closeout PR, awaiting human merge. V0.5.2 tagging
follows the final release gates. The numerical acceptance disposition and
[durable measurements](../bench/test-runtime/CHECKPOINT-PERFORMANCE.md) remain
explicit; unrelated feature closeouts are unchanged.

Main Playbook CI `37727464514` passed at `0a3770e`. Production verification,
doc-close and the [feature retro](retros/2026-10-08.md) are complete on this branch.
The `playbook-config-ui` retro was marked complete, then its entry removed because
all three closeout conditions are satisfied. This mirrored update reaches main
only after human merge of the retro PR. No other feature closeout is cleared.
[Archived closeout](../archive/2026-10-08-playbook-config-ui/closeout.md) preserves
the dated initial deferral, final gate receipts, historical limits and candidates.

Merge privacy confirmation shipped in PR #39 as `98886bd` on 2026-10-09.
Main Playbook CI `37989627022` passed both jobs on the merge.
The post-merge file tree matches verified candidate `9bcba3b`; ten privacy
tests and public-content verification pass. Noreply author and committer
readback covers the sole newly added main commit. Doc-close and the
[feature retro](retros/2026-10-09-merge-privacy-confirmation.md) are complete
on this closeout branch, awaiting human merge for publication on main.
Its pending closeout is cleared; no unrelated closeout is changed.
[Closeout receipts](../archive/2026-10-09-merge-privacy-confirmation/closeout.md)
preserve verification, provenance and release-scope limits.

## Separate follow-ups

- Conductor workspace metadata: consumer repair publication and fresh real-route
  automatic-startup qualification remain separate. Follow the
  [metadata contract](../v0.5/scripts/conductor-workspace-metadata.md); guidance
  publication neither advances consumer pins nor establishes host binding.

- October upstream-drift comparison completed separately in PR #25, merged
  as `b55e02c` on 2026-10-08. The [comparison](../analysis/2026-10-08-upstream-drift.md)
  and maintainer state retain ownership under [MAINTENANCE.md](../v0.5/MAINTENANCE.md);
  next due 2026-11-08. This retro reconciles that landed state without rerunning
  the comparison or changing its pins or dates.
