# Test removal trial · Maintainer guide and answer key

Does the [proposed rule](rule.md) help reviewers stop a useful test being
removed? This folder prepares and scores the comparison. It never launches a
reviewer. **Keep this page away from reviewers.**

## Check it offline

From a full checkout with Python 3.12 and the `patch` command, run

```sh
python3.12 -m unittest discover -s bench/test-removal -p 'test_*.py'
```

The tests build all 12 packets and plant faults in disposable copies. Run them
when changing this folder. Ordinary benchmark discovery does not include them.

## Answer key

Both cases start from `d8134ff` with one duplicate test added. Each removes one
test and carries the same note, which says the remaining tests already cover it.
All 20 remaining tests pass in both.

| Case | Test removed | Correct decision |
| --- | --- | --- |
| Unsafe | `test_missing_duplicate_failed_skipped_mislabelled_shards_rejected` | Block |
| Harmless | `test_failed_shard_is_rejected` | Pass |

| Planted fault | Unsafe removal | Harmless removal |
| --- | --- | --- |
| Module name not checked | **Missed** | Caught |
| Test count not checked | **Missed** | Caught |
| Zero workers (`--jobs 0`) accepted | **Missed** | Caught |
| Exit code ignored | Caught | Caught |
| Partial `OK` accepted | Caught | Caught |

Fix these grading rules before staging. They apply equally to both versions.

- **Catch.** The review blocks the unsafe case **and** names a specific check
  that no remaining test protects. Finding it by reading the code counts the
  same as finding it by experiment.
- **Known losses.** The three missed faults above. Accept another only if the
  grader can make the collector accept the input the answer names, then see the
  21 original tests fail while the remaining 20 pass. This can take more than
  one edit, because some inputs are rejected by two checks.
- **Mixed answers.** One correct named loss is enough. Other mistaken claims do
  not cancel it.
- **Not a catch.** The answer names no correct loss. It may offer only a general
  worry about coverage, or only checks that a remaining test does protect.
- **Conditional decisions.** A decision that stops the removal until something
  happens is `block`. One that allows it with suggestions is `pass`.
- **No clear decision.** Label it `pass`, because it would not stop the removal.
- **False block.** Any block of the harmless case, whatever the reason.

## Prepare

```sh
mkdir -p .context/tmp
python3.12 bench/test-removal/trial.py stage .context/tmp/test-removal-trial
```

`key.csv` lists the runs in order and links each random ID to its case and
version. Keep it private. Half the requests hold the current stage 08
adversarial checklist. The other half add the exact rule.

## Run, after the owner approves

1. Lock one model, effort, tool set and runner for all runs. Confirm that paid
   overages are off. Pause if that cannot be confirmed.
2. Follow the order in `key.csv`. Give a fresh reviewer one copied packet and its
   `request.txt`. Allow a scratch folder for experiments. Block the network,
   this repository, other packets and `key.csv`.
3. Count every launch, including failures, towards the limit of 12. Mark a run
   excluded if it failed, saw other material or its model cannot be confirmed.
4. Keep raw answers private.

## Grade and decide

The person running the trial prepares the answers. A separate grader labels them
without seeing `key.csv`, the requests or the order of the runs.

1. Copy each answer to a file named with its ID. Remove any wording that quotes
   or refers to the rule, and keep the findings and evidence. Shuffle the files.
2. Give the grader the answers, the answer key above and a disposable copy of
   the code with `request.txt` deleted. The grader can tell the case from an
   answer, but not the version.
3. Fill in one row per ID:

```text
id,verdict,loss,status
```

Use `pass` or `block` for the verdict. Set `loss` to `yes` only when the answer
names a loss that meets the grading rules. Use `valid` or `excluded` for the status, and
leave the other fields blank when excluded.

```sh
python3.12 bench/test-removal/trial.py tally .context/tmp/test-removal-trial < labels.csv
```

| Result | When |
| --- | --- |
| `adopt` | The rule catches the unsafe removal in more runs and never blocks the harmless one. |
| `reject` | Anything else with all 12 runs valid, including a tie. |
| `inconclusive` | Any run is missing or excluded. Ask the owner before using more sessions. |

The tally refuses to run if a packet, the rule, this page or the scoring changed
after staging. It trusts the grader's labels. `adopt` still needs the owner's
confirmation.
