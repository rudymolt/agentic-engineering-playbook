# Maintainer checks and security review · December 2026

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

A stale dashboard test expected 34 Claude skills after the security skill
retired. Checking the 33 remaining Claude skills and 32 Codex skills against
the actual source exposed the count mismatch. The test now matches the
selected inventory. The release lane was corrected during independent review.

## Verdict

Keep the [two-host upgrade drill](../2026-12-14-gstack-migration.md)
and the explicit ownership check. No autonomy threshold changes follow from
this evidence. No budget or escalation event is attributed to this work.
