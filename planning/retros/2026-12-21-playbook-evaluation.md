# Playbook evaluation · 20–21 December 2026

The [five-phase pilot](../../analysis/2026-12-20-playbook-evaluation-plan.md)
shipped on the public repository in `4bc165e`. Its files match the reviewed
commit `e724253`. The sole new commit on main uses GitHub noreply addresses
for both identities. Both required jobs passed on main in run
`50851960533`. Delivery ran its scope check only. Consumer release pins
and installed skills are unchanged.

## 1. What worked

Moving one skipped result through every group exposed 54 gaps in the old
tests. The unchanged collector rejected all 56 invalid cases and accepted
the intact logs. A second test caught a simulated save after cancellation.
Checking both files and the skill chosen by a fresh job made the error visible.

## 2. What didn't

Every reviewer approved the safe refactor. None of those six reviews tested
whether a skip later in the log still caused rejection. The
[comparison](../../analysis/2026-12-21-review-wording.md) gave us no reason
to shorten the checklist. The regression test now exercises that behavior.

Of the five stage 12 patterns, **Nodding** fits this gap. All six
reviewers accepted the reasoning without independently testing a later
skip. We found no evidence that lost records, scheduling, discovery or
handoffs caused the omission.

## 3. What we learned

The scorer originally checked the assigned request but could accept a
packet missing its proposed change. Checking every file against a fresh
copy closed that gap. All 18 original packets passed the stronger check
and replay returned the same decision. No additional live reviews ran.

## 4. Cadence

Keep the monthly review date and weekly retrospective. The maintainer
index records no dismissal history. The [525-second review wait](../../bench/test-runtime/REVIEW-LEDGER.md#evaluation-pilot--21-december-2026)
is outside the full-coverage baseline because delivery ran its scope check only.

## 5. Learning coverage and observational evaluation

We checked the planning records, local verification report, Git history
and hosted review logs. The skip and cancellation tests preserve the two
examples above. No separate learning log was available.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 20–21 Dec 2026 | 5 phases on 1 branch | 0/1 branches | 2h 10m 15s / 2h 10m 15s | 2 | 0 |

One commit covered all five plans. Timing runs from that commit to the
merge, excluding the earlier experiments. Count the two independent
final review assignments once each, including their rechecks. Both
reported low-severity findings. Fixes preceded final acceptance, and
neither review found a medium-or-higher defect.

## 6. Promotion

Keep the [maintenance procedure](../../v0.5/MAINTENANCE.md#evaluate-affected-behavior-before-adoption)
and evaluation terms already added to the [glossary](../../GLOSSARY.md).
One comparison on one model does not establish a general rule for
consumers. No new skill, architectural decision or mandatory review step
is warranted.

## 7. Field report

The [field report](../../analysis/field-reports/2026-12-21-playbook-evaluation.md)
records the packet finding, verification permissions and budget boundary.

## 7b. Follow-up

At the next upstream review on 13 January 2027, or before adopting an
earlier change, maintainers should repeat the relevant
[upgrade checks](../../bench/review-cases/UPGRADES.md) on the actual
candidate. Verify saved choices, local edits and recovery on affected hosts.

## 8. State updates

- [x] Archived the five plans and updated the maintainer index.
- [x] Kept the cadence and consumer checklist unchanged.
- [x] Recorded the unreleased changes, evaluation row and field report.
