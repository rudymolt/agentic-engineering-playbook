# CI performance and verification coverage · 14–15 December 2026

We shipped one maintainer feature in two stacked branches. The published
tree at `1632c48` matches both reviewed trees. All 1,586 tests passed on
main without skips. This closeout covers the public repository. Release
consumers remain pinned to their chosen tags.

## 1. What worked

[Offline configuration](../../bench/test-runtime/CONFIGURATION-PERFORMANCE.md)
resolved the same request in 164 ms instead of 214 ms by median with warm
bytecode. Defaults now scan once across five jobs and rescan on the next
operation. The CLI test reaches read, reply and resolve in fresh processes.

Providing Python 3.9 and zsh restored three previously skipped checks. The
compatibility setup took 12 seconds in the final review run. The primary
interpreter remained on Python 3.12.

## 2. What didn't

Moving the role tests earlier shortened the gap between the final two
files. The [controlled comparison](../../bench/test-runtime/CONTROLLED-RESULTS.md)
saved only 1.8 seconds by median across paired runs. We kept the existing
schedule. Removing 1,102 Git configuration calls preserved all 549 fault
cases but the median time for the two matrices rose 9.1%. We cannot
attribute that change to the fixture edit.

The follow-up merged into its parent branch first. A merged status on
the child left both batches outside main. We caught that before archive
by checking the base, merge commit and published files.

## 3. What we learned

The [profiles](../../bench/test-runtime/VERIFICATION-FOLLOWUP.md) point to
successful setup calls, fresh CLI processes and growing Git history.
In the final quarter of the paired clone check, the fixed copy took
22 ms and the growing remote took 63 ms by median. Preserve independent
reloads and the required history in any future experiment.

## 4. Cadence review

Keep the existing weekly retro and monthly maintenance review. The
maintainer index has no dismissal log. Recheck the compatibility tools
when runner images, architecture or supported setup versions change.

## 5. Learning coverage and observational evaluation

We checked Git history, review heads, both independent verification
reports, hosted logs and the [maintainer index](../STATUS.md). The local
learning about Python discovery prompted an independent count against
the logged modules. We sampled defaults discovery and recovery clones.
The former shares work inside one lookup. The latter sets identity during
clone while preserving the published commit check.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 14–15 Dec 2026 | 1 feature, 2 branches | 0/1 features | 25h 17m / 25h 17m | 2 | 0 |

Use feature granularity because the branches shipped together. Elapsed
time starts at the first scheduler edit (`a3f1a4e`) and ends at the main
merge. No passed feature needed a corrective change. The independent
review suggestion to exercise CLI actions expanded coverage. It found
no medium-or-higher defect. The earlier failed timing controls preceded
the verification gates.

## 6. Promotion candidates

Promote the timing reminder to [AGENTS.md](../../AGENTS.md), which the
Claude instructions also reference. Keep the measurement details in
the [collection guide](../../bench/test-runtime/COLLECTING.md).
The existing checkpoint policy still applies. No new architecture
decision, vocabulary or general playbook rule is needed.

## 7. Field report

The [field report](../../analysis/field-reports/2026-12-15-ci-verification.md)
records the failed controls, missing compatibility tools and merge checks.

## 7b. Decisions and follow-ups

- At the next two qualifying feature closeouts, maintainers should add
  the final review wait and test counts to the [timing ledger](../../bench/test-runtime/REVIEW-LEDGER.md).
- After three comparable features, review the median, range and which
  job finished last. Defer a target if the proposed gain is smaller than
  the variation.
- Before archiving a stack, verify the final target and compare the
  merged tree with the reviewed files. Investigate any differences.

## 8. State updates applied

- [x] Recorded shipment, doc-close and retro in the maintainer index.
- [x] Reviewed cadence and kept current thresholds.
- [x] Updated the [changelog](../../v0.5/CHANGELOG.md) and agent instructions.
- [x] Checked learning coverage and recorded one feature observation.
- [x] Indexed the field report and retained the benchmark plans with their results.
