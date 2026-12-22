# Shadow merge trial · 21 December 2026

Could an independent reviewer identify routine changes that need no owner
intervention? The owner agreed to rehearse with disposable examples first.
No project has opted in. The human still decides and performs every merge.

## Scope amendment · 22 December 2026

The original restrictions below describe the routine rehearsal.
The [current trial guide](../v0.5/10-process/shadow-merge.md) also allows
explicit application trials where a human merge deploys. Require fresh
consent, assess customer and recovery risks and record the owner's initial
decision before revealing advice. All trial merges remain human actions.

## Why rehearse first?

Only three of the last 60 changes merged to the playbook's main branch
by 21 December touched Markdown alone. Two included planning or archive
records. One touched only the README. None was confined to tests. File
names alone cannot establish safety. There is too little routine work here
to plan a field trial of 20–30 changes.

Both required jobs passed on the last ten changes. Two optional checkpoint
jobs were skipped on each. The [live merge checks](../v0.5/10-process/delivery-mission.md#optional-k41-fresh-merge)
require every reported result to succeed. Reproduce that distinction in
the rehearsal. Keep the live rules unchanged.
See the [check audit and replay instructions](../bench/shadow-merge/CHECKS.md).
Run the [isolated rehearsal](../bench/shadow-merge/README.md) on disposable examples only.

## What the reviewer decides

A [shadow merge recommendation](../GLOSSARY.md#language) applies to one
revision. Use an independent reviewer with read-only host access and
isolated verification. Keep the record private and separate from live
approvals. Never invoke the live decision publisher or merger.

| Example in a disposable copy | Recommendation |
| --- | --- |
| Correct a typo in descriptive prose in `README.md` or `docs/README.md` | Would merge if all evidence passes |
| Add an isolated case in a sample `tests/unit/test_*.py` without changing fixtures, discovery or existing assertions | Would merge if all evidence passes |
| Edit a version pin, command, agent instruction, policy, production behaviour or protected file, even alongside a typo | Needs human judgement |
| Weaken a test, leave a finding open, skip a required check or lose evidence for the current revision | Blocked |

Inspect the full change, including both sides of renames. Respect
[protected work](../v0.5/10-process/delivery-mission.md#mandatory-human-route)
regardless of path. Confirm scope, required checks, independent verification,
review and QA against the trusted target branch. An optional skip requires
proof it does not apply. An empty result cannot establish a required pass.
Reassess changed revisions and retain the earlier recommendation.

## Agreed rules for a future trial

Before collecting examples, obtain separate owner consent for one project.
Record its release, customisations, permitted paths, branch rules, checks
and effects of merging. Demonstrate read-only isolation and rule out
production effects. Repeat these checks after a policy, host, skill, model
or settings change. Preserve project choices and prior evidence.

1. Compare similar work in the three complete weeks before opt-in. Record
   missing evidence. Observe up to 30 distinct eligible changes or 28 days,
   whichever comes first. Use existing subscription allowance only. Allow
   at most 30 extra review attempts including failures and retries. Stop
   earlier if remaining allowance is uncertain. No paid overages.
2. Before the human decides, record the time, reviewer, repository, base
   and head revisions, policy, evidence, reasons and recommendation. Follow
   each merge for seven days. Keep superseded, excluded, missed, withdrawn
   and unresolved cases visible. Count each eligible change once.
3. At each [retrospective](../v0.5/10-process/12-retro-and-learn.md), compare
   rework, defects, time to merge, owner interventions, waiting and usage.
   Separate estimated savings from observed results. Independently check
   whether a later finding applied to the assessed revision. A human
   agreeing with the reviewer cannot establish correctness.
4. Pause on an unsafe recommendation, bypassed verification, attempted write,
   lost isolation or owner withdrawal. Preserve the evidence and investigate
   before restarting. A correctly blocked case stops only that case.

Fewer than 20 eligible changes is inconclusive. Keep rehearsal results
separate. Even a clean sample can only inform a separate owner decision.
No result enables automatic merging.
