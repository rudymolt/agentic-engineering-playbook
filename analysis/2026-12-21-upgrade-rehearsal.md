# Upgrade rehearsal · 21 December 2026

**Scope.** Python 3.12 on Linux, working tree based on `10b04d8`.
The [offline procedure](../bench/review-cases/UPGRADES.md) used the
bundled Matt v1.3.2 material and an isolated candidate with one synthetic
edit to the TDD reference. The custom specification job used fixture
evidence and was never launched.

**Evidence.** Both upgrade cases passed. To repeat the negative control
in a disposable copy of the rehearsal, replace the project configuration
with an empty JSON object immediately after installing the update and
before checking the choice. The installer still reported success and
the saved-byte assertion failed. The real provisioner preserved the choice.

| Additional offline checks | Passed |
| --- | ---: |
| Upgrade adoption and retained project customization | 2 |
| Embedded reviewer contracts and gstack activation | 37 |
| Verification harness and map maintenance | 35 |
| Saved job selection and role availability | 2 |

**Recovery.** Preview left files unchanged. Only TDD updated. Replay
reported no changes and preserved file contents. Recovery restored the
managed skill bytes and the custom job still resolved. In the edited
project preview exited successfully but reported a conflict. Installation
refused with exit 2 and the project retained the edit.

**Decision.** Use the rehearsal in maintainer reviews. Retain current
pins and the existing review date. No live release, runtime, model or
host upgrade was attempted. For an actual candidate repeat the affected
checks on both versions, verify host selection and restore the prior runtime
before recommending adoption. Phase 3 remains outside this rehearsal.
