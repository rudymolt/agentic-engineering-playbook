# Test removal rule · 1 January 2027

The [retrospective](../../planning/retros/2027-01-01-test-removal-rule.md) covers the
V0.5 maintainer repository at `77ab4f7`. No installed consumer release was involved.

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 31 Dec 2026 – 1 Jan 2027 | 2 on 1 branch | 0/2 | 23h 11m 32s / 23h 11m 32s | 4 | 2 |

## Proof events

Two independent reviews caught problems in the grading rules before the trial ran.
Self-review had missed both.

- **Mixed answers.** An answer naming one real loss and one false one fitted two
  labels. In a made-up example, changing that label turned `adopt` into `reject`.
- **A third real loss.** Accepting zero workers takes two edits to expose. A grader
  trying only one would have marked a correct answer wrong.

The trial stayed within its approved sessions, with no retries or paid usage. No
budget stop, acceptance refusal or structured escalation occurred.

## Verification friction

The full verifier fails on the maintainer's Linux runner at
`test_failed_setup_apply_restores_hook_and_prior_adoption`, but passes in hosted CI.

- **Cause.** The runner's account is not root but holds root's file permissions. The
  test asks whether a read-only file is writable, is told no, and keeps those
  permissions. The write then succeeds, so the failure it expects never happens.
  With the file-access permissions removed, the test passes.
- **Effect.** The verifier stops at the first failed step, so the later checks had to
  be run by hand.
- **Possible fix.** Have the test try a real write instead of asking. It has not
  been changed. The [December report](2026-12-21-playbook-evaluation.md#verification-friction)
  described the same permissions problem.

## Verdict

Keep the current stage 08 checklist. Review the grading rules independently before
any future comparison.
