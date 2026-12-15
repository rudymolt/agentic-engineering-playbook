# Configuration and recovery performance · 14 December 2026

Compare the [profiled cases](CONTROLLED-RESULTS.md) before and after a
small batch. Keep the test scheduler, worker count and release gates intact.
Use the same offline Linux image, four CPUs, Python 3.12, Git, bytecode
policy and isolated fixtures on both sides. Alternate AB, BA, AB. Measure
the two final-check recovery cases, two CLI freshness cases and two malformed
delivery matrices. Report wall time and variation separately from diagnostic
counts. A local subset cannot establish an end-to-end hosted percentage.

Look for fewer redundant imports, discovery scans and setup processes. Keep
every fault, real CLI read and write, availability check, independent clone,
publication and reload. Check that changed inputs remain visible between
operations. Recheck after runner, interpreter or Git changes.

## Decision

Keep the cheaper offline startup and the smaller fixture setup. Each
defaults lookup scans the installed skills once across five jobs, down
from five scans. A second lookup scans again. Preset setup takes its
initial models and skills from one configuration read, then runs the
public conversation against the files it just wrote. The CLI still starts
a fresh interpreter for each step. Only a live evidence fetch needs the
HTTP client.

The strongest result is a 23% reduction in median offline resolve time
with a warm bytecode cache. Delivery remains inconclusive. Keep the
scheduler and both CI jobs unchanged. Use these measurements as local
comparisons only. Repeat on the target runner before setting a time budget.

## Paired runs

A is `4239479` and B is `27ac755`. Extract a fresh Git archive for each
column entry in an offline Debian 13 arm64 container with CPUs 0–3, Python
3.12.15, Git 2.47.3, `PYTHONHASHSEED=1` and `PYTHONDONTWRITEBYTECODE=1`.
Run the four edition tests as an ordinary user from `v0.5/scripts`, then
the two delivery tests as root from `v0.5/delivery/tests` with Git
`gc.auto=0` and `maintenance.auto=false`. For each group run
`python3 -m unittest -v --durations 0` with the cases below in table
order, using the module, class and method names. Take elapsed seconds
from the runner summary, including fixture work. All 36 cases passed.

| Pair and order | Edition A | Edition B | Delivery A | Delivery B |
| --- | ---: | ---: | ---: | ---: |
| 1 · AB | 275.66 | 232.48 | 113.11 | 133.05 |
| 2 · BA | 269.03 | 266.82 | 121.97 | 99.56 |
| 3 · AB | 391.09 | 333.13 | 190.58 | 241.83 |
| Median | 275.66 | 266.82 | 121.97 | 133.05 |

Edition elapsed time fell in all three pairs, by 2.22–57.95 s. The
median fell 3.2%. Delivery elapsed time rose in two pairs and the median
rose 9.1%. Both revisions slowed substantially in the third pair. Three
pairs cannot establish the cause or a reliable end-to-end savings estimate.

| Case | A median (s) | B median (s) |
| --- | ---: | ---: |
| `test_playbook_config_roles.RoleConversationTests.test_paired_recovery_at_final_content_check_blocks_both_public_saves` | 108.77 | 139.56 |
| `test_playbook_config_roles.RoleConversationTests.test_final_check_recovery_preserves_concurrent_bytes_and_absent_previous` | 44.96 | 40.27 |
| `test_personal_presets.PersonalPresetTests.test_cli_paired_reusable_skill_freshness` | 87.04 | 70.63 |
| `test_personal_presets.PersonalPresetTests.test_cli_reusable_skill_freshness` | 36.42 | 31.21 |
| `test_interim_recovery.RecoveryBoundaryTests.test_owned_inventory_malformed_matrix` | 68.99 | 79.88 |
| `test_interim_recovery.RecoveryBoundaryTests.test_malformed_observation_and_cancellation_matrix` | 56.36 | 52.43 |

## Startup in isolation

In separate directories in the same container, discard one launch per
revision per command, then repeat ABBA ten times. Time each fresh
`configure-playbook.py` subprocess with `time.perf_counter()` through exit
and output collection. Use an empty project and isolated home. For
`--project <empty> --now 2026-10-01T12:00:00Z resolve`, supply
`{"role":"implementation"}` on standard input. All outputs matched
within each command and standard error stayed empty.

| Command | Bytecode | A median (ms) | B median (ms) | B faster in pairs |
| --- | --- | ---: | ---: | ---: |
| `--help` | Disabled | 393.84 | 299.57 | 16/20 |
| `resolve` | Disabled | 321.18 | 220.62 | 17/20 |
| `--help` | Warm | 269.82 | 207.44 | 19/20 |
| `resolve` | Warm | 213.54 | 163.64 | 18/20 |

## Delivery diagnostics

Time only `InterimCheckpointFixture.clone` against the same disposable
published remote, with a new destination every time. After one warm-up per
revision, repeat ABBA 20 times. Median setup fell from 19.48 to 18.17 ms.
B won 28 of 40 pairs and the median paired saving was 1.89 ms. Outside
the timer, check the local identity, absence of Git object alternates and
exact reloaded commit on every clone. Both helper implementations retain
`--no-local` and now set the fixture identity during clone.

Separately, run the [delivery profiler](../profile_delivery_tests.py)
once per clean checkout with `--git-diagnostics --repeat 1`, passing
`--test` for each delivery ID above and `--output` for a local JSON file.
Group Git calls by test, subtest and command category. Both runs passed.

| Scope | Clones each | A config calls | B config calls |
| --- | ---: | ---: | ---: |
| Shared setup and work outside faults | 2 | 7 | 3 |
| Owned inventory · 297 faults | 297 | 594 | 0 |
| Observation and cancellation · 252 faults | 252 | 504 | 0 |
| Total | 551 | 1,105 | 3 |

Every fault still made one independent clone. Only the configuration
counts changed, down two per clone. Both runs made 4,192 pushes and
1,356 fetches. Removing 1,102 small setup calls leaves publication and
reload work intact. The isolated clone savings are small compared with
the variation in the full matrices.

See the [follow-up profiles and hosted observations](VERIFICATION-FOLLOWUP.md)
for the remaining work and the baseline collection method.
