# CI timing experiment · 14 December 2026

## Decision to make

Can maintainers shorten the wait for both required checks by about 10% without
changing what they prove? The [delivery review](../bench/test-runtime/DELIVERY-REVIEW.md)
found that edition finished last. Six December workflows took 340–467 seconds
from creation to the last required result (median 431.5 s). Four skipped delivery
tests. Treat 390 s as an illustration, not a deadline or a full-suite baseline.

## Method agreed before measuring

1. Use the v0.5.10 release as control A. Trigger Playbook CI manually so both
   suites run. Record GitHub creation, job starts and finishes, edition and
   benchmark command times, test counts, runner facts and revision. Keep local
   timings and the normal feature history separate.
2. In B, move the role configuration tests from position 42 to fourth in the
   three-worker queue. Keep the existing first three and remaining order.
3. In C, also overlap the separate benchmark suite with edition on the same
   runner. Preserve separate output and propagate either failure. Leave delivery,
   release verification, test selection and the two required jobs intact.
4. Compare three rounds of A, B and C on the same runner image, CPU count,
   Python, Git, workers and test inventory. Rotate launch order across rounds.
   Use adjacent dispatches. Report all attempts, skips and mismatches. Exclude
   incomplete or incompatible runs from the comparison and explain why.
   If hosted execution is unavailable, label offline replay or local evidence
   explicitly and leave the hosted target open.

Measure seconds from workflow creation to the later required job completion.
Show start delays separately. Report median, range and within-round changes.
Look for at least a 10% median reduction against A and improvement in at least
two rounds. Check edition time and delivery variation before attributing a gain.
Three rounds are exploratory. Keep the simpler schedule if overlap adds no
reliable benefit. No hard gate, release, runner upgrade or delivery rewrite.

Before adoption, check failure propagation, log collection, public content,
generated files and test inventory. Recheck the schedule after major suite,
runner or Python changes. Revert the experiment if it loses evidence or coverage.
