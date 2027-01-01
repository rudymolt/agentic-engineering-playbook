# Should the playbook manage the quality of a project's whole test suite?

30 December 2026 · Revised after four critiques. No change to the edition, bundled skills or project settings.

**Update, 1 January 2027.** P3 went to alignment and was trialled. The rule
[did not beat the current checklist](2026-12-31-test-removal-trial.md), so it was
not added. P1 and P2 have not been started. The rest of this note is unchanged.

**Answer on 30 December: take one change to alignment.** Before a refactor removes
old tests, show that the behaviour they protected is still covered. A bundled
skill tells agents to delete tests without asking for that proof. The other
ideas need evidence first or have been dropped.

| Idea | Status |
| --- | --- |
| [P3 · Protect behaviour when tests are removed](#p3-protect-behaviour-when-tests-are-removed) | Tested, [not added](2026-12-31-test-removal-trial.md) |
| [P1 · State what must always hold](#p1-state-what-must-always-hold) | Trial |
| [P2 · Do not inherit weak tests](#p2-do-not-inherit-weak-tests) | Check whether the problem exists |
| P4 · Record one quick check | Dropped, already covered |

The prompt was Ben Holmes's article, It's time to fix your agent's
verification loop (29 December 2026), published on
[Warp's blog](https://www.warp.dev/blog/fix-your-agent-verification-loop) and
[X](https://x.com/BHolmesDev/article/2138010573598032078). It was read in full
from a saved copy of the X version. Playbook statements below were checked at
`d8134ff`. The numbering follows the first draft.

## What the article reports

Holmes works at Warp, and the article promotes its Warp Factories product.
The figures are one team's own account, without a published method.

- **Lean.** Agents copy the tests already in a codebase. On Warp's marketing
  site, the suite went from 340 tests to 122 and CI time from 102 to 17.5
  seconds. Tests were dropped for being tied to implementation or covering
  areas nobody had agreed to test. Some built on unrealistic mocks were
  rewritten in Playwright, so the total includes replacements.
- **Fast.** Lint caching cut repeat runs from over a minute to under
  2 seconds. A hybrid Oxlint and ESLint setup cut an uncached run from 74 to
  50 seconds.
- **Robust.** Property tests found 8 edge cases in his Markdown editor. A
  model checker found lost edits in his sync service. Warp also runs a QA
  agent on staging after merge, which can open a revert PR.

### Where the evidence is weak

- **Safety of pruning.** The article gives no count of defects missed or
  caught after the tests were removed. Faster CI alone does not show that
  the smaller suite is as good.
- **Amazon S3.** The article cites S3 as an example of proving a rule for
  every reachable state. The [paper it links](https://www.amazon.science/publications/using-lightweight-formal-methods-to-validate-a-key-value-storage-node-in-amazon-s3)
  does not support that. Its authors "do not aim to achieve full formal
  verification". They do report 16 issues kept out of production.
- **Lint caching.** The article omits a limit in the
  [ESLint documentation](https://eslint.org/docs/latest/use/command-line-interface#caching).
  The cache ignores dependencies between files, so type-aware and import
  rules can return stale results.
- **Model checking.** The article describes 46,826 states and lost edits
  between devices. Its [linked PR](https://github.com/bholmesdev/hubble.md/pull/402)
  says it "covers local observation only" and reports 162,987 states for that
  different model. The two counts cannot be compared, and the article's result
  remains unconfirmed.
- **`/tdd` as an audit tool.** The team used it to find weak tests. Its
  [guide](https://www.aihero.dev/skills-tdd) covers writing new tests and
  describes no audit or pruning procedure.

## What the playbook already covers

| Topic | Current position | Remaining gap |
| --- | --- | --- |
| Good new tests | [Stage 07](../v0.5/10-process/07-implementation-tdd.md#what-the-skill-enforces) requires behaviour tests at agreed seams and bans tautologies. | Nothing explicitly says what to do when nearby tests break those rules. |
| Rules that must hold | [Stage 03](../v0.5/10-process/03-spec.md#what-the-spec-must-contain) requires acceptance criteria. [Stage 08](../v0.5/10-process/08-review.md#the-adversarial-lens-inside-the-single-review-pass) asks which tests can pass while the product fails. | The spec never asks for rules that hold across all inputs or sequences. |
| Existing suite | [Stage 06](../v0.5/10-process/06-architecture.md) reviews structure. Its bundled [design reference](../v0.5/bundles/mattpocock-skills/codebase-design/DEEPENING.md#testing-strategy-replace-dont-layer) says to delete old tests of shallow modules once tests exist at the new interface. | Nothing asks for proof that the new tests protect the same behaviour. |
| Fast checks | The [verification ladder](../v0.5/00-foundations.md#4-the-verification-ladder) scales checks to risk. [Stage 10](../v0.5/10-process/10-ship-and-deploy.md) calls for focused checks while iterating and full gates on the final candidate. The [project template](../v0.5/templates/CLAUDE.md) has slots for commands. | None shown. |
| Missing tools | [Stage 00](../v0.5/10-process/prereqs-capability-profiles.md#required-capability-lanes) gives a manual route and says when to halt. | None shown. |
| QA agents | [Stage 09](../v0.5/10-process/09-qa.md) defaults to a fresh, report-only pass and can be skipped for some backend changes. Stage 10 adds preview checks and `/canary`. | No explicit QA pass on staging after merge. |

The bundled [`/to-spec` template](../v0.5/bundles/mattpocock-skills/to-spec/SKILL.md)
asks for "prior art" from similar tests. It also asks for a description of a
good test, but not whether the examples meet it. We have no evidence that this
has caused a problem.

## Proposals

### P3. Protect behaviour when tests are removed

> **Draft wording:** Before removing tests during a refactor, show that the
> behaviour they protected and any known regression cases are still covered.
> Keep the test if this is uncertain.

**The gap.** [Stage 04](../v0.5/10-process/04-breakdown.md#what-each-slice-must-satisfy)
requires a named check that a refactor preserves behaviour. For wide refactors
that check is a green suite. A suite can stay green because the test that would
have failed was deleted.

**How a useful test can look redundant.** We planted three faults, one at a
time, in an in-memory copy of the [timing collector](../bench/collect_ci_runtime.py)
and ran its [20 tests](../bench/test_collect_ci_runtime.py) on Python 3.12:

| Planted fault | Tests that caught it |
| --- | ---: |
| Check only the first group's result | 1 |
| Accept any result starting with `OK` | 3 |
| Ignore a failed group's exit code | 1 |

The only test to catch the third fault was one of three that caught the
second. Judged on the second fault alone, it would have looked redundant.

- **Where it goes.** Add it to stage 04's refactor check. Stage 06 names the
  affected tests and stage 08 verifies the evidence, using the existing
  [blast-radius procedure](../v0.5/skills/ai-playbook-blast-radius/SKILL.md)
  where useful. Leave the bundled skill unedited.
- **Behaviour, not tests.** Tests of internals can go when those internals go.
  Planting faults is optional, for cases where protection is unclear.
- **Pruning outside a refactor.** Use a separate PR with human approval. Keep it
  out of stage 06's cadence, where an overdue review can block a merge.
- **Main risk.** Agents may keep too many tests. We also have no recorded case
  of this causing a defect. The argument rests on a plausible failure.
- **Trial.** Compare real replacement decisions with and without the wording.
  Count lost regression coverage and tests kept unnecessarily.

### P1. State what must always hold

> **Draft wording:** Where retries, concurrent operations or state changes
> could break an agreed requirement, state what must remain true and how it
> will be checked. Return unsettled requirements to alignment.

- **Example.** From the article, syncing never silently overwrites an edit the
  user has not seen.
- **Where it goes.** Stage 03's own checks before a spec is accepted. The
  default route uses the bundled `/to-spec` template, which would not include
  a line added to the stage's reference list.
- **Checks.** Use a property test where inputs vary widely. Consider a model
  checker only for critical concurrent work. Either checks only the rules
  given, and a separate model can drift from the code.
- **Main risk.** Agents may invent requirements to satisfy the wording.
- **Trial.** Give fresh reviewers the original alignment and spec, with and
  without the clause, run through the default route. Hide known later defects.
  Count defects exposed, invented requirements and needless escalations.
- **Materials.** Agents do not normally read [the archive](../v0.5/30-document-lifecycle.md#what-claudemd-instructs-about-archive).
  Have the owner select cases, then prepare [isolated packets](../bench/review-cases/README.md#prepare-one-exercise).

### P2. Do not inherit weak tests

The rule would be to follow nearby tests for style but not for quality. Most of
it exists already. Stage 07 sets the quality rules and stage 00 covers missing
tools. The only new part is saying that undocumented nearby tests do not
override those rules. Documented project rules still would.

- **First step.** Check for the problem before writing a cure. Give fresh
  agents a small task in one repository full of weak tests and one with good
  tests, using the current playbook. If they do not copy the weak tests, drop P2.
- **If they do.** Compare runs with and without the clause. Grade blind on
  planted faults caught and tests that survive a harmless refactor. Reject on
  a tie.

### Optional or excluded

- **Staging QA after merge.** Consider only for projects with an isolated
  staging environment. An agent may propose a revert, and a human merges it.
  The article gives no outcome data for its QA agent.
- **Named tools.** Vitest, Oxlint and Biome can be examples. The playbook
  serves many stacks.
- **New languages.** Holmes also considers migration to Bend or Rattle premature.

## The case against doing any of this

- **It must earn its place.** Our [promotion criteria](../v0.5/40-self-improvement.md#promotion-criteria)
  ask an addition to reduce load, prevent a realistic failure or make a rule
  enforceable. P3 has a case on the second. P1 and P2 have not shown one. No
  proposal comes from three projects or a real incident.
- **Prose is our last resort.** The [evaluation decisions](2026-12-20-playbook-evaluation-plan.md#engineering-decisions-for-the-pilot)
  prefer removing the cause, enforcing with tools, then reusing a step. P3
  reuses a step. P1 and P2 are mostly prose.
- **The source is narrow.** Results from a marketing site may not carry over
  to systems where failure costs more.

## Next steps

1. Decide whether to take P3 to stage 01 as a small change on its own.
2. Run the P2 check. It is cheap and may remove the proposal.
3. Leave P1 until suitable past cases are found.

[Lite mode](../v0.5/70-lite-mode.md#what-lite-mode-drops) drops stages 03, 04 and
06, so P1 and P3 add nothing to small projects. Any adopted idea needs a
local definition and a note of its source. Recheck the bundled skills if the
upstream review due on 13 January 2027 changes them.

## What the critiques changed

Two reviewers on different models each took the evidence lens, then the fit
lens, on 30 December. The fit reviews continued the same sessions, so they were
not fresh readings. Nobody has used a separate simplicity lens.

| Proposal | Evidence | Fit |
| --- | --- | --- |
| P1 | Trial, trial | Change, change |
| P2 | Trial, trial | Change, trial |
| P3 | Change, change | Change, change |
| P4 | Reject, reject | Reject, keep dropped |

- **Corrected after the evidence reviews.** The first draft compared two
  unrelated model-checking results, treated 340 to 122 as pure deletion, missed
  the bundled deletion advice and quoted noisy timings without their limits.
- **Corrected after the fit reviews.** P3 moved from auditing whole suites to
  protecting behaviour. P1 moved to a place the default route reaches and now
  returns open requirements to alignment. P2 lost its duplicate parts.
- **Where they disagreed.** One reviewer called P2's missing-tool sentence its
  only new part. The other showed stage 00 already covers it, which we confirmed.
- **Not accepted.** One review said planting faults conflicts with the
  evaluation plan. The [plan](2026-12-20-playbook-evaluation-plan.md#engineering-decisions-for-the-pilot)
  allows it when there is a specific reason to doubt a test. It also cited
  stage 08's rule on documented standards against P2. That rule covers
  documented standards, and nearby tests are not one.
