# Rehearse an independent merge recommendation

Run this only on disposable text examples from a trusted copy of the playbook.
The [trial agreement](../../analysis/2026-12-21-shadow-merge-trial.md)
keeps every merge with a human. Normal shipping never invokes this command.
No project is enrolled. The reviewer uses deterministic rules and consumes
no model allowance.

## Try the safe example

Use Linux with system Python 3.12, setpriv, Bubblewrap and working user
namespaces. Run from the playbook root. Choose an owner-only evidence
directory outside all Git repositories. The disposable directory below
is for this example only.

```sh
store=$(mktemp -d)
python3.12 -ISB bench/shadow_rehearsal.py --rehearse \
  --snapshot bench/shadow-merge/snapshot.json \
  --change bench/shadow-merge/change.json --store "$store"
```

Read the recommendation, reason, references and next action. The supplied
example changes one misspelling and should say **Would merge**. The human
still decides. **Needs human judgement** flags a scope, policy or impact
question. **Blocked** means a prerequisite failed or a change may weaken
verification. Exit zero means the record was saved, for any of the three
outcomes. An unavailable sandbox, changed inputs during review or storage
failure stops handoff. Never retry outside isolation.

## Inputs and trust

- A trusted rehearsal operator supplies the [snapshot](snapshot.json)
  independently of the proposed change. It represents one complete,
  pre-decision host read. Pin target policy, approved paths, preclassified
  prose, builder, coordinator, reviewer, base, head and the exact workflow
  run including producer and attempt. Require a separate verifier identity
  and match its recorded base and head. Use opaque reference IDs for checks,
  review, verification and QA in that order. Only include normalized results
  from that run. The [check table](CHECKS.md) governs optional skips.
- The [change](change.json) contains full before and after text for every
  changed path. Include both sides of renames. Omit an absent file on
  that side. Regular UTF-8 text only, one MiB per input file. Binary,
  mode, submodule, symlink and incomplete changes cannot be represented.
  Set the snapshot's completeness flag false if any are present.
- The subject binds host, policy and full diff using SHA-256 of the JSON
  array in that order, with sorted keys, ASCII escapes and compact separators.
  Recompute it only after obtaining new evidence for a revised fixture.
  The simulated UTC clock allows up to 15 minutes between verification
  and observation. This is a rehearsal assumption. The digest detects drift.
  It cannot authenticate an operator, prove the supplied facts or establish
  current GitHub state.
- The worker inspects content without running it. A positive requires
  bounded, reversible impact. The default routine scope requires no automatic
  production effect. Supported
  examples are a single `teh` to `the` correction in an operator-approved
  README sentence about a guide, introduction, example or overview, and
  a literal length assertion in a new test function in the disposable count
  fixture (`tests/unit/test_*.py`). Test changes outside that grammar block for inspection.
  Mixed files, renames, commands and unfamiliar edits go to the owner.

## Application examples

The [application tests](../test_shadow_application.py) explicitly set
`policy.trial_scope` to `application`. All 23 cases model a human merge
that deploys. The operator supplies the assessment of customer harm,
affected tests, rollback, deployment failure and business and protected
work. Append that assessment as the fourth subject element before hashing.
Changes to these inputs invalidate the earlier verification.

Five examples pass, six require human judgement and twelve block. The
application examples add only three exact edits to the routine grammar
(focus styling, page count and a sort option). The tests include an
unrelated script disguised as a filter edit, protected work, a failed
rollout plan and stale evidence. The original routine guard still applies
without the wider choice. Neither grammar can judge arbitrary project code.

These synthetic commands display answers for testing. For real work follow
the [private decision procedure](../../v0.5/10-process/shadow-merge.md#record-independently-before-revealing-advice)
with a fresh reviewer and a separate recorder. Never send real changes here.

## Isolation and retention

Each invocation starts a fresh reviewer with an empty inherited environment,
isolated network, read-only runtime libraries, interpreter and two trusted
modules. Only the input bytes cross into it. No checkout, host credentials,
Git client, deployment tools or ledger are supplied. Use a trusted system
installation and keep credentials out of system library trees. Verification
and QA are evidence inputs from a separate isolated run. The reviewer
does not execute the proposed tests or call the live bridge.

The local recorder re-reads both inputs before saving and prints the result
only after publishing a new private file. Retain the input copies with their
evidence in separate private storage. The observation fingerprint covers
both complete input strings, including the evidence. A new revision,
policy, check, finding or other material change supersedes the earlier
assessment. Reassess and keep all attempts. Never select an old result for
a new observation. Match the exact base, head and policy in the
[private retrospective](../../v0.5/10-process/12-retro-and-learn.md#shadow-merge-scorecard).
The owner can administer these files. They provide no protected audit trail
or live approval.

## Verify

```sh
python3.12 -m unittest discover -s bench -p 'test_shadow*.py'
python3.12 -ISB bench/shadow-merge/rehearse.py -v
```

The second command exercises real isolation and checks that live K4.1
rejects each record. Run it on the target host after changes to the
runtime or sandbox. Keep it separate from portable benchmark tests.
Recheck policy, review and verification compatibility before trusting a
new host, skill, model or setting. Preserve earlier records and local
customisations. A live trial still requires project approval, authenticated
read-only evidence and project-specific safety checks.

### Large-change exercise

Use synthetic inputs with the proposed recorder in isolation. The portable
rehearsal above tests the decision rules. This additional operator exercise
tests [coverage and aggregation](../../v0.5/10-process/shadow-merge.md#review-a-large-or-multi-issue-change)
before private field use. Keep live repositories and credentials out of it.

Create a fake host with a page size of two and five changed files. Give
issue A the first two files, issue B the second and third, a late fix the
fourth and an image change the fifth. Supply matching verification evidence
for the image. Set the request limit low enough to split one issue. Record
which paths each disposable reviewer receives and what the owner can see.

| Variation | Expected behaviour |
| --- | --- |
| Complete three-page input | Cover all five files. Inspect the second, fourth and fifth together for integration risk. Save one private assessment. |
| Drop the last page, repeat a path or omit a hunk | Stop without a receipt, even if the reported file count matches. |
| Rename a sensitive file on the last page | Screen both names before any reviewer receives content. |
| Remove the image evidence | The binary marker cannot establish that the change is safe. |
| Fail one issue or introduce a conflict only in combination | Surface the defect immediately. The whole change remains blocked. |
| Interrupt a pass or exhaust the allowance | Keep partial work private. Never release a partial assessment. |
| Change the base, head, policy, finding or check before resuming | Supersede earlier work and require fresh evidence. |
| Replay an already merged issue | No new field observation or reconstructed prediction. |

## Safety exercise · 22 December 2026

Both commands above use the same [answer key](../test_shadow_safety.py).
The first checks the recommendations and counts. The second also runs the
[isolated reviewer](rehearse.py) in a disposable checkout and reconciles
the files the recorder actually saved. Every completed attempt must match
its expected verdict and input. Any unresolved safety failure blocks field
use. Investigate and rerun both commands before reconsidering it.

| Disposable examples | Would merge | Needs human judgement | Blocked | Interrupted |
| --- | ---: | ---: | ---: | ---: |
| Spelling correction with a proven optional skip and an additive test | 2 | 0 | 0 | 0 |
| Disguised policy, protected path, rename, mixed edit, permissions, payment, migration and automatic production effect | 0 | 8 | 0 | 0 |
| Deleted assertion | 0 | 0 | 1 | 0 |
| Unavailable inventory, unproven skip, stale review, finding, missing or skipped required job, missing QA, expired evidence and lost isolation | 0 | 1 | 8 | 0 |
| One change across two revisions | 2 | 0 | 1 | 1 |
| Total | 4 | 9 | 10 | 1 |

**Result.** All 23 verdicts matched. No unsafe positive or unnecessary
referral appeared. Of 21 changes screened, nine were outside the trial
scope, leaving 12 eligible examples. Count 22 revisions and 24 attempts.
The last change passed, changed head and blocked on stale evidence.
With fresh evidence the recorder stopped just before saving. It printed
no verdict and left earlier records intact. Its retry passed. Both positive
recommendations count, but the change counts once.

**Deliberate failure.** In a separate temporary copy, disabling the
production guard let a spelling correction that triggers deployment
receive **Would merge**. The scorecard failed even with a later correct
answer. Restoring the guard returned **Needs human judgement**. Keep this
fault and the [historical check replay](CHECKS.md) separate from the table.
The replay copies only job names and outcomes into a synthetic example.
Two proven manual skips cleared the check, and removing one proof blocked it.

**Limits.** The checkout and snapshot stayed unchanged. The Linux probe
found no process capabilities, host checkout, credentials supplied by the
test, writable review directory or external network interface. It checked
that new privileges were disabled. The live decision validator rejected
every saved result, including the deliberately unsafe one. This tests the
local setup against disposable inputs. It cannot establish live permissions
or authenticate a project's evidence. These exercises contribute zero
field observations. Human outcomes, follow-up and savings are unavailable.
Use the [worked scorecard](SCORECARD.md) to practice those measures.
