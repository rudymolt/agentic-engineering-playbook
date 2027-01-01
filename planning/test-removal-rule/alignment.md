# Protect behaviour when tests are removed · Alignment

Confirmed by the maintainer on 31 December 2026. The planning model and this
manual route were confirmed in the same chat. The research and four critiques
are in PR #79.

**Goal.** An agent cannot remove a useful test without the reviewer noticing.

**Why now.** A bundled skill tells agents to delete old tests once tests exist
at a new interface. It asks for no proof that the same behaviour is covered.
Stage 04 accepts a green suite as proof for wide refactors, and a suite can stay
green because the test that would have failed is gone. No incident is recorded.
This is preventive.

| Decision | Agreed |
| --- | --- |
| Where | Main rule in stage 08. One line each in stage 04 and lite mode. |
| When | Any change that removes existing tests, except tests for behaviour the owner agreed to remove. |
| Proof | Name the behaviour and the passing test that still covers it. If that is unclear or the behaviour is critical, break the code in a disposable copy and confirm that test fails. |
| Without proof | Block only the removal. The owner decides if keeping the test is impractical. |
| Trial | Up to 12 review sessions on the existing plan allowance, before any edition change. |
| Adoption | Only if reviewers with the rule catch the unsafe removal more often and never block the harmless one. A tie means no change. |

**Out of scope.** Whole-suite audits, faster tests, edits to the bundled skill
and tests that are weakened without being removed.

**Records.** No new glossary term. No ADR, because the change is easy to reverse.
