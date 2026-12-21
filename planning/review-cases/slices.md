# Offline review cases · Work order

1. **Prepare (AFK, no blockers).** Export isolated cases and check the
   [spec](spec.md) against the original tests and phase 1 control.
2. **Score (AFK, after preparation).** Reproduce the four planned examples,
   valid controls and exclusions. Document evidence requirements and a blank
   run record. Stop before any live trial.

## Offline evidence

Both slices are implemented. Follow the [maintainer guide](../../bench/review-cases/README.md)
to reproduce the checks. Both collector packets passed the original 19
tests. The grader observed 54 missing rejections on A and none on B.
The documentation link in C resolves. Four scoring tests passed, including
exact replay of nine labelled examples. No live review data was collected.
