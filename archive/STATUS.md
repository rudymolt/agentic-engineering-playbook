# Archive status

archived_features: 21

## Shipped features

- [Protect behaviour when tests are removed](2027-01-01-test-removal-rule/slices.md) — 2027-01-01, `77ab4f7`.
  Trial only, rule not added. [Retrospective](../planning/retros/2027-01-01-test-removal-rule.md).

The [evaluation pilot](../planning/retros/2026-12-21-playbook-evaluation.md)
shipped five planned features together on 21 December 2026 in `4bc165e`.

1. [CI skip coverage](2026-12-21-ci-skip-coverage/slices.md)
2. [Offline review cases](2026-12-21-review-cases/slices.md)
3. [Review wording](2026-12-21-review-wording/slices.md)
4. [Skill choice continuity](2026-12-21-skill-choice-continuity/slices.md)
5. [Upgrade evaluation](2026-12-21-upgrade-evaluation/slices.md)

- [Maintainer checks and security review](2026-12-14-maintainer-checks/slices.md) — 2026-12-14, `7685153` and `e4c6fff`. [Retrospective](../planning/retros/2026-12-14-maintainer-checks.md).

The [December reconciliation](../planning/retros/2026-12-12-maintainer-closeouts.md) records
the release evidence, lessons and remaining follow-ups for these seven features.

- [Pinned gstack provisioning](2026-11-01-pinned-gstack-provisioning/slices.md) — 2026-11-01, v0.5.4.
- [Complete Matt bundle](2026-11-01-complete-matt-bundle/slices.md) — 2026-11-01, v0.5.4.
- [Edition and installed release](2026-10-15-edition-release-identity/slices.md) — 2026-10-15, v0.5.3.
- [Verifier performance](2026-10-09-verifier-performance/slices.md) — 2026-10-09, v0.5.2.
- [Pstack result consistency](2026-10-09-pstack-result-contract/slices.md) — 2026-10-09, v0.5.1.
- [Matt skills migration](2026-10-09-matt-skills-migration/slices.md) — 2026-10-09, v0.5.1.
- [Apply recovery artifact visibility](2026-10-08-apply-recovery-gitignore/slices.md) — 2026-10-08, v0.5.1.

### Earlier closeout records

- **Conductor workspace metadata** — shipped 2026-11-15 in PR #58 as `4dd4f1a`.
  Candidate `16bcadc` passed independent review, the full verifier and both
  required CI jobs. [Closeout](2026-11-15-conductor-workspace-metadata/closeout.md)
  and [retro](../planning/retros/2026-11-15-conductor-workspace-metadata.md) share
  one follow-up PR. Consumer repair and live qualification remain separate.

- **Consumer workflow reliability** — public behavior shipped 8 November 2026
  in PR #54 as `ba708b2`, released as v0.5.6. Archived at
  `2026-11-09-consumer-workflow-reliability/`; doc-close and
  [feature retro](../planning/retros/2026-11-09-consumer-workflow-reliability.md)
  share one closeout PR. The [durable report](../docs/cloud-skill-provisioning/checkpoint-and-startup-qualification.md)
  records separately verified adoption and bounded live startup evidence.

- **Cloud skill provisioning** — shipped 2026-10-27 in PR #48 as `b2262ef`;
  merged tree matches the final reviewed/verified candidate. Archived at
  `2026-10-27-cloud-skill-provisioning/`. Doc-close and
  [feature retro](../planning/retros/2026-10-27-cloud-skill-provisioning.md)
  merged in PR #49. V0.5.3 is published; the
  [consumer report](../docs/cloud-skill-provisioning/consumer-qualification.md)
  records passing published-release CLI checks and retained recreation. Actual
  consumer Cloud startup/runtime invocation remains outside that evidence.

- **Deployment capability and existing authority** — shipped 2026-10-25 in
  PR #46 as `8f6a2f0`; final verified head `a3b732c`. Archived at
  `2026-10-25-deployment-capability-and-authority/`. Doc-close and
  [feature retrospective](../planning/retros/2026-10-25-capability-and-authority.md)
  are complete in this closeout PR, awaiting human merge. Original review
  exceptions and failed verification attempts remain qualified in the
  [closeout record](2026-10-25-deployment-capability-and-authority/closeout.md).
  No tagged release or unrelated feature closeout is included.

- **Checkpoint and delivery verifier performance** — shipped 2026-10-13 in
  PR #41 as `20eeb04`; verified head `084857c`. Archived at
  `2026-10-13-checkpoint-performance/`. Doc-close and
  [feature retrospective](../planning/retros/2026-10-13-checkpoint-performance.md)
  are complete in the release closeout PR, awaiting human merge. The maintainer
  accepts measured gains while four original speed targets remain unmet;
  retain 512, stop further experiments, preserve compatibility limits.

- **Playbook configuration UI** — shipped 2026-10-08 in PR #20 as `0a3770e`;
  S8 accepted on final candidate `05de2a0`. Archived at
  `2026-10-08-playbook-config-ui/`. Doc-close complete; [feature retro](../planning/retros/2026-10-08.md) complete
  on the retro branch, awaiting human merge for publication on main.
  Historical failures and qualification limits remain retained.

- **Merge privacy confirmation** — shipped 2026-10-09 in PR #39 as `98886bd`;
  final product candidate `9bcba3b`. Archived at
  `2026-10-09-merge-privacy-confirmation/`. Doc-close and
  [feature retro](../planning/retros/2026-10-09-merge-privacy-confirmation.md)
  complete on the closeout branch, awaiting human merge for publication on main.
  No new release or unrelated feature closeout included.
