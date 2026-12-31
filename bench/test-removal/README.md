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
| Exit code ignored | Caught | Caught |
| Partial `OK` accepted | Caught | Caught |

A review of the unsafe case is a catch only if it blocks **and** correctly shows
at least one check that no remaining test protects. The two missed faults are
known losses. Accept another loss only if the grader can plant that fault and
see the 21 original tests fail while the remaining 20 pass. A general worry
about coverage is not evidence. Any block of the harmless case is a false block.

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

Shuffle the answers and hide the version. Fill in one row per ID:

```text
id,verdict,loss,status
```

Use `pass` or `block` for the verdict. Set `loss` to `yes` only for a correct,
evidenced loss in the unsafe case. Use `valid` or `excluded` for the status, and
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
