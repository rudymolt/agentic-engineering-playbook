# /whats-next — worked example

> Escape hatch from `SKILL.md`. Read this if the ranking or output format is unclear. Do not read it on every skill invocation.

## Inputs

`.playbook-state.yml`:
```yaml
playbook_version: V0.5.0
playbook_release: null
counters:
  slices_since_last_architecture_review: 4
  slices_shipped_total: 12
last_run:
  retro: 2026-06-23        # 9 days before evaluation — derived days_since_last_retro: 9
  doc_close: 2026-07-02    # evaluation day — derived days_since_last_doc_close: 0
active_features:
  - slug: athlete-results-export
    status: sliced
    slices_open: 2
```

`playbook-cadences.yml`:
```yaml
cadences:
  - id: architecture-review
    type: count
    counter: slices_since_last_architecture_review
    nudge_threshold: 3
    insist_threshold: 6
    action: /improve-codebase-architecture
    rationale: Deep-module drift accumulates fastest in this window.
  - id: retro-weekly
    type: time
    counter: days_since_last_retro
    nudge_threshold: 7
    insist_threshold: 14
    action: /retro
    rationale: Lessons go cold after a week.
```

The tracker lists two open AFK slices, S2 and S3, and no HITL slices.
There are no pending closeouts, resumable Plan routes or event triggers.

## Output

> Playbook edition: V0.5.0; installed release: unknown (unverified source)
>
> **Next** — Stage 07 for `athlete-results-export`. S2 and S3 are open (2 AFK, 0 HITL).
>
> **Why** — Both overdue cadences are nudges. The active feature takes priority.
>
> **Reply** with `build one` for S2, `build all` for both slices, or `build to S3` to name the stopping point.
>
> Architecture review is due after 4 slices (nudge at 3, insist at 6).
> The weekly retro is due after 9 days (nudge at 7, insist at 14).

## Why this output

Step 5 ranks active feature progress ahead of both nudges. At six slices
since the last architecture review, that review would take priority.
