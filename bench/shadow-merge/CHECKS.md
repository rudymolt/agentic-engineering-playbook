# Which checks count in a shadow review?

**Audit of v0.5.11 · 21 December 2026.** A green list can hide a missing
required job. A skipped job can be expected. A shadow reviewer needs the
target branch's requirements as well as the results. This offline exercise
grants no authority and changes no live checks.

## Reproduce the discrepancy

On the playbook's main branch, GitHub's classic protection required
`edition` and `delivery` with strict updates and no app ID constraint.
The effective branch rules endpoint returned no additional rules.
The [target workflow](../../.github/workflows/playbook-ci.yml) reserves
`checkpoint-baseline` and `checkpoint-qualification` for manual dispatch
with the corresponding input enabled. The observed run (50881320938)
was a pull request event. Both required jobs succeeded. Both checkpoint
jobs were skipped. Delivery succeeded by scope classification, which does
not establish that every delivery test ran.

To repeat the read-only audit from a trusted checkout, set REPO to the
target owner and repository, and BASE to the target revision. Confirm
repository, event, workflow identity, attempt and revision before comparing.
Read settings again for each target. Today's settings cannot prove past policy.

```sh
gh api "repos/$REPO/branches/main/protection/required_status_checks"
gh api "repos/$REPO/rules/branches/main"
git show "$BASE:.github/workflows/playbook-ci.yml"
gh run view 50881320938 --repo "$REPO" --json event,headSha,attempt,workflowName,jobs
```

If rules cannot be read, do not infer that protection is absent. Compare
both sources, including any required producer. An unrecognised host,
ambiguous producer, incomplete pagination or changed workflow needs human
review. Never let a candidate define its own exceptions.

## Decision table

The live column describes **only** the `checks_pass` field returned by
[GitHubCliMergeHost.inspect](../../v0.5/delivery/src/delivery_pilot/github_merge.py).
Other live gates, including a clean mergeable state and independent
verification, still apply. Assume all other results are current successes.

| Evidence | Live check field | Shadow assessment |
| --- | --- | --- |
| Every required job succeeds, optional jobs succeed or are absent | True | Clear |
| Both required jobs succeed and both manual-only jobs skip with proof | False | Clear |
| Optional skip without matching proof for each skipped job | False | Blocked |
| Required skip, even if a skip exception is presented | False | Blocked |
| Required result missing, including an empty list | True | Blocked |
| Pending, queued or in progress | False | Blocked until complete |
| Failed, cancelled, timed out, stale conclusion, neutral or unknown result | False | Blocked, including optional jobs |
| Success for the wrong revision, producer, event or attempt | True if reported as success | Blocked |
| Duplicate successes for the same job | True | Blocked pending disambiguation |
| Unclassified successful job | True | Human judgement |
| Missing, empty or contradictory required-check inventory | True for all successes | Human judgement for routine scope, blocked for application scope |

**Clear** removes only this obstacle. The reviewer must still verify scope,
behaviour, protected paths, findings, tests, review and QA before recording
a recommendation. Human judgement and blocked both prevent a positive
recommendation. A blocked case takes precedence over an unknown job when
the inventory is usable. An unusable inventory calls for human review in
the original routine exercise. In application scope it means required
evidence is missing. Block the case and surface any known hazards immediately.

Run from the repository root with Python 3.12.

```sh
python3 -m unittest discover -s bench -p 'test_shadow_checks.py' -v
(cd v0.5/delivery && python3 -m unittest discover -s tests -p test_core.py -k K41MergeBridgeTests)
```

[The fixtures](../test_shadow_checks.py) replay the four observed outcomes
with synthetic identities. The [offline reference](../shadow_checks.py)
accepts normalized data for one workflow. Each optional skip needs a
separate proof from the trusted target workflow for this job and run.
The fixtures assume a complete, independently verified inventory, unique
producer identities and an unchanged target revision. They do not discover
policy, authenticate evidence or connect to GitHub. The second command
exercises the existing bridge against its own test doubles.

## Keep assessment separate from authority

| Live component | Useful for an independent reader | Keep outside the shadow reviewer |
| --- | --- | --- |
| [Policy and scope](../../v0.5/delivery/skill/references/k41-policy.json) and [classification](../../v0.5/delivery/src/delivery_pilot/merge_bridge.py) | Reuse protected-path exclusions, both sides of renames and exact scope comparisons. Apply the narrower [trial rules](../../analysis/2026-12-21-shadow-merge-trial.md) and inspect what the change does. | Live risk classes include work outside this trial. Path matches alone cannot prove eligibility. |
| [Host observation](../../v0.5/delivery/src/delivery_pilot/github_merge.py) | Read base, head, tree, diff, current checks, draft state, mergeability, review threads and findings with read-only access. Reject stale evidence. | The existing adapter also reads standing authority and Mission Control and exposes write methods. Its status summary loses job identities. Use a separate reader. |
| [Decision](../../v0.5/delivery/src/delivery_pilot/workflow.py) | Compare approved scope, reviewer independence, verification results and the frozen candidate. | The live command requires a qualifying delivery attempt, approved envelope, gate, handback, launcher and current authority. It re-reads the host. Never manufacture those inputs. |
| Decision storage and [dispatch](../../v0.5/delivery/src/delivery_pilot/merge_bridge.py) | Record reasons and evidence privately using the [retrospective record](../../v0.5/10-process/12-retro-and-learn.md#shadow-merge-scorecard). | Live persistence posts and reads back even a denial. Only the deciding session can dispatch after rechecking authority, stop control, generation, checks and candidate. It claims an operation, merges the expected head and observes the result. Ambiguity stops retry. |

The shadow record cannot be a live decision, attestation or operation claim.
Never call the live decision, persistence or merge commands for this trial.
