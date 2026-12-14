# Hosted CI timing results · 14 December 2026

**Keep the current workflow.** The [experiment](CI-TIMING-PLAN.md) aimed to
reduce median wait by 10%. From a 411 s control that means 370 s, rounded.
The best observed median was 385 s, 26 s (6.3%) lower. Runner variation and
the replacement controls limit attribution. Neither candidate qualifies.

| Variant | Revision | Median wait | Range | Median edition job | Median delivery job | Median final gap |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A · Original | `dcbc0ca` | 411 s | 408–523 s | 345 s | 403 s | 29.3 s |
| B · Earlier role tests | `a3f1a4e` | 517 s | 394–532 s | 512 s | 397 s | 7.8 s |
| C · B plus benchmark overlap | `62b6e33` | 385 s | 318–482 s | 380 s | 313 s | 7.0 s |

The final gap measures the interval between the last two edition file completions.
Moving the role tests earlier consistently shortened it. Provisioning finished
last in all six experimental runs. The smaller gap did not consistently shorten
the wait for both jobs. Delivery finished last in A1, A2 and C3.

In launch-index order, B saved −109, +17 and −9 seconds against A. C saved
+23, −71 and +205 seconds against A. C beat B twice, but its median benchmark
duration rose from B's 66.4 s to 80.8 s. Even unchanged delivery varied by
164 seconds across runs. The 90 s difference between A and C delivery medians
exceeds the 26 s difference in overall wait. The experiment cannot assign
that difference to overlap.

## Evidence and exclusions

Manual Playbook CI dispatches ran both required jobs with the optional checkpoint
inputs off. Read the run IDs in the repository Actions history. All times below
are seconds. Delays are creation to job start (edition / delivery), jobs use
start to completion and commands use logged start to success. Bench is the
unittest duration. In C its output was buffered until edition finished.
Wait is creation to the later required job completion. Never sum overlapping times.

| Sample | Run ID | Delays | Edition job | Edition command | Bench | Delivery job | Delivery command | Final gap | Wait |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A1 | `49332677414` | 5 / 5 | 345 | 289.6 | 43.2 | 403 | 397.3 | 27.1 | 408 |
| A2 | `49332722472` | 5 / 4 | 344 | 287.0 | 42.9 | 407 | 402.8 | 29.3 | 411 |
| A3 | `49332730778` | 4 / 4 | 519 | 445.2 | 68.4 | 300 | 295.6 | 37.8 | 523 |
| B1 | `49331164885` | 5 / 5 | 512 | 439.7 | 66.4 | 397 | 392.3 | 7.8 | 517 |
| B2 | `49331731603` | 4 / 5 | 390 | 333.7 | 50.0 | 347 | 342.2 | 6.9 | 394 |
| B3 | `49331910537` | 4 / 4 | 528 | 451.6 | 68.0 | 419 | 411.6 | 10.5 | 532 |
| C1 | `49331581827` | 5 / 5 | 380 | 370.2 | 80.8 | 255 | 243.6 | 6.2 | 385 |
| C2 | `49331738570` | 4 / 4 | 478 | 472.3 | 118.0 | 348 | 342.2 | 8.7 | 482 |
| C3 | `49331892276` | 5 / 5 | 298 | 286.3 | 66.3 | 313 | 306.0 | 7.0 | 318 |

All nine passed on four x86_64 CPUs, Ubuntu image `20261129.15.1`, Python
3.12.16, Git 2.56.1 and three workers per verifier. Independent discovery
and logged results matched for 62 edition files (942 cases), 15 delivery
files (548 cases) and 93 benchmark cases. All edition runs skipped the same
three Conductor setup cases, two requiring Python 3.9 and one requiring zsh.
That leaves 1,580 executed cases per run. The [strict collector](COLLECTING.md)
rejects skips. These observations stay outside full-suite history.

The original A runs on tag `v0.5.10` failed (IDs `49330963298`, `49331745319`,
`49331902302`). The bootstrap and public upgrade tests assumed an untagged
checkout. The real tag supplied release evidence, causing four assertion
failures per run. Exclude all three. Replacement A differs from release
`b28c363` only in two planning documents. The workflow, tests and edition are
identical. We launched replacements together after B and C, so sample numbers
preserve order within each variant but cannot support time-matched comparisons.

For local context only, the release candidate took 837 s for the three-worker
verifier on Linux arm64 (Python 3.12.15, Git 2.47.3). Benchmark tests took
64.5 s separately. The verifier ran as root and three permission checks ran
separately without privileges. Do not compare this to hosted parallel jobs.

## Follow-up

The [controlled comparison and test profiles](CONTROLLED-RESULTS.md) record
the fixture fix, six schedule measurements and the costliest individual cases.

## Original next decision

First isolate the untagged test fixtures from the checkout's real release
evidence. Preserve coverage for verified tags. Then compare the simple reorder
against the original in alternating order on the same runner, recording both
test counts and skips. Keep the 10% target provisional. Only reconsider overlap
if the improvement survives a comparison with the simpler schedule.
