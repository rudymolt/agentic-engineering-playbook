# Controlled edition scheduling comparison · 14 December 2026

The [hosted comparison](CI-TIMING.md) mixed different runner speeds with
different schedules. Isolate the scheduling effect before considering a
change to CI. Keep benchmark overlap disabled.

- Use one offline Linux container with four fixed CPUs and an ordinary user.
  Extract the same committed source each time. Use three workers, fresh
  processes and a fresh home. Keep the machine and Python version fixed.
- Compare the current order (A) with moving only `test_playbook_config_roles.py`
  from 42nd to fourth (B). Run three pairs sequentially, AB, BA, AB.
- Time the edition CI verifier, including its checks after unittest discovery.
  Record the gap between the last two file completions. Check the complete
  schedule, exit codes, per-file counts, skips and source identity each time.
  Record failures separately. Exclude incomplete or mismatched observations.
- Report paired differences, median and range. Look for a consistent reduction
  in at least two pairs. Compare the observed effect to the provisional 10%
  target. A local edition result cannot establish the end-to-end hosted target.
- In a separate diagnostic pass, enable Python 3.12 unittest durations for
  all edition cases. Profile expensive delivery cases separately. Identify
  where to investigate next without relaxing any assertion or CI gate.

Repeat after major changes to runner resources, test fixtures or Python.
