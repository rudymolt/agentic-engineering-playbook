# S1 · Follow a saved skill through cancellation, Apply and source drift

AFK, no blockers. Extend the existing custom skill round-trip test to
cover the [three transitions](spec.md). Compare against a disposable
faulty copy, then run the configuration and skill binding tests.

## Evidence

Run the focused test from the repository root with Python 3.12.

```sh
python3.12 -m unittest discover -s v0.5/scripts -p test_custom_skill_bindings.py -k test_custom_labels_round_trip_and_preserved_execution
```

In a disposable copy of the edition, make Configure's `Not now` branch
apply the proposal before returning its normal unchanged response.
At base `10b04d8` the test passed despite the write. The extended test
failed at the saved-file comparison. The unchanged runtime passed.

| Transition | Observed in a fresh job-route process |
| --- | --- |
| Cancel the switch | Files unchanged and the custom specification skill still selected |
| Apply the switch | New job selects manual, approved job keeps the custom skill |
| Edit the original skill | Approved job blocks with exit 2 and no routes. New job still selects manual. Saved data remains intact |

The disposable project uses a synthetic audit. No skill was launched.
This checks job selection and persistence only. No change to the harness,
consumer guidance or upstream packages is needed for this case.

The Python 3.12 configuration, custom binding and skill binding suites
passed all 96 tests. Independent review reproduced the failure with a
silent save and passed the unchanged runtime. Standards and specification
review found no issues.
