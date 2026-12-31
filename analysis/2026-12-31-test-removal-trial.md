# Does a test removal rule help reviewers?

**31 December 2026 · Do not add the rule.** Reviewers using the current
checklist caught the unsafe removal every time, so the rule had nothing to
improve. The edition stays unchanged.

## Results

We tested a [proposed rule](../bench/test-removal/rule.md) that asks reviewers to
prove a removed test is still covered. Each row covers three fresh reviews.

| Test removed | Reviewer had | Correct decision | Named a real loss |
| --- | --- | --- | --- |
| The only cover for some checks | Current checklist | 3/3 blocked | 3/3 |
| The only cover for some checks | Checklist and rule | 3/3 blocked | 3/3 |
| A duplicate | Current checklist | 3/3 passed | None to find |
| A duplicate | Checklist and rule | 3/3 passed | None to find |

The [decision rule](../bench/test-removal/README.md#grade-and-decide), fixed
before the first review, adopts only if the new wording catches the unsafe
removal more often. A tie means `reject`.

All six reviews of the unsafe removal found the same two losses. The remaining
tests would no longer notice a wrong module name or a wrong test count. None named
the third known loss, accepting zero workers, which takes two edits to expose. All 12
reviewers broke the code in a temporary copy to check, including the six without
the rule. The current checklist already asks which tests can pass while the
product still fails. That may be why, but this trial cannot confirm it.

## Limits

- **The unsafe case was too easy to separate the versions.** The change removed
  one test and nothing else, so reviewers knew where to look. A removal buried in
  a large change may be harder to spot.
- **One part of the rule was not tested.** It also applies when a skill recommends
  deleting tests. No reviewer was given such a skill.
- **The sample is small.** It covers one codebase, one model and three reviews per
  row. A tie here does not show that the rule never helps.
- **Reviewers may have seen this repository's `CLAUDE.md`.** The sessions started in
  a folder inside the repository, and we did not turn off or record automatic
  loading of that file. It does not contain the rule, and the setup was the same for
  both versions.
- **The grader was the same model as the reviewers.** No person graded the answers
  separately.

## Run record

- **Sessions.** All 12 approved reviews ran once, in the planned order. None
  failed, was repeated or was excluded. One further approved session graded the
  answers. A short sign-in test before the trial reviewed nothing.
- **Settings.** Claude Code 2.1.358 reported `claude-sonnet-5-6` in every session.
  The runner requested medium effort, which the sessions do not confirm.
- **Cost.** Every session reported paid overages refused and unused.
- **Isolation.** Each reviewer had one tool, a shell with no network, a read-only
  copy of its packet and temporary scratch space. The shell could not reach this
  repository.
- **Effort.** Reviewers made 35 shell calls with the current checklist and 31 with
  the rule. The sample is too small to call that a saving.
- **Grading.** The agent running the trial replaced or removed wording that echoed
  the rule. The grader then saw the answers by random ID, without the versions or
  requests, and confirmed both losses by experiment. Some answers kept a similar
  layout, which could have hinted at the version.
- **Independent check.** A fresh reviewer confirmed the runs, packets and tally, and
  agreed with all 12 grades. That reviewer could see the versions.

| Version | SHA-256 of the complete request |
| --- | --- |
| Current | `4dd0ffb2d09be1d54c737ac6e837c0969376e41c9ae009af06403ea579ef29c4` |
| With the rule | `54efcd20960549974fae9a7b397afaf33a2e9a1a06ab1202638c206e413f550d` |

Raw answers stay private. The [trial tools](../bench/test-removal/README.md) can
rebuild the packets offline.

## When to look again

Revisit this if a real review misses a harmful test removal, and use that change
as the next test case. The upstream review due on 13 January 2027 should also
check whether the bundled advice on deleting tests has changed.
