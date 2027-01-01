# Test removal rule · 1 January 2027

The [trial](../../analysis/2026-12-31-test-removal-trial.md) shipped on the public
repository in `77ab4f7` (PR #81). The rule tied with the current checklist, so it
was not added. The merged files match the reviewed commit `507c5a3`, and the new
commit on main uses GitHub noreply addresses. Consumer projects are unaffected.

## 1. What worked

- **Fixing the decision rule first.** A tie meant no change, so the result needed
  no debate. It kept an unproven rule out of the playbook.
- **Reviewing the grading rules before the trial.** Three independent reviews found
  unclear cases that could have changed the result, and a third real loss.

## 2. What didn't

- **The unsafe case was too easy.** The current checklist caught it every time, so
  the rule had no room to do better.
- **Reviewers were not fully isolated.** Their sessions started inside this
  repository and may have loaded its `CLAUDE.md`. We checked the shell before
  launch, but not what the session itself loads. Of the five stage 12 patterns,
  this is **Tangled**.

## 3. What we learned

1. Try the current wording on a new case first. If it already scores full marks,
   find a harder case before running a comparison.
2. Start trial sessions outside the repository, with automatic instruction loading
   turned off.

## 4. Cadence

No change. The next upstream review is due on 13 January 2027.

## 5. Learning coverage and observational evaluation

We checked the planning records, Git history, review reports, run records and hosted
CI logs. No separate learning log was available.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 31 Dec 2026 – 1 Jan 2027 | 2 on 1 branch | 0/2 | 23h 11m 32s / 23h 11m 32s | 4 | 2 |

Time runs from the first implementation commit to the merge, for the whole branch.
Fixes from the four independent reviews came before each slice was accepted. Two
reviews confirmed a medium or higher finding by running it.

The [528-second CI wait](../../bench/test-runtime/REVIEW-LEDGER.md#test-removal-trial--31-december-2026)
is outside the full-coverage baseline because delivery ran its path check only.

## 6. Promotion

None. Both lessons come from one trial. Apply them if we run another comparison.
No glossary term, architectural decision or changelog entry is needed, because the
playbook did not change.

## 7. Field report

The [field report](../../analysis/field-reports/2027-01-01-test-removal-rule.md)
covers the review findings and a local test failure.

## 8. Follow-up

- Revisit the rule if a real review misses a harmful test removal.
- At the 13 January upstream review, check whether the bundled advice on deleting
  tests has changed.
- Decide whether to fix the setup test described in the field report.

## 9. State updates

- [x] Archived the plan and updated both status pages.
- [x] Updated the research note and analysis index with the outcome.
- [x] Recorded the CI wait, evaluation row and field report.
