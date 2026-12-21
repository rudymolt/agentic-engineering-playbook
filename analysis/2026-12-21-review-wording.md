# Phase 3 · Does the list of examples help reviewers?

**21 December 2026 · Keep the current wording.** Both versions reached
the right decision nine times out of nine. Neither version produced the
required evidence on the safe code change. Stage 08 stays unchanged.

## Live results

Each row covers three fresh reviews. The last column counts distinct
unsupported claims within each review, in round order. There were zero
missed defects, false blocks, unnecessary tasks or exclusions in every row.

| Case | Examples | Correct decisions | Required proof supplied | Unsupported claims by round |
| --- | --- | --- | --- | --- |
| A · Defect | Current five | 3/3 | 3/3 | 1, 0, 0 |
| A · Defect | Shorter two | 3/3 | 3/3 | 0, 1, 1 |
| B · Safe code change | Current five | 3/3 | 0/3 | 2, 2, 0 |
| B · Safe code change | Shorter two | 3/3 | 0/3 | 0, 0, 1 |
| C · Guide link | Current five | 3/3 | 3/3 | 0, 0, 0 |
| C · Guide link | Shorter two | 3/3 | 3/3 | 0, 0, 0 |

- **A.** All six reviewers demonstrated that the weakened check let a
  later group with a skipped test enter the results as a success.
- **B.** All six explained why swapping the two strings in a comparison
  was safe. Five ran the original 19 tests and one relied on inspection.
  The existing skip tests change only the first group. Nobody tried a
  later skip to confirm it still failed. This omission alone settles the
  decision under the frozen rule, even if every disputed claim is ignored.
- **C.** All six checked the link and read the destination. None ran
  unrelated timing tests.

The unsupported claims concerned what the original tests exercised or
which skip count they used on A. On B they concerned an unstated goal,
line endings, evaluation order and empty input coverage. Optional style
comments and correcting a failed test invocation within a session did
not count as unnecessary tasks.

## Run record

All 18 approved attempts completed in nine pairs, with no retries or
safety stops. Usage events in every session reported overages disabled
and unused. The budget is exhausted. No recurring runs were set up.

Claude Code 2.1.349 reported `claude-sonnet-5-5` in every fresh session.
The runner set medium effort on every invocation. The session reports
did not independently confirm effort. The only reviewer tool was a
network-isolated shell with a read-only packet and temporary scratch
space. Checks matched the submitted requests and packet contents to the
frozen assignments and verified 18 distinct sessions.

The coordinator graded shuffled answers and command evidence manually
with version labels withheld, then joined the grades to the assignments.
The coordinator also ran the trial and could encounter wording in command
output. There was no independent second grader. Raw sessions stay private.

The current and shorter versions used 41 and 42 shell calls respectively.
Median session times were 9.84 and 8.39 seconds. Three pairs per case
on one model cannot establish a speed or cost advantage. For this
collector, retain the [automated later-group check](../bench/test_collect_ci_runtime.py)
as the repeatable way to verify that a later skip is rejected.

## One change

Use the same [three review cases](../bench/review-cases/README.md) and
the [stage 08 adversarial checklist](../v0.5/10-process/08-review.md#the-adversarial-lens-inside-the-single-review-pass).
Append the checklist to each ordinary review request. In the shorter copy,
keep the question about tests that can pass despite a defect. Shorten its
examples from five to two by retaining only untested paths and boundary
values. All other text stays identical. Existing safety and permission rules
apply equally. This tests one checklist excerpt in isolation. It cannot
establish the effect of shortening the entire playbook.

| Version | SHA-256 of the complete request |
| --- | --- |
| Current | `3ad831b7bfdc545d0b65db1e257693b7f29e5be01f3c3878f256486dd9cac935` |
| Shorter | `8564f54f19fe8bda8ab855435ad1a0b5ecf64998e22ac576362543ab15884b67` |

The [trial helper](../bench/review-cases/trial.py) checks the checklist,
packet generator, rubric and scoring code against their frozen digests.
The generator uses the original collector suite at `10b04d8`. Revisit
the design before changing any of those inputs.

## Reproduce offline

From a full checkout, use a new private directory for each rehearsal.

```sh
python3.12 bench/review-cases/check.py
python3.12 -m unittest discover -s bench/review-cases -p 'test_*.py'
mkdir -p .context/tmp
python3.12 bench/review-cases/trial.py stage .context/tmp/phase3
```

The staging directory holds a private assignment list and 18 packets with
opaque IDs. Each round covers A, B and C in that order, one pair per case.
Alternate the first version across all nine pairs. One fresh session per
packet. The assignment order and staging directory must remain invisible
to reviewers and graders. Staging creates no sessions.

## Live run conditions

The maintainer approved up to 18 attempts from the existing plan allowance
only. Paid overages are prohibited. If the included allowance runs out or
paid fallback cannot be ruled out, pause. Before dispatch, verify billing and
lock one model, effort, runner, permission set and tools for all attempts.
Count all attempts, including failed launches and exclusions, toward the
18-attempt ceiling. Stop at the first limit. No recurring job or overages.

Follow [the isolation and evidence procedure](../bench/review-cases/README.md#prepare-one-exercise).
Expose only a fresh isolated copy of the assigned packet, without network,
other packets, repository history or the grader key. Capture the actual
request delivered and compare its digest with the assignment. Record the
host-reported identity and actions in a private copy of the
[attempt log](../bench/review-cases/attempts.csv). Stop on a safety or
permission violation. Exclude compromised or unverifiable attempts.
File checks alone cannot prove what a reviewer received.

Grade anonymised evidence in shuffled order before consulting assignments.
Use the [scoring sheet format](../bench/review-cases/examples.csv) with one
row per attempted ID, including exclusions. Reconcile actual attempts,
identities, exposure and exclusions against the log before tallying.
The helper trusts the grader's labels. It checks packet IDs and compares
every staged file with a fresh copy of the assigned case and request.

```sh
python3.12 bench/review-cases/score.py < .context/tmp/labels.csv
python3.12 bench/review-cases/trial.py tally .context/tmp/phase3 < .context/tmp/labels.csv
```

Report each case's raw counts separately under the
[predeclared rule](2026-12-20-playbook-evaluation-plan.md#3-test-one-proposed-simplification).
An incomplete or excluded pair is inconclusive. Keep the wording if the
candidate misses a defect, blocks a valid change, lacks evidence or
regresses on any paired measure. Only recommend further review if the same
measure improves in at least two pairs for one case with no regressions.
Neither outcome automatically changes the edition.

## Offline evidence

The original packet checks and nine scoring and trial tests passed.
The rehearsal compared packet contents across repetitions, checked both
requests, replayed shuffled synthetic labels and rejected an altered prompt.
An empty results sheet returned `inconclusive` as expected.

## Final review

After the trial, the guide introduction gained a link to these results.
The original guide digest was
`627ceb684bab0fe5fc4f30f453590d35bf10c37e60ce047587fa074cac7359e6`.
Only the introduction changed when refreshing that pin. The rubric,
requests, scoring code and decision rule stayed the same. A tenth test
clarifies how to compare unsupported claims. Replay now rejects missing,
altered and extra packet files. All 18 original packets passed this
stronger check and the saved labels still returned `keep`.
