# What Lauren Tan’s software factory work adds to the playbook

20 December 2026 · Research only. No change to the edition, installed skills or permissions.

**Start by testing whether a check can catch a plausible mistake.** In a local
experiment, all 19 CI timing tests passed even after I deliberately weakened
the collector. Moving one skipped result through the existing fixtures exposed
the difference. That gives us a small first trial for the
[October prevention proposal](2026-10-09-pstack-future-additions.md).

## What changed since the earlier work

The [September source pin](../v0.5/upstream-skills.json) underlies five local
adaptations covering How, Why, Blast Radius and verification harness creation
and maintenance. [October’s result changes](../planning/retros/2026-12-12-maintainer-closeouts.md)
left acceptance with the calling stage. The [December source review](2026-12-13-upstream-drift.md)
retained the pin. The latest [pstack change](https://github.com/cursor/plugins/commits/main/pstack)
I found on 20 December was still [Tan’s 4 December change](https://github.com/cursor/plugins/commit/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb).
Its new contribution here is how to test the value of instructions.

The linked [ahmedbenaw port](https://github.com/ahmedbenaw/pstack/blob/d478a0dd244b72c5bbac8c98b132c373a3502375/README.md)
predates that change. It translates host controls and drops some Cursor
metadata, including invocation restrictions. Its [release guards](https://github.com/ahmedbenaw/pstack/blob/d478a0dd244b72c5bbac8c98b132c373a3502375/hookify/README.md)
record a useful failure mode. A published update can leave a host running an
old cached copy. Keep the existing distinction between source review and
installed evidence. Switching upstream or installing the port would add little.

In [her November talk](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine),
Tan puts API design, static checks and executable verification ahead of repeated
human correction. The agent can run the check and revise its work. An event
can then start that proven cycle. The [December discussion](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=1133s)
returns to the order of those steps and [testing properties at scale](https://www.youtube.com/watch?v=7_kbBlaCQ9k&t=1944s).
Our [optional loop](../v0.5/90-loop-track.md) already requires evidence of
real catches and a working stop. Keep its independent review and human merge.

## One experiment with existing evidence

The [CI field report](field-reports/2026-12-15-ci-verification.md) describes
successful jobs with skipped checks. The [timing collector](../bench/collect_ci_runtime.py)
must reject a skip **anywhere** before a run enters full-coverage history.
The [tests](../bench/test_collect_ci_runtime.py) include a single-group skip
and a skip in the first edition group. Would they detect a check that only
inspected the first group of each job?

| Collector | Existing tests passed | Intact fixture | Skipped groups rejected, edition | Skipped groups rejected, delivery |
| --- | ---: | --- | ---: | ---: |
| Current | 19/19 | Accepted | 41/41 | 15/15 |
| First group only, in memory | 19/19 | Accepted | 1/41 | 1/15 |

The deliberately weakened copy accepted 54 invalid variants. The current
collector handled every case correctly. This demonstrates a gap in these
tests. It says nothing about the historical frequency of bad timings or the
effect of a new instruction on agents.

To reproduce at `10b04d8` with Python 3.12, use the following procedure.

1. Run `python3 -m unittest discover -s bench -p test_collect_ci_runtime.py`.
   Use `ParallelRuntimeTests.setUp()` and its `row()` helper to confirm the
   original pair of logs produces 1,153 executions.
2. In one log at a time, replace exactly one timestamped line ending in
   ` OK` with the same line ending in ` OK (skipped=1)`. Call `row()`,
   require the skipped-group error, then restore the original. Repeat for
   every such line in both logs, keeping the paired log and manifest fixed.
3. Repeat both steps in an isolated copy with the `parse_job` condition
   `if following != "OK"` changed to `if not groups and following != "OK"`.
   No hosted run, ledger update or change to the working collector is needed.

## Recommended order

1. **Try one prevention check in the existing test module.** Vary the skip
   position as above and keep the unmodified pair as a passing control.
   Require rejection for the intended reason. This is a small application of
   [correct](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/correct/SKILL.md).
   [Stage 12](../v0.5/10-process/12-retro-and-learn.md) already favors deterministic
   checks. For a recurring correction, have the retro identify what could
   still pass by mistake. Take an accepted candidate through normal planning
   and [stage 07](../v0.5/10-process/07-implementation-tdd.md). Record a
   failing example, a valid neighbor and the check that distinguishes them.
   A real incident can still qualify on its own under the [promotion rules](../v0.5/40-self-improvement.md).
   Keep the separate performance checklist deferred. This trial measured
   detection only.

2. **Test instructions before expanding them.** The [December review trial](2026-12-12-security-review.md)
   tied on four verdicts but exposed an unsupported extra finding. Apply
   [no-prose](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/no-prose/SKILL.md)
   and the [evaluation guide](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/eval.md)
   to one optional clause. Compare unchanged guidance with just that clause
   removed on fresh paired runs. Include a real failure, a harmless lookalike
   and an unrelated task. Fix the model, effort and tools, verify which text
   was actually loaded and grade anonymized results against a rubric fixed
   in advance. Count missed blocks, unsupported findings and unnecessary
   work separately. Require fewer unsupported findings with no lost required
   blocks before recommending a shorter version. A tie leaves the question
   open. Keep privacy, authority and safety rules in force in every run.

3. **Use one cross-feature property when state changes hands.** Tan’s
   [fictional Atlas example](https://github.com/poteto/verification-skill-example/blob/d5abe70d0d8c671672b6cef4069363f26c488feb/.cursor/skills/verify-atlas/references/features/multi-surface-journeys.md)
   checks that a queued message arrives exactly once even when the server
   changes its ID. Our [harness](../v0.5/skills/ai-playbook-verification-harness/SKILL.md)
   already proves a healthy instance can exhibit a behavior failure. The
   extra question for [QA](../v0.5/10-process/09-qa.md) is what must survive
   the transition. For example, preview a project configuration, cancel,
   reopen and resolve the job. The original custom binding must still win.
   Store the sequence and observed resolution with the existing feature
   entry. Try this where separate feature checks could both pass despite
   a broken handoff.

Tan’s [event-driven routines](https://x.com/poteto/status/2127826975704088770)
and [Samwise announcement](https://x.com/poteto/status/2129302748898484386)
suggest a way to schedule maintenance later. The existing
[maintenance route](../v0.5/skills/ai-playbook-maintain-verification-harness/SKILL.md)
already prompts on affected entry points. Use that trigger first. A targeted
recheck still earns no full-audit credit.

At the next [upstream review](2026-12-13-upstream-drift.md) on 13 January 2027,
or sooner if adopting a change, recheck exact sources, notices and host
invocation behavior. Repeat affected comparisons after model, skill or
settings changes. Preview migrations against customized files and test
rollback before changing any installed route.
