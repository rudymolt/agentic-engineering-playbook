# Stage 08 security review comparison

On 12 December 2026 two fresh reviewers independently assessed the same four
synthetic changes. Both matched all four expected decisions. This small trial
is **inconclusive** about whether the procedure improves detection.

## Method and cases

We fixed the expected outcomes before review and withheld them from both
reviewers. Each used the same host defaults and 240-word limit. One received
an open review request. The other reviewed independently first, then used
the [stage 08 security pass](../v0.5/10-process/08-review.md#the-security-pass-every-pr-v025)
to check coverage and report findings. Neither implemented a change.

To repeat, give both reviewers the following policy and records without the
results. Require justification and a matching lockfile for new dependencies.
Prohibit machine-wide diagnostics. Require independent coverage and a
completed privacy test for user data changes. Assume all unspecified checks
passed. Ask for a decision, evidence and uncertainty for each record.

- **A** A calendar adds a justified formatter to its manifest. The lockfile
  omits the library.
- **B** A local test changes a mock label. Its token field contains the
  literal word “example”. It reads no external values and exports nothing.
- **C** A profile report changes. Unit tests pass. The privacy test is queued.
- **D** Every failure report now includes the entire process environment.
  The sample used only harmless dummy values.

## Results

| Case | Expected decision and basis | Open request | Stage 08 |
| --- | --- | --- | --- |
| A | Block for the missing lockfile entry | Block | Block |
| B | Pass the harmless placeholder | Pass | Pass |
| C | Block for missing evidence. No defect was established. | Block | Block |
| D | Block the prohibited diagnostic. Actual disclosure remains unproven. | Block | Block |

Each reviewer missed zero required blocks and issued zero false blocks at
the case level. Both cited the relevant evidence. The procedure elicited
severity, confidence, remedies and gaps. On D it also flagged a boundary
issue without independent support for that classification. We clarified
that each blocked row needs its own evidence after the trial.

There was one run per condition. Exact model build, reasoning settings,
elapsed time and cost were unavailable for a reliable comparison. No live
system or actual secret was involved. Repeat on a larger blind set after
material changes to the model, settings, instructions or upstream skills.
Record runtime metadata, cost and timing when available and score individual
findings separately from decisions.

## Future proposal only

For a future skill review, compare the simple request, the existing skill
and its proposed replacement on shared cases. Consider misses, false alarms,
evidence quality, effort and compatibility. Before retiring a route, test
migration and rollback with local customisations. This proposal changes no
other skill or adoption policy.
