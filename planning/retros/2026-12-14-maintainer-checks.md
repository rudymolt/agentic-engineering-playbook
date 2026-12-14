# Maintainer checks and security review · 12–14 December 2026

One maintenance feature shipped in two merges. The reviewed trees matched
the published source at `7685153` and `e4c6fff`. Both required CI jobs passed
on each merge. This closeout covers the public repository. Each adopting
project must still verify its own settings, command resolution and QA target.

## 1. What worked

The glossary retained all 24 terms. Documentation checks now cover anchors
and stage references. The [security review comparison](../../analysis/2026-12-12-security-review.md)
exercised the manual route with and without an external skill. Both reviewers
matched the four expected decisions. Four cases cannot establish general
effectiveness.

Cloud QA now requires project-specific proof of the isolated target.
Interruption tests exercised service cleanup in disposable fixtures. No live
project was changed. The [project guard](../../v0.5/delivery/README.md#project-guard-protocol)
requires fresh admission in each adopting project.

## 2. What didn't

Upstream uninstall deleted edited generated files in disposable homes.
The [managed migration](../../analysis/2026-12-14-gstack-migration.md) instead
uses the installation journals. All 197 individual conflict checks preserved
the edits. Rollback restored all 918 original files byte for byte.

## 3. What we learned

Sampling discovery and upgrade recovery highlighted two different needs.
Sharing one scan per root reduced directory scans from 66 to three in the
populated fixture. Rechecking before writes still matters because an edit
after preview changes what can safely be replaced.

## 4. Cadence review

Keep the monthly upstream review. Repeat compatibility and recovery checks
when the pin changes. The next scheduled comparison is due 13 January 2027.
The [timing review](../../bench/test-runtime/DELIVERY-REVIEW.md) records the
original goals and their limits. No new deadline or runner change was adopted.

## 5. Learning coverage and observational evaluation

We sampled skill discovery and upgrade recovery. The configuration tests
and the [migration record](../../analysis/2026-12-14-gstack-migration.md)
explain why scans can be shared within a read and why writes need fresh
checks. No project learning log is tracked in this maintainer checkout.
Coverage of private learning entries is unavailable.

Git and CI record two merges for one feature. The times below use each
branch's first implementation commit through merge, rounded to minutes.
The first branch combined multiple slices. Per-slice rework and independent
verdict counts cannot be reconstructed consistently across both branches.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 12–14 Dec 2026 | 2 branches, slice count unavailable | unavailable, combined slices | 4h 03m / 7h 51m | unavailable, incomplete history | unavailable, incomplete history |

## 6. Promotion candidates

The upgrade procedure now covers recovery with the prior release and runtime.
The glossary and existing decision records cover the durable terms and
performance policy. No new architecture decision was needed.

## 7. Field report

The [field report](../../analysis/field-reports/2026-12-14-maintainer-checks.md)
records the uninstall failure and verification friction.

## 7b. Decisions and follow-ups

Before any further optimisation, maintainers should compare matched full
runs and preserve every recovery assertion. The two-test macOS result is
a reason to investigate. It gives no basis for changing the default Git
installation. Project owners should verify the Cloud guard before live use.

## 8. State updates applied

- [x] Recorded the feature and retro in the [maintainer index](../STATUS.md).
- [x] Archived the plan, checked the cadence and retained existing thresholds.
- [x] Updated the [changelog](../../v0.5/CHANGELOG.md) and release pointers.
- [x] Documented the observational limits and indexed the field report.
