# Delivery timing review · 13 December 2026

The edition job finished last in both December runs. Faster delivery tests
alone would have saved no time waiting for both jobs to finish. Keep the
October targets as historical goals. For future work, time both jobs from
the workflow trigger, break out queue time and compare repeated full runs
on matched runners. Report variation alongside the median.

See the [follow-up experiment](CI-TIMING.md) for the hosted comparison of test ordering and benchmark overlap.

## Where the numbers came from

The [October verifier project](../../archive/2026-10-09-verifier-performance/align.md)
set a five-minute delivery CI goal. The original eight-CPU sandbox measurements
used Python 3.12.13. The [checkpoint specification](../../archive/2026-10-13-checkpoint-performance/spec.md#user-stories-and-acceptance)
carried the individual and serial goals forward. They were acceptance criteria.
The records provide no calculation establishing that these cuts were achievable.

| Scope | Starting observation | Goal | Reduction needed to reach the boundary |
| --- | ---: | ---: | ---: |
| Recovery alone | 466 s | <120 s | 74% |
| Coordinator alone | 172 s | <60 s | 65% |
| Serial delivery | 800 s | <360 s | 55% |

The [reference study](../../archive/2026-10-13-checkpoint-performance/evidence.md#initial-reference-baseline)
found that the two file budgets would fit the serial budget on that runner.
The [paired measurements](CHECKPOINT-PERFORMANCE.md) subsequently showed
5.9%, 4.8% and 4.5% reductions respectively. The maintainer
[accepted those gains](../../docs/adr/0001-checkpoint-fixtures-and-acceptance.md)
and stopped the experiment with four timing goals unmet. The fourth required
all three delivery CI jobs to finish in under 300 seconds. They took 336,
313 and 299 seconds. The full verifier met its separate 1,200-second goal.

## Hosted CI on 13 December

Both runs tested tree `bdaa953f0121e81d9cc89485135b83f40dce8470` with
548 delivery tests across 15 files. Both reported Ubuntu 26.04.1, image
`20261129.15.1`, four x86_64 CPUs, Python 3.12.16, Git 2.56.1 and three workers.
Job durations use start and completion times, excluding queue time. File
times overlap and cannot be used to score standalone or serial goals.

| Run | Edition job | Delivery job | Recovery file | Coordinator file |
| --- | ---: | ---: | ---: | ---: |
| Before merge · Actions run `49148192930` | 464 s | 243 s | 222.3 s | 108.4 s |
| Main · Actions run `49149834627` | 438 s | 402 s | 380.7 s | 193.0 s |

Recovery finished last in delivery both times. Edition finished later in
both runs, so speeding up delivery alone would have saved no overall CI
wait on either run. Two observations cannot establish a reliable deadline.

## Local diagnostic

On one arm64 Mac with Python 3.12.13 and Apple Git 2.50.1, compare the system
launcher with the Git selected by `xcrun --find git`. Both reported the same
version and Git helper directory. Only change the child process search path.
Keep the selected Python first and preserve custom Git installations. The
toolchain directory can affect other commands, so avoid a global path change.

Use `bench/profile_delivery_tests.py` with one worker, `--repeat 1`, a unique
private `--output` per run and both of these `--test` arguments.

- `test_interim_recovery.RecoveryBoundaryTests.test_shared_boundary_red_matrix`
- `test_interim_coordinator.CoordinatorTests.test_receipt_acceptance_parity_diagnosed_cases`

Run order was launcher/direct, direct/launcher, launcher/direct. Fresh worker
wall times include setup and cleanup. Only analysis prose differed from the
merged tree when timing began.

| Git selection | Pair 1 | Pair 2 | Pair 3 | Median |
| --- | ---: | ---: | ---: | ---: |
| System launcher | 33.59 s | 35.55 s | 36.67 s | 35.55 s |
| Direct | 20.21 s | 18.62 s | 19.51 s | 19.51 s |

Both tests passed in all six runs. Separate `--git-diagnostics` runs recorded
the same sequence of 2,009 Git call categories and outcomes, including 159
pushes, 23 clones and 40 fetches. The observer does not compare arguments.
The 45% median saving applies only to this sample. Before adopting a runner
change, repeat on complete files with matched settings, verify tool and
fixture identity, and retain every publication, reload and recovery check.
