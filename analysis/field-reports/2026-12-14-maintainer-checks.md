# Maintainer checks and security review · December 2026

This report covers the public V0.5.0 maintainer repository from 12 to
14 December. The starting release was v0.5.9. This checkout has no
installed consumer release.

## Observational baseline

| Period | Slices shipped | Rework rate | Time-to-merge (med/max) | Verifier passes | Catches |
| --- | --- | --- | --- | --- | --- |
| 12–14 Dec 2026 | 2 branches, slice count unavailable | unavailable, combined slices | 4h 03m / 7h 51m | unavailable, incomplete history | unavailable, incomplete history |

The [retrospective](../../planning/retros/2026-12-14-maintainer-checks.md)
explains the branch-level measurements.

## Proof events and friction

A clean removal test would have missed the failure. Adding a comment to a
generated skill or its metadata exposed data loss in the upstream uninstaller.
The managed path rejected edited copies on either host and recovered the
original inventories after removal of the synthetic edits. Independent
review confirmed that the raw uninstaller remains manually accessible.
A user who runs it directly can still lose edits.

On 14 December the full verifier caught a stale dashboard expectation of
34 Claude skills. The registry selected 33 after the security skill retired.
The corrected test passed. Independent review separately identified a
low-severity changelog classification error. The manifest and Markdown
checks passed after correction. Neither observation qualifies as an
independent medium-or-higher defect catch.

## Verdict

Keep the [two-host upgrade drill](../2026-12-14-gstack-migration.md)
and the explicit ownership check. No autonomy threshold changes follow from
this evidence. The available records show no run-level budget stop, refusal to start
implementation for missing acceptance criteria, or structured escalation.
The earlier decision to hold an upgrade followed an executed uninstall
test, after implementation had already started.
