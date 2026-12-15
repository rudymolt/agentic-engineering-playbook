# Where verification time goes · 15 December 2026

Keep the current schedule and timing gates. The immediate work is to
restore three missing compatibility checks and measure normal development
runs with that coverage. A faster individual operation is useful even
when it does not shorten the wait for both jobs.

## Hosted observations

The same head (`9ff657b`) ran twice on GitHub. The review run used the
merge checkout. Durations are in seconds. Wait starts at workflow creation
and ends when the later required job finishes.

| [Playbook CI](../../.github/workflows/playbook-ci.yml) | Edition | Delivery | Wait | Last edition file | Last delivery file |
| --- | ---: | ---: | ---: | --- | --- |
| Manual run `49453268310` | 442 | 313 | 447 | Roles 96.5 | Recovery 295.1 |
| Review run `49455210220` | 311 | 270 | 314 | Roles 68.0 | Recovery 254.0 |

Each ran 62 edition files (945 cases including three skips), all 548
delivery cases and 93 benchmark tests. Setup was the longest edition file
at 163.4 and 119.2 seconds, but started early. Speeding up delivery alone
would have saved no overall time on either run. Other runs have finished
in the [opposite order](CI-TIMING.md). The 133 s spread here is variation
on one head. It cannot establish a target or a change in performance.

## Local diagnostics

Use the [same offline environment](CONFIGURATION-PERFORMANCE.md#paired-runs)
and head as above. For each case below, run it alone with unittest. Wrap
the parent process's `subprocess.run` with a monotonic timer, recording
only the command category, count and elapsed time. Include setup and
cleanup in the wall time. These single instrumented observations identify
where to investigate. Keep them out of acceptance timings.

| Test method | Wall (s) | Observed work |
| --- | ---: | --- |
| `test_workspace_identity_metadata_does_not_gate_installation_or_hide_child_failure` | 58.8 | 19 successful launcher calls and 36 successful hooks took 56.4 s. The 36 failed hooks took 0.06 s and 11 Git commands took 0.56 s. |
| `test_paired_recovery_at_final_content_check_blocks_both_public_saves` | 105.5 | 64 CLI reads and 416 replies took 102.9 s. |
| `test_cli_paired_reusable_skill_freshness` | 73.6 | 44 reads and 252 replies took 72.3 s. |
| `test_cli_reusable_skill_freshness` | 29.6 | 28 reads and 100 replies took 29.3 s. |

- **Setup.** After initial adoption and installation, alternate four
  local and four cloud launches. Time child commands inside the launcher
  separately with a Python wrapper. Local discovery took a median 349 ms.
  Cloud installation took 318 ms plus 363 ms for local skills. Profile
  repeated source and manifest validation inside those provisioners.
  Preserve the independent source checks and prior-hook failure paths.
- **Configuration.** In five fresh-process read and Guided reply pairs
  with an empty project, isolated preferences and a fixture discovery
  command, the adapter ran once per read (median 41 ms) and never on
  those replies (median 159 ms for the entire reply). Profile imports
  and proposal validation on replies before considering more caching.
  Keep real CLI launches and every save-time freshness check.
- **Recovery.** Group the [paired diagnostics](CONFIGURATION-PERFORMANCE.md#delivery-diagnostics)
  by Git category and sum observed call durations. Push and clone together
  accounted for 57% of Git time on each revision. Configuration accounted
  for less than 1% even before the change. In the 297 owned-inventory
  faults, median clone time rose from 33 to 90 ms between the first and
  last quarters on A and from 29 to 68 ms on B. Other operations also
  slowed. The paired check below isolates clone cost. Keep transport
  clones, complete history, real publication and all faults. Retain the
  [existing repack policy](CHECKPOINT-PERFORMANCE.md).

### Cloning fixed and growing histories

On `9ff657b`, wrap `RecoveryBoundaryTests.reload` for
`test_owned_inventory_malformed_matrix`. Immediately before the first
reload, copy the quiescent disposable bare remote once. Before every
reload, time two extra `git clone --no-local` calls using the same
identity settings, one from that fixed copy and one from the live
fixture. Alternate order each time, remove each extra clone outside the
timer and run the original reload unchanged. All 297 faults passed.

| Faults | Fixed median (ms) | Growing median (ms) | Median paired difference (ms) |
| --- | ---: | ---: | ---: |
| 1–74 | 18.83 | 34.87 | 11.96 |
| 75–148 | 19.56 | 43.55 | 23.84 |
| 149–222 | 20.52 | 49.93 | 30.01 |
| 223–297 | 22.04 | 62.91 | 41.58 |

The fixed copy had 17 commits. The live remote grew from 17 to 2,554
and was slower in 292 pairs. This implicates the evolving repository.
History depth, object packing and cache state changed together. A
concurrent verifier also shared the host. This diagnostic does not
predict the time saved by any particular change. Test smaller groups
only if each preserves the required history and cross-fault assertions.

## Baseline after coverage restoration

Full hosted edition checks use the Ubuntu x86-64 runner, zsh and a
checksum-pinned Python 3.9.25 compatibility interpreter. Only the
`python3.9` command is added. Python 3.12 continues to run verification.
Recheck the archive, digest, architecture and shell package when the image
or setup support changes. Retire the extra interpreter when the maintained
setup contract drops 3.9. No consumer installation changes.

Follow the [collection procedure](COLLECTING.md) on the next three or more
distinct normal feature heads that run both suites in full. Record setup
cost, start delays, runner facts, counts, skips and creation-to-last-result
time separately. Compare like environments and coverage. Exclude partial
delivery runs such as `49226920956` and `49311863728`, retries of the same
head and manual experiments. Never promote skipped tests into strict
history. Report median, range and which job finished last before proposing
a budget. If variation exceeds the improvement under consideration,
collect more observations on ordinary changes.
