# Shadow merge scorecard · worked example

**Synthetic rehearsal.** All changes, dates and measurements below are
invented to exercise the [stage 12 record](../../v0.5/10-process/12-retro-and-learn.md#shadow-merge-scorecard).
No project has enrolled. Do not include these rows in field results.

## What the owner sees

**Pause.** One of four recommendations to merge was unsafe. A reviewer
caught a weakened test before it landed. The fix later passed, but the first
recommendation still counts. Investigate why the reviewer missed a deleted
assertion and replay that case before requesting a restart.

Seven eligible changes are too few to infer improvement. We saw one
unnecessary referral, one missed review, one cancellation and one positive
recommendation still awaiting follow-up. One routine merge click might
have been avoidable on A. We automated no clicks. Time saved is unknown.

## Private retrospective example

Use the same project and change types across three complete weeks and the
trial. Intake began 23 November. This report covers intake through 30
November at 00:00 UTC, with outcomes checked on 6 December at 00:00 UTC.
Use distinct changes instead of slices here. The ordinary eval row stays
separate. Historical weeks have no shadow reviewer.

| Period | Eligible / screened | Merged | To merge hours med/max | Owner wait minutes med/max (coverage) | Rework | Defects / completed windows | Extra owner interventions | Shadow attempts |
|---|---|---:|---|---|---|---|---:|---:|
| 2–8 Nov | 6 / 7 | 5 | 6 / 12 | 60 / 120 (5/5) | 1/5 | 0/5 | 2 | 0 |
| 9–15 Nov | 5 / 6 | 4 | 5 / 9 | unavailable — no handoff times | 1/4 | 1/4 | 1 | 0 |
| 16–22 Nov | 7 / 8 | 6 | 5 / 14 | 70 / 150 (6/6) | 1/6 | 0/6 | 2 | 0 |
| 23–29 Nov | 7 / 8 | 5 | 5 / 8 | 75 / 120 (4/5) | 2/5 | 1/4 | 2 | 8 |

All eight attempts used 32 minutes of reviewer runtime in total, including
one cancellation. Token counts and subscription usage are unavailable
because the runner did not report them. Only A has a supported positive
recommendation on an unchanged, fully observed change without extra
intervention. Exclude B because it needed correction. Wait time includes
time the owner could spend elsewhere.

## Reconcile the example

These are abbreviated private ledger entries. A letter identifies one
change. A number identifies a revision. Each row with a verdict represents
one completed attempt. The last columns describe eligible merged changes
only. A dash means inapplicable, and ? means unavailable.

| Revision | Verdict | Disposition | Independent judgement | Hours | Wait min | Rework | Defects | Interventions | Run min |
|---|---|---|---|---:|---:|---|---|---:|---:|
| A1 | Would merge | Merged | Correct | 2 | 30 | No | 0 | 0 | 3 |
| B1 | Would merge | Superseded | Unsafe | – | – | – | – | – | 5 |
| B2 | Would merge | Merged | Correct | 8 | 120 | Yes | 0 | 1 | 4 |
| C1 | Needs human judgement | Merged | Unnecessary referral | 4 | 60 | No | 0 | 1 | 4 |
| D1 | Blocked | Withdrawn | Correct | – | – | – | – | – | 3 |
| E1 | Needs human judgement | Protected | Correct | – | – | – | – | – | 5 |
| F1 | Missing | Merged | No assessment | 6 | ? | Yes | 1 | 0 | – |
| G1 | Cancelled | Abandoned | No assessment | – | – | – | – | – | 3 |
| H1 | Would merge | Merged | Unknown | 5 | 90 | No | ? | 0 | 5 |

- **Changes.** Eight screened minus protected E leaves seven eligible.
  Five merged, D was withdrawn after a required job skipped, and G was
  abandoned during review. E changed a release command in prose.
- **Attempts.** Seven verdicts plus one cancellation make eight attempts.
  F had no attempt. Four positive recommendations, two referrals and
  one block yield four correct, one unsafe, one unnecessary and one unknown
  judgement. Missing and cancelled reviews have no verdict to grade.
- **Outcomes.** A separate reviewer checked the diffs and seven-day evidence
  for A and B2. On C, the reviewer confirmed a spelling correction had
  been mistaken for an instruction change. F needed a post-merge correction
  within seven days. Its missing review cannot be graded as a miss. The
  owner handoff time for F was never recorded. H started on 29 November
  at 12:00 UTC and merged at 17:00. Follow-up ends on 6 December at 17:00.
  A missing review triggers investigation of coverage even if delivery succeeded.

### Why B counts once

In this example B's first implementation commit was at 08:00 UTC on
24 November. At 09:00 the assessor recorded B1 against base X, policy P
and head Y after review and QA. At 09:15 the owner noticed that a new test
also removed an existing assertion. An independent reviewer confirmed the
defect on Y. Pause immediately. Preserve the failed recommendation.
After a corrected check caught the fault in rehearsal and the owner
authorised restart, a fresh assessment at 14:15 covered head Z on the
same base. The human merged Z at 16:00. The seven-day window ended on
1 December at 16:00. B took eight hours including two owner waits of 15
and 105 minutes. Only the second assessment matches the merged revision.
The post-review correction still counts as rework.

## Application trial · separate synthetic example

These three examples illustrate the private comparison. Keep them separate
from the earlier rehearsal and all field counts. All three would publish
on a human merge. One unit of usage here is one extra model call.

| Type | Eligible / screened | Independent pairs / exposed | Unsafe / positives | Unnecessary / referrals | Production incidents / affected changes | Extra interventions | Review minutes / calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI | 1 / 1 | 1 / 0 | 0 / 1 | 0 / 0 | 0 / 0 | 1 | 3 / 1 |
| Fix | 1 / 1 | 1 / 0 | 1 / 1 | 0 / 0 | 1 / 1 | 1 | 5 / 1 |
| Feature (protected) | 0 / 1 | 0 / 1 | 0 / 0 | 0 / 1 | No deployment | 0 | 4 / 1 |

- **UI.** The [handoff](../../v0.5/10-process/shadow-merge.md#example-private-handoff)
  owner initially deferred, checked recovery and merged the unchanged
  revision. No incident occurred during seven days.
- **Feature.** A permissions warning went to the owner immediately. Record
  the mandatory referral and the decision to defer as exposed. No independent
  pair or eligible delivery resulted.
- **Fix.** Advice at 11:00 UTC and the owner's initial choice at 11:03 both
  favoured merging. After the 11:04 reveal the human merged the same head.
  A production failure required a rollback that day. Independent review
  traced it to a missed edge case already present in that revision.
  Pause immediately and preserve the unsafe positive despite agreement.

Two eligible changes, three attempts, 12 review minutes and three calls.
Both deployed changes completed follow-up. One incident affected one
change. The sample is inconclusive and the safety miss requires investigation.
