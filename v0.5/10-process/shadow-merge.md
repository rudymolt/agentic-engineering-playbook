# Shadow merge trial

**Off by default.** One owner can ask a fresh reviewer what they would do
before the owner decides. The human still decides and performs every trial
merge. Observation never grants permission, replaces a gate, posts to the
host or calls the live merger. If observation stops, continue normal human
review. Unresolved safety failures block field use.

## Prepare one project

1. Use a verified release containing this guide. Preview the normal
   [bootstrap or upgrade](../README.md#start-a-project), review local
   differences and apply only with the project's approval. Keep the
   playbook checkout pinned at its recorded stable path. Verify that the
   installed guide link resolves there before use. The only trial content installed in the project
   is a blank section in the retro template. No approval, credentials,
   automation or skill edits are installed.
2. Ask the owner to name one repository, target branch and trial period.
   Agree the policy before seeing results. Use only descriptive spelling
   corrections and isolated additive unit tests within named paths.
   Exclude changes to instructions, policy, commands, existing assertions,
   production behaviour, permissions, payments, migrations and all
   [protected work](delivery-mission.md#mandatory-human-route). Inspect the
   whole diff, including both rename paths and mixed edits. Exclude automatic
   production effects and automated merge lanes.
3. Establish the [three-week baseline and private ledger](12-retro-and-learn.md#shadow-merge-scorecard).
   Use owner-controlled storage outside all repositories. Only the owner
   controls enrolment. Keep observations, failed attempts and superseded
   approvals separately from the active control file. The reviewer cannot
   edit either. Keep secrets, private references and results out of shared
   files, public comments, prompts to unapproved services and release notes.
4. Verify the [disposable safety exercises](../../bench/shadow-merge/README.md#verify)
   on the intended setup. Independently demonstrate authenticated read-only
   access to the correct host, no write or deployment capability and isolated
   verification of untrusted code. Confirm branch rules, required checks and
   merge effects. Stop if coverage, isolation, allowance or access is uncertain.
   The disposable command accepts synthetic examples only. Never feed it
   project data or count rehearsals or historical replays as field results.

## Enable and check

Copy the [paused control template](../templates/shadow-control.json) into
that private store as `shadow-control.json`. Use a private directory per
project. Run the following from the verified playbook root. Set `PRIVATE`
to that directory. Keep the file out of reach of the change under review.

```sh
python3 -ISB v0.5/scripts/shadow-trial.py --manifest
```

Record that digest in `manifest`. Fill `approved` from verified evidence.
Use exact nonempty strings and change the identifiers whenever their
contents change. Keep the underlying evidence in the private ledger.

| Field | Record |
| --- | --- |
| repository, branch | Canonical host repository identity and target branch |
| policy | Revision of trial scope, checks, exclusions, limits and merge effects |
| runner, model | Verified execution environment and selected reviewer model revision |
| skills | Installed skill inventory digest including local edits and bindings |
| host | Host configuration revision including rules, permissions and workflow identity |
| settings | Effective project and reviewer settings revision including isolation |

After the checks pass, obtain explicit owner consent. Record its dated
decision reference in `consent` and have the owner set `mode` to `observe`
last. No project state field, skill setting or installer can opt in.

Before each attempt and again at handoff, have a trusted operator collect
the eight current fields independently from the target and runtime. Write
just that JSON object to a fresh private `current.json`. Never copy the
approved values as evidence. Never accept the candidate's own inventory.
Check the pinned release through [stage 00](00-prereqs.md) first.

```sh
python3 -ISB v0.5/scripts/shadow-trial.py "$PRIVATE/shadow-control.json" < "$PRIVATE/current.json"
```

The JSON report gives a status, reason code and next action. Only
**Compatible** (exit 0) passes this comparison. **Off** (1) means there
is no control file. **Paused** (3), invalid arguments (2), any other error
or missing facts stop collection. The helper reads supplied values and the edition manifest.
It cannot authenticate them, detect a stale operator report, enforce consent
or launch a review. Confirm actual owner consent and limits separately.
Never treat a past match as current permission.

## Pause, remove and recover

- **Pause** immediately on withdrawal, an unsafe positive, bypassed mandatory
  verification, attempted write, lost isolation or a compatibility failure.
  Stop pending collection, discard any pending handoff and set `mode` to
  `paused`. Treat uncertainty as paused even if the file cannot be changed.
  Confirm the check no longer passes. Retain the reason and all attempts.
- **Remove** by pausing, retiring the active control file into private
  history and withdrawing the dedicated reader's access. Confirm **Off**.
  No project uninstall or deletion of evidence is needed.
- **Upgrade or recover** while paused. Preview changes to the release,
  policy, runner, model, skills, host or settings. Preserve local edits and
  saved choices. If a managed file conflicts or its pristine base is lost,
  restore the verified base from project history or review the merge manually
  through the upgrade workflow. Repeat the preview and Apply. Confirm a
  second run has no changes. Never restore an old active approval from backup.
- **Resume** only after investigation, rerunning the preparation checks,
  reconciling the ledger and obtaining a fresh owner decision with updated
  bindings. Retain earlier failures, elapsed time and budget usage. A return
  to a previous configuration alone does not resume a paused trial.

## Before the human decision

1. At [alignment](01-align.md) and [scope](03-spec.md), record every
   screened change privately by repository and stable ID, including
   exclusions. Before handoff, check intake even for a one-line correction
   that skipped planning. Record missed cases without inventing a verdict.
   Recheck actual paths and impact at handoff.
2. Finish ordinary [review](08-review.md) and [QA](09-qa.md). Select a
   new agent using the verified review route, distinct from the builder,
   coordinator and verifier. Check its actual session identity, model,
   runner and read-only restrictions. Give it the goal, full diff, policy
   and verified evidence without builder chat, earlier recommendations
   or the owner's intended decision. Never reuse the implementing session.
   If independence cannot be established, record a missed assessment.
3. Have the reviewer compare the open candidate, branch, base, head,
   scope and policy with current host evidence. Require reversible bounded
   impact, no unresolved findings and independent verification and QA for
   this exact revision. Apply the [check table](../../bench/shadow-merge/CHECKS.md#decision-table).
   A required skip blocks. An optional skip needs proof for that job and run.
4. Before [handoff](10-ship-and-deploy.md), the trusted recorder saves
   the UTC time, identity, evidence references, reason and next action in
   the [private record](12-retro-and-learn.md#shadow-merge-scorecard).
   Record **Would merge** only for eligible changes with all gates met.
   Use **Needs human judgement** for protected or uncertain impact and
   **Blocked** for weakened tests, unresolved findings or missing required
   evidence. A failed or interrupted attempt has no verdict. Refresh the
   evidence before showing the owner. Supersede any stale result on a
   material change and reassess within budget. Never delay the human
   decision to fill a gap.

### Example private handoff

> **Would merge** · Sample change 17 · main · base A, head B · policy 2
>
> One spelling correction in approved descriptive prose. Required checks
> passed. The only skipped job was verified as manual-only. No open
> findings. Independent verification and QA covered A and B. No deployment
> follows merge. Evidence 41–44, recorded at 10:01 UTC before your decision.
>
> **Your decision** — review and merge yourself if satisfied. A changed
> head or new finding invalidates this recommendation.

## Close the observation window

Stop at the first of 28 days, 30 distinct eligible changes or 30 extra
review attempts including failures and retries. Use existing subscription
allowance only. Stop earlier on uncertainty. Follow each merge for seven
days. Reconcile privately at [stage 12](12-retro-and-learn.md#shadow-merge-scorecard).
Fewer than 20 eligible changes is inconclusive. Even a clean result
requires a separate human decision about any future pilot.
