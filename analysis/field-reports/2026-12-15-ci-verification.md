# CI verification · 14–15 December 2026

The [feature retrospective](../../planning/retros/2026-12-15-ci-verification.md)
covers the public maintainer repository after v0.5.10. Time and rework
use one feature because both branches reached main together.

## Observational baseline

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 14–15 Dec 2026 | 1 feature, 2 branches | 0/1 features | 25h 17m / 25h 17m | 2 | 0 |

## Proof events and friction

Three [control runs](../../bench/test-runtime/CI-TIMING.md) failed on a
clean release tag. Real release evidence reached fixtures expecting an
untagged checkout. Explicit fixture inputs fixed the failures while
keeping production detection intact. These were test failures during
investigation. Neither independent verification found a medium-or-higher
defect. No budget stop, acceptance refusal or structured escalation was
recorded.

Early hosted runs passed with three setup skips. Provisioning the two
missing tools allowed the strict collector to accept the complete run.
The [ledger](../../bench/test-runtime/REVIEW-LEDGER.md) counts the final
parent review once. The child and main push had identical files.

A child merge and a clean working tree were insufficient to confirm
publication. Checking the destination exposed the still-open parent.
The initial archive recommendation also overlooked the feature retro.

## Verdict

Check the published tree and closeout record before archive. Collect
timings from normal feature runs. Keep coverage intact while testing
whether a proposed optimisation reduces the wait for both required jobs.
