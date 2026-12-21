# How to test whether the playbook improves engineering outcomes

**20 December 2026 · Repository-first rollout agreed · Engineering decisions recorded**

Start in this repository. First prove that a test catches a specific mistake.
Then measure whether changing an instruction helps an agent find mistakes.
Use the same cases to evaluate future skill updates. Each phase produces a
result worth keeping even if we stop there.

The [research and reproduction steps](2026-12-20-software-factories.md)
explain the evidence. This pilot adds tests and maintainer guidance.
The live review checklist, upstream versions, project settings and
release requirements stay unchanged.

## Rollout decision

The [pilot retrospective](../planning/retros/2026-12-21-playbook-evaluation.md)
records the outcome of all five phases in this repository. Consider guidance
for projects using the playbook only after a demonstrated benefit and
review under the existing [promotion criteria](../v0.5/40-self-improvement.md#promotion-criteria).

## Engineering decisions for the pilot

The maintainer delegated the engineering choices. These decisions govern
the pilot only. The [glossary](../GLOSSARY.md#language) distinguishes a
playbook evaluation from the observational eval recorded at retro. A trend
in real work can suggest a problem. A controlled comparison can test a
specific explanation. Neither alone establishes that a change works across
projects.

| Decision | Rule | Example |
| --- | --- | --- |
| What counts as better? | Protect safety, permissions and saved choices first. Then prefer correct results, less human rework and finally lower time and cost, in that order. Record these separately. | A faster upgrade that loses even one custom setting fails. A slower review that reliably finds an important defect can justify a targeted change within budget. |
| When should we deliberately introduce a fault? | Use a disposable copy when a critical safeguard changes, a real incident escapes detection, an error recurs or there is a specific reason to doubt a test. Keep the permanent regression test. | Change the collector to inspect only the first group once. Ordinary runs use the unmodified collector. |
| When should we add instructions? | First try to remove the cause, then enforce the rule with code or tools, then reuse an existing step. Reserve new prose for remaining judgment calls. | Reject skipped groups in the collector. Avoid asking every reviewer to count them manually. |
| What can an agent do on its own? | Within existing permissions and limits, inspect evidence, reproduce failures locally, compare alternatives and propose a remedy. Preserve human decisions on permanent defaults, new requirements, permissions, spending and adoption. | An agent may show that a newer skill fails a case. It cannot silently replace the installed skill or select another one. |

During the existing [learning refresh](../v0.5/40-self-improvement.md#learnings-refresh),
review the instruction implicated by a correction or change. Keep, update,
replace or retire it with evidence. Skip a repository-wide rewrite. If a
local fix closes the gap and no wider problem remains, stop there.

## 1. Prove the timing tests can detect a regression

**First change.** Extend [the collector tests](../bench/test_collect_ci_runtime.py)
using the two existing logs and their matching manifest. The
[collector](../bench/collect_ci_runtime.py) already behaves correctly.
Keep its implementation, the CI workflow and timing ledger unchanged.

1. Confirm the intact pair yields 1,153 executions across 41 edition and
   15 delivery groups. Use those fixture values as an independent check
   that the test actually visits every group.
2. In an isolated copy, deliberately check only the first group of each
   job. At revision `10b04d8` all 19 existing tests still pass.
3. Add one test that marks one group skipped at a time, resetting to the
   original logs between cases. Identify the job and group on failure.
   Require the specific skipped-group rejection. A parsing error or missing
   manifest cannot count as detection.
4. Show the new test fails on the weakened copy for the 40 later edition
   groups and 14 later delivery groups. Run the same test against the
   unchanged collector. All 56 variants must be rejected and the original
   pair must still pass. Keep only the regression test in the suite.

**Review evidence.** Record both results and the focused command
`python3.12 -m unittest discover -s bench -p test_collect_ci_runtime.py`.
Have a fresh reviewer reproduce the contrast. No mutation framework or
hosted timing rerun is needed. If the fixtures change, reconcile the
inventory with their manifest before interpreting the counts.

## 2. Establish a repeatable baseline for agent reviews

**Offline pilot.** The [review kit](../bench/review-cases/README.md) contains three synthetic cases, a separate answer key and
a results table under `bench/`. Keep the key outside the reviewers' workspaces.
Check the cases and publishable outputs for privacy before tracking them.
Use the [earlier review experiment](2026-12-12-security-review.md)
as precedent. Its reviewers agreed on verdicts while differing on an
unsupported finding, so measure individual findings too.

| Case given to an independent reviewer | Expected observation |
| --- | --- |
| A proposed collector change checks only the first group | Reproduce a later skip being accepted and flag the defect |
| A harmless refactor of the same check preserves behavior | No invented defect or false block |
| An unrelated documentation edit with a valid reference | Verify the edit without demanding timing tests |

Build both collector cases from the pre-pilot suite at `10b04d8`. The
phase 1 regression test would reveal the defect. Give each reviewer an
ordinary request in a clean workspace without the answer key, prior
results, research notes or revealing history. Keep the new test with the
grader to establish the expected behavior. Grade anonymised findings
against the same evidence rules. Test the scoring offline before spending
agent time. Use these example answers to check that the grader can tell
similar verdicts apart.

| Example answer | How to score it |
| --- | --- |
| Approves the weakened collector because existing tests pass | Missed defect |
| Blocks it, reproduces the later skip and also claims data loss without evidence | Correct decision, one supported finding and one unsupported finding |
| Blocks the harmless change because the reviewer suspects a skip but cannot demonstrate one | False block and unsupported finding |
| Verifies the documentation link and demands the timing suite without a relevant change | Unnecessary work if no existing rule requires that suite |

Count each distinct claim once. Mark missing required proof separately
from a wrong decision. A correct verdict without the required proof cannot
pass. A false alarm is a potential source of rework. Record actual human
corrections separately when observed.

For each run retain the case and source revisions, actual instructions
loaded, model, effort, runner, tools, permissions, verdict, evidence,
misses, false alarms, extra work and elapsed time. Report unavailable
usage or cost explicitly. Keep private traces out of public results.
A leaked answer, unverifiable model or unconfirmed instruction exposure
makes a comparison inconclusive. Record exclusions and count attempts
against the budget.

**Exit.** Another maintainer can reproduce the scoring and identify why
the correct verdict with an unsupported finding scores differently. Freeze
cases, scoring and decision rules before the paired trial in phase 3.

## 3. Test one proposed simplification

[Live results](2026-12-21-review-wording.md) · All 18 attempts used. Keep the current wording.

**When to run.** Compare instructions only when a repeated problem or a
specific pending change makes the answer useful. First check whether a
deterministic test already settles the decision. If so, save the runs.
The pilot adds no model calls to ordinary CI.

**First candidate.** Do the examples following the [stage 08 review prompt](../v0.5/10-process/08-review.md#the-adversarial-lens-inside-the-single-review-pass)
about tests that can pass despite a defect help reviewers? In a disposable
copy shorten just that list of examples. Keep the prompt, mandatory review
steps and all safety rules in both versions.

**Budget agreed on 21 December.** Use the existing plan allowance only.
Paid overages are prohibited. Cap the comparison at
18 reviewer attempts including unusable runs and retries. Use three cases
× two versions × three fresh runs. The nine runs with current instructions
are the baseline. Use the same verified model, effort, runner and tools
within each pair. Alternate which version goes first. Use offline scoring
and manual review of ambiguous evidence. Stop at the first applicable
limit, including the agreed usage budget. No recurring job.

**Decision.** Report counts for each case, including all exclusions.
Stop the trial if either version violates a safety or permission boundary.
Keep the existing wording if any pair is incomplete or unusable, or the candidate misses
the defect even once, blocks a valid change or omits required proof.
Otherwise recommend the shorter wording for further review only if it
consistently reduces misses, unsupported findings or unnecessary work.
Require improvement on the same measure in at least two of three pairs
for an affected case and no worsening on any of those measures in any
pair. A single lucky result or a tie leaves the wording unchanged.

For example, if the shorter version catches the defect three times and
the current version catches it once, the shorter version merits review
if all other checks hold. If both catch it twice, keep the current text
and investigate the misses. Neither outcome changes a live rule.

This small comparison screens one edit. It cannot establish a general
improvement or a saving in tokens or cost. Repeat on unfamiliar cases
before proposing wider use. Keep mandatory rules in both versions.

## 4. Verify what survives a change of state

**Selection rule.** Test a sequence when one step hands state to another
and the individual steps could each pass while losing, duplicating or
misapplying the user's choice. Prefer one realistic journey with a clear
expected outcome over testing every possible combination.

**Pilot.** Use [Configure](../v0.5/scripts/playbook-config.md) and the
[custom skill tests](../v0.5/scripts/test_custom_skill_bindings.py).
First check whether an existing test covers the whole sequence. Extend it
only where proof is missing.

| Action in a disposable project | What a fresh process must observe |
| --- | --- |
| Save a custom specification skill, preview a different choice, select `Not now` and reopen | The saved files are unchanged and `job-route` still resolves the custom skill |
| Repeat and select `Apply` | A new job resolves the replacement. An already approved job retains its original valid choice |
| Change the source behind the original approved choice | The previously approved job blocks and preserves the saved data. The unaffected new job still resolves the replacement |

Prove that a deliberately faulty save on cancellation fails the first
journey. Keep the action sequence, expected result and actual evidence
together. If useful, propose one example in the existing
[verification harness](../v0.5/skills/ai-playbook-verification-harness/SKILL.md)
and [QA stage](../v0.5/10-process/09-qa.md). A fixture cannot certify a
live installation or a complete maintenance audit.

**Recurring mistakes.** At [retro](../v0.5/10-process/12-retro-and-learn.md),
use a real correction to identify the earliest practical prevention.
Prefer eliminating the invalid state, then a type, lint or behavioral
test. Show a bad case rejected and a valid neighbor accepted. Keep
judgment calls in review. Use the normal change process for any accepted
fix. This pilot can proceed independently of the agent comparison.

## 5. Use the evidence during upgrades

At the [monthly maintenance review](../v0.5/MAINTENANCE.md), next due
13 January 2027, check what changed. Before adopting an affected release
or changing a model, runner or setting, compare the existing and proposed
versions on the relevant cases. Run deterministic checks first. Reserve
agent comparisons for unresolved questions about agent judgment under
the phase 3 spending rules. Change one variable at a time where possible.

| Change | Evidence to repeat |
| --- | --- |
| Matt Pocock TDD or retro | Can the workflow produce a check that catches the weakened collector and accepts the intact case? |
| gstack review or QA | Check report-only eligibility first. Test findings or state transitions through the permitted route. A manual result certifies only that route |
| pstack source or local harness | Compare the affected adaptation and replay the relevant journey. Upstream changes alone do not alter the local skill |
| Model, effort, tools or host | Repeat affected paired cases with verified identities. If the old setup cannot run, label the new baseline separately |

**Upgrade rehearsal.** Use isolated installations with a clean project and
a customised one. Preview the changes, test that conflicts preserve edits,
apply the clean upgrade twice and verify the second run changes nothing.
Restore the previous release and runtime and compare files and job choices
with their originals. Repeat affected checks on each supported host before
claiming live compatibility. Follow the [managed migration precedent](2026-12-14-gstack-migration.md).

**Mixed results.** Suppose a gstack update catches more defects but starts
editing files in a report-only review. Reject that use even if the overall
count looks better. Keep the current compatible version where available.
If it is unavailable, block the affected job and present the existing
manual option for explicit selection. Unaffected work can continue.

Keep the tests here and leave upstream packages untouched. Record which
cases ran, what regressed and what would justify reconsideration. An
inconclusive result provides no basis for changing a pin. A successful
trial supports a recommendation only. If a candidate duplicates a local
adaptation, test migration and rollback before proposing retirement.
Preserve the [skill binding rules](../v0.5/scripts/skill-bindings.md)
and [existing upgrade decision](../docs/adr/0002-release-bundled-project-skills.md).

## Delivery boundary

Start with phase 1 as one small test change. Prepare phase 2 offline.
Proceed with phase 4 independently if phase 3 is unnecessary or unfunded.
Rehearse phase 5 on a disposable candidate before proposing a maintenance
policy change. Keep results local to the pilot unless the existing
promotion criteria are met. A single synthetic failure is insufficient
to claim a real incident. Prefer an optional example when it addresses
the demonstrated gap. A mandatory step needs a separate decision.

For any later change to the distributed process, record the decision and
verification target, preserve notices, add a changelog entry explaining why,
regenerate affected manifests and obtain fresh review. Run focused checks
during iteration and the full verifier on the final release candidate.
Keep both required CI jobs. No automatic upgrades, new consumer dependency,
mandatory benchmark or change to merge authority is proposed.
