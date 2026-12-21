# CI skip coverage · 21 December 2026

## S1 · Reject skipped results anywhere in either parallel job

AFK, no blockers. The maintainer approved proceeding with the single
[Phase 1 test change](spec.md). Exercise the public collector using the
existing parallel log pair. Keep the valid control and identify each
skipped group by job and position. No changes to the collector or workflow.

Verify all 56 rejections and the intact pair. In a disposable copy checking
only the first group, require exactly 40 later edition and 14 later delivery
failures. Run the benchmark suite and record evidence here.

## Verification

Run `python3.12 -m unittest discover -s bench -p test_collect_ci_runtime.py`
at the repository root. For the negative control follow the
[disposable copy procedure](../../analysis/2026-12-20-software-factories.md#one-experiment-with-existing-evidence)
using base `10b04d8`, then copy only the updated test module into that copy.

| Collector | Result |
| --- | --- |
| First group only, original suite | All 19 tests passed despite the fault |
| First group only, new suite | Exactly 54 missing rejections, edition positions 2–41 and delivery positions 2–15 |
| Unchanged, new suite | All 20 tests passed, including all 56 skip positions and the intact 1,153-execution control |

The production collector and logs are unchanged. These local checks add
no observations to the hosted timing ledger.

Independent review reproduced the three results in a separate archive.
The standards and specification reviews each reported zero findings.
