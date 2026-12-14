# Controlled edition timing and test profiles · 14 December 2026

**Keep the current schedule.** Moving role configuration tests earlier
reduced the median gap between the last two files from 105.1 s to 10.7 s.
It saved a median of only 1.8 s when comparing adjacent runs. The biggest
change in either direction was a 94.7 s slowdown.

## Schedule comparison

The [plan](CONTROLLED-PLAN.md) called for three pairs. A is the current
schedule. B moves role configuration from position 42 to 4. Times in seconds
include all edition checks. Positive savings mean B finished sooner.

| Pair | Order | A | B | A minus B | Final gap A | Final gap B |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | AB | 712.2 | 710.4 | +1.8 | 105.1 | 10.7 |
| 2 | BA | 758.6 | 705.6 | +53.0 | 104.6 | 9.6 |
| 3 | AB | 815.6 | 910.3 | −94.7 | 142.6 | 11.1 |

The A median was 758.6 s (712.2–815.6). The B median was 710.4 s
(705.6–910.3). The 6.4% difference between those medians uses different
pairs. It misses the provisional 10% threshold and masks the reversal in
pair three. Neither figure measures the [hosted wait](CI-TIMING.md).

Role configuration finished last in every A run. Provisioning finished
last in every B run. The role file itself took a median 272.2 s under A
and 332.6 s under B. In pair three even the unchanged first three files
ran more slowly under B. CPU affinity did not eliminate host variation.
These observations do not establish the cause of that variation.

## Reproduction

Use a Git archive of `d4d6bf84a20e351e660ef1c241e372801a4e76a9`.
Each run used a new extraction and home in the same offline Debian 13 arm64
container with CPUs 0–3, UID 1000, Python 3.12.15, Git 2.47.3,
`PYTHONHASHSEED=1` and `PYTHONDONTWRITEBYTECODE=1`. The source digest below
matched before and after every run. In lexical path order, feed SHA-256
each regular file's relative path in UTF-8, a zero byte and its binary
SHA-256 digest.

```text
e73f6d751ca8276858b56afef97b5489e9fac7fe2e7774d4d55334b8d78b07cd
```

From each extraction, launch the following in a fresh Python process with
A or B as the first argument. Time process start through exit with a
monotonic clock and timestamp each flushed completion line. Check each
file's name, count, exit and skips. Leave the tree unchanged.

```python
import runpy
import sys
from pathlib import Path

scripts = Path("v0.5/scripts").resolve()
sys.path.insert(0, str(scripts))
import parallel_verification as pool

original = pool.test_files
variant = sys.argv[1]

def schedule(directory):
    files = list(original(directory))
    assert len(files) == 62 and files[41] == "test_playbook_config_roles.py"
    if variant == "B":
        files.insert(3, files.pop(41))
    return tuple(files)

pool.test_files = schedule
sys.argv = [str(scripts / "verify-playbook.py"), "--skip-drift", "--skip-delivery", "--jobs", "3"]
runpy.run_path(sys.argv[0], run_name="__main__")
```

All six passed with 62 files and 942 cases each. The same two Python 3.9
cases and one zsh case skipped every time, leaving 939 executed. Keep these
observations out of the strict history. Benchmark tooling and delivery were
outside the measured command.

## Individual test profiles

The [configuration and recovery follow-up](CONFIGURATION-PERFORMANCE.md)
compares the six selected cases and isolates CLI startup and clone setup.

For a separate pass in order A, append `--durations 0 -v` to each unittest
command passed to `parallel_verification.run_parallel`. The edition verifier
passed in 755.5 s with the same skips. The five largest cases accounted for
21.9% of summed case time. Case times include subtests and overlap across
workers. They cannot be added to estimate wall-time savings.

| Edition case | Seconds |
| --- | ---: |
| `test_paired_recovery_at_final_content_check_blocks_both_public_saves` | 143.0 |
| `test_cli_paired_reusable_skill_freshness` | 114.8 |
| `test_final_check_recovery_preserves_concurrent_bytes_and_absent_previous` | 69.2 |
| `test_workspace_identity_metadata_does_not_gate_installation_or_hide_child_failure` | 66.2 |
| `test_cli_reusable_skill_freshness` | 48.5 |

Start with [role recovery](../../v0.5/scripts/test_playbook_config_roles.py)
and [preset freshness](../../v0.5/scripts/test_personal_presets.py).
The two recovery cases cover 32 and 16 combinations. A CLI scenario starts
a fresh process for each read and reply. The paired freshness case covers
24 combinations. Its library counterpart took 3.0 s. Measure process startup,
discovery and fixture construction separately before changing any of them.
Preserve both public interfaces, independent writes, fault injection and
freshness checks.

### Delivery

Run the same archive in a fresh, offline container with the same image
and CPU affinity, as root with an init process and the Linux capability
required for kernel attribution. Use the K4.1 verifier with three workers.
Append `--durations 0` to each verbose unittest command in the worker pool.
All 548 cases in 15 files passed in 239.2 s with no skips.

| Delivery case | Seconds |
| --- | ---: |
| `test_owned_inventory_malformed_matrix` | 78.7 |
| `test_malformed_observation_and_cancellation_matrix` | 71.2 |
| `test_worker_acceptance_parity_verify_matrix` | 45.4 |
| `test_worker_acceptance_parity_build_matrix` | 29.9 |
| `test_installed_preflight_accepts_one_nested_approved_envelope` | 21.7 |

The [recovery file](../../v0.5/delivery/tests/test_interim_recovery.py)
finished last at 212.5 s of file runtime. Its two largest cases accounted
for 70.6% of that file. The [follow-up](CONFIGURATION-PERFORMANCE.md#delivery-diagnostics)
counts Git operations per fault using the [delivery profiler](../profile_delivery_tests.py)
with `--git-diagnostics`. Keep diagnostics separate from acceptance timing.
Keep all malformed inputs, cancellation outcomes and recovery assertions.

Two interrupted attempts are excluded. The first lacked kernel attribution
support. The second provided that capability but monitor shutdown timed out.
All 11 monitor tests passed on an isolated rerun with an init process, then
passed again in the successful full delivery profile. No timeout was changed.

## Release fixture check

On a clean v0.5.10 checkout, the three affected tests reproduced four
assertion failures including two subtests. The untagged bootstrap test
now supplies unknown evidence explicitly. Public upgrade tests run the
real commands from a disposable copy of the edition without Git metadata.
They check that release fields start empty before inserting fixture values.

To validate on a real tag without dirtying it, load the revised test modules
from outside the clean checkout with their module paths set to the matching
script locations inside the tag. Resolve production imports from the tag.
Verify the tag, tag object and commit before and after the run. All 32
bootstrap, upgrade and release provenance tests passed this way. On the
working branch the same tests plus eight recovery tests passed. No release
detection code changed.
