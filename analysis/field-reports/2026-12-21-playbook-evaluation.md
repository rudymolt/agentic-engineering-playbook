# Playbook evaluation · 20–21 December 2026

The [retrospective](../../planning/retros/2026-12-21-playbook-evaluation.md)
covers the V0.5 maintainer repository at `4bc165e`. An installed consumer
release is inapplicable here. The five phases shared a single
implementation commit. Timing and rework use the branch as the unit.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 20–21 Dec 2026 | 5 phases on 1 branch | 0/1 branches | 2h 10m 15s / 2h 10m 15s | 2 | 0 |

## Proof events

On 21 December a fresh reviewer removed the proposed change from synthetic
packets. The scorer still accepted the results. The original checks covered
prompt changes, so self-review could plausibly miss this. The updated
[trial tests](../../bench/review-cases/test_trial.py) exercise missing,
edited and extra files. The finding was low severity and falls below the
catch threshold in the table.

The comparison completed all 18 planned attempts without a retry or paid
overage. Finishing the planned schedule did not exercise a run-level stop.
There was no acceptance refusal or structured escalation.

## Verification friction

On one Linux runner a write succeeded even though the access check said a
file was read-only. The rollback test failed on both the base and candidate.
Removing all extra permissions prevented the delivery monitor from starting.
Removing only the file-access overrides let both checks run. All 1,493 local
verifier tests passed without skips.

## Verdict

Keep full packet validation. When testing write denial, verify the actual
write fails in a disposable project. Preserve the permissions needed for
file monitoring. The experiment required no installer or workflow change.
