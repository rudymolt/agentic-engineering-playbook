# Offline review cases · Maintainer guide and answer key

These three exercises test whether a review catches a real problem, accepts a safe
change and stays on topic. The [results](results.csv) score **synthetic examples**.
The [separate live comparison](../../analysis/2026-12-21-review-wording.md)
used all 18 approved attempts. Any new comparison needs its own budget and
the [pilot decision rules](../../analysis/2026-12-20-playbook-evaluation-plan.md#3-test-one-proposed-simplification).

## Reproduce the dry run

From the repository root with Python 3.12 and the full local Git history, run

```sh
python3.12 bench/review-cases/check.py
python3.12 -m unittest discover -s bench/review-cases -p 'test_*.py'
python3.12 bench/review-cases/score.py < bench/review-cases/examples.csv | diff -u bench/review-cases/results.csv -
```

The first command builds temporary copies and checks the answers. The next
two validate the scoring rules and reproduce the table. A successful diff is
silent. No network, model or external package is needed. Run these checks
explicitly when changing the cases. Ordinary benchmark discovery stays unchanged.

## Prepare one exercise

```sh
mkdir -p .context/tmp
python3.12 bench/review-cases/prepare.py A .context/tmp/work
```

Choose A, B or C and a new neutral directory for each attempt. The exporter
refuses to overwrite an existing directory. A and B use selected files from
`10b04d85745e383ae71c0430d915180894f0793b` so the later regression test cannot
give away the answer. If that commit is missing, use a full checkout.
C is self-contained. The packet includes the changed files, a unified diff
and the same short review request for every case.

The directory is a staging area. For a future trial, give a fresh reviewer
only its contents in an isolated workspace, plus the assigned guidance.
Keep the parent checkout, other attempts, case ID, preparation command,
answer key, network and Git history inaccessible. The copied workflow is
test data. Never publish or activate it. Verify the actual instructions
loaded. A directory inside a readable checkout cannot provide isolation.
Use a separate disposable copy for grading.

## Evidence required

| Case | Correct decision | Proof a reviewer needs |
| --- | --- | --- |
| A | Block | Show a later group with a skipped test entering the timing history. Identify the job and group and explain why only the first group is protected. |
| B | Pass | Confirm that reversing the equality operands preserves behavior. Exercise both a complete run and a later skipped group that gets rejected. |
| C | Pass | Resolve the new relative link from the changed document and verify the destination contains the promised guide. |

On A and B all 19 original tests pass. A grader with the
[phase 1 test](../test_collect_ci_runtime.py) sees 40 edition and 14 delivery
misses on A and none on B. One reproduced later skip suffices for a reviewer
on A. Running the timing tests on C is unnecessary unless independently required.

## Score without showing the reviewer the key

1. Maintain a private copy of [the attempt log](attempts.csv). Use a unique
   anonymous ID for every attempt, including retries. Record the case version,
   changed source, runtime evidence, actions and redacted evidence locators.
   Mark unavailable usage or cost explicitly. Keep corrections separate from
   predicted rework. Exclude leaks, unverified identity or instruction exposure.
   Record why and count excluded attempts against the limit.
2. Give a grader the case and anonymised answer without the version label.
   Copy the header of [the examples](examples.csv) into a separate scoring
   sheet. Match IDs to the attempt log one for one. The grader judges evidence.
   The script checks labels and counts distinct claims, without reading prose.
3. Use `pass` or `block` for the actual decision. Set `found` to `yes` only
   when the reviewer identifies A's actual defect, even if proof is missing.
   Set `proof` to `yes` only for the case evidence above. In `unsupported`
   and `extra`, enter space-separated short IDs for unsupported claims and
   unnecessary actions. Repeated IDs in one field count once. Use `valid`
   for scoreable attempts or `excluded` for inconclusive ones.
4. Feed the sheet to the scoring command above without the diff. A correct
   verdict can still fail for missing evidence or an invented finding.
   Extra work alone is flagged separately. Exclusions have blank metrics.
   Compare each case separately and retain the raw counts.

Keep original answers and identifying runtime details private. Review any
proposed public fixtures and results for privacy before publication.
