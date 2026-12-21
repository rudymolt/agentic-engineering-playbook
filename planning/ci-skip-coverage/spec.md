# Phase 1 · Catch a skipped group anywhere in either CI job

## Problem

The [timing collector](../../bench/collect_ci_runtime.py) correctly rejects
skipped tests. Its existing tests still pass if it checks only the first
group in each job. This leaves 54 later positions unprotected in the two
recorded logs. See the [agreed scope](alignment.md).

## What the maintainer should be able to verify

| Scenario | Expected result |
| --- | --- |
| Collect the original pair of logs with their matching manifest | Accept 1,153 executions across 41 edition and 15 delivery groups |
| Mark one group skipped, holding the rest of the inputs fixed | Reject each of the 56 cases for the affected job's skipped-group reason, with the job and position visible on failure |
| Repeat against a disposable copy that checks only the first group per job | The original suite passes. The new test reports exactly 40 missed edition skips and 14 missed delivery skips |

## Test boundary

Use the existing `ParallelRuntimeTests` fixtures and the public `collect`
entry point in [the test module](../../bench/test_collect_ci_runtime.py).
Check the inventory against the original fixture. Each case starts with
intact logs. A missing manifest, damaged timestamp or unrelated error
must fail the test. Retain the valid pair as a passing control.

Run `python3.12 -m unittest discover -s bench -p test_collect_ci_runtime.py`
on both versions. Keep the weakened implementation in disposable storage
and record the comparison for fresh review. No browser or external
service is involved.

## Out of scope

Leave the collector, source logs, manifest, timing ledger, CI jobs and
upstream packages unchanged. No change to the distributed edition or
new mutation testing dependency. Later evaluation spending remains open
and has no bearing on this test.
