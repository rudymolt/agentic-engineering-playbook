# Protect behaviour when tests are removed · Slices

From the [approved spec](spec.md). Build one at a time. Each slice gets an
independent review in a fresh context.

## 1. Prepare the trial offline (AFK, no blockers)

A maintainer can build and score all 12 review packets without launching a
reviewer.

- [x] Both cases build from the pinned code with the same change note.
- [x] All remaining tests pass in both packets.
- [x] Planted faults show three losses in the unsafe case and none in the harmless one.
- [x] Packets and assignments shown to reviewers do not reveal the case, version or answer.
- [x] Scoring gives the right result for a win, a tie, a false block and missing runs.
- [x] The exact rule, decision rule and answer key are fixed before any run.
- [x] The December trial's checks still pass and its files are unchanged.

**Verify with** offline tests through the packet builder and scorer commands.

## 2. Run the trial (HITL, after slice 1)

The owner gets an adopt or reject answer with the evidence behind it.

- [x] The owner approves the grading rules, model, settings and use of the plan allowance.
- [x] Paid overages are ruled out and reviewer isolation is checked before launch.
- [x] No more than 12 review sessions run, including failed launches.
- [x] Answers are graded with the version hidden, then scored by the fixed rule.
- [x] The result and its limits are published in `analysis/` without private data.

**Result:** `reject`. Both versions caught the unsafe removal in all three runs
and never blocked the harmless one. See the [published result](../../analysis/2026-12-31-test-removal-trial.md).

**Verify with** a fresh check of the run count, packets, grading and decision.

## 3. Add the rule (HITL, after slice 2, only if it wins)

**Not built.** The rule did not win.

A reviewer following the playbook applies the trialled rule.

- [ ] The owner confirms adoption after seeing the result.
- [ ] Stage 08 holds the exact trialled text. Stage 04 and lite mode point to it.
- [ ] The source and our synthesis are noted, with a *Why* line in the changelog.
- [ ] The manifest is current and the full verifier passes on the final candidate.

**Verify with** a stage 08 review and both required CI jobs.

If the rule does not win, close the feature with the published result and leave
the edition unchanged.
