# 01 · Align — grill before you code

> For any change larger than a one-liner, settle alignment before touching code. Misalignment is the single largest source of waste in AI-assisted engineering.

**This stage in one breath:** Interrogate the idea until goal, constraints, and non-goals are settled in the user's own words. Output: alignment solid enough to become context, ADRs, and a spec.

---

## When to run

Any of:

- The user has described a new feature.
- The user has described a change whose blast radius isn't obvious.
- The grilling has not been run in this session and the request is non-trivial.

Skip if the change is a one-line typo, comment, or formatting fix.

For a project with a separately approved [shadow trial](shadow-merge.md),
confirm its current status privately and record intake, including exclusions.
An upgrade or a feature request alone grants no consent.

## What to run

For planned deployment, shared-database or bulk-data work, or an external
verifier, run [stage 00 Check C.2](00-prereqs.md#check-c2--operation-capabilities)
during alignment. Record actual target/access and recovery capabilities, exact
verifier authentication, existing authority and any precise pending setup/cost
decision in the alignment output. Follow stage 10 for recovery resource limits.
Continue independent planning while dependent work stays blocked; do not wait
until release to discover these dependencies.

### Recover the stage source and choose the route

A missing configured `{playbook-path}` establishes only that the configured
filesystem location is unavailable. Look for another accessible checkout, but
before using its guidance or executing a helper, verify that it is clean and
matches the project's recorded `playbook_release_tag_object` and
`playbook_release_commit` (stage 00's offline provenance rule). The edition
stamp alone is insufficient. Call the matching checkout root
`{resolved-playbook-path}` and read its digest, stage 00, and this stage. If
proof is missing, the checkout differs, or no checkout exists, do not use it
as the installed playbook: report the gap and seek an explicit owner choice
through the stage 00 upgrade/provenance route before proceeding. Recovery does
not silently change the project's pinned installation.

After resolving any saved binding below, choose the stage option that fits the
request and any explicit user direction.
For a settled-product code-level change, evaluate Option A first; the presence
of broader strategic options alone does not call for them. If the applicable
route names a skill, check the relevant project, user, and runtime-advertised
skill sources listed in stage 00 Check A before saying the skill is unavailable.
Keep discovery bounded to the candidate skills, and respect invocation policy
and any saved binding. Do not install a skill, switch models, or introduce an
extra approval gate for an exact pinned-copy recovery; the existing Plan and
shared-understanding gates still apply.

Before starting the grilling, report the configured path's status, any
alternative stage source, whether the relevant skills were checked, and why
the selected route is skill-driven or manual. An explicit request for manual
alignment is sufficient reason to use it; do not claim skill absence unless
it was checked. When a skill is unavailable, name the evidence and offer the
stage 00 manual capability route where permitted.

For new choices, resolve the saved primary binding at this stage-owned invocation
point using the verified `{resolved-playbook-path}` (the configured path when
it is available and qualified). Resume an approved execution with its retained
`approved_binding`, not current defaults; older active routes without a binding
remain unchanged:

```sh
printf '%s' '{"job":"alignment","owner":"01"}' | python3 {resolved-playbook-path}/v0.5/scripts/configure-playbook.py --project . job-route
```

If that helper cannot run, do not infer `configured: false` or bypass a saved
binding. Stop and name the unavailable routing capability; restore the exact
pinned helper or use the reviewed stage 00 upgrade/provenance route.

For a configured result, consume `routes` in saved order instead of automatically
choosing the upstream defaults below. Manual/Playbook adapters perform this
stage directly; context → decisions settles facts before human decisions and
confirmation. `configured: false` retains the existing options. Blocked means
stop and explicitly edit/preview a fallback, never acknowledge a warning and
continue. The Plan gate, human confirmation and UI preview sequence remain
mandatory. See the [job contract](../scripts/skill-bindings.md).

For a custom-retained-audit route, the portable descriptor is not a skill path.
Immediately before invoking, this stage's integration must call
`catalog.invocation_source(saved, "alignment", "01", route["source_id"])`
on its local binding catalog and load that returned private `SKILL.md` through
the host's skill reader. Use the same saved selection (or authenticated retained
approved execution) and the same external local store as `job-route`; see the
[custom invocation recipe](../scripts/skill-bindings.md#stage-owned-custom-invocation).
An unresolved source blocks. The resolver neither authenticates approval nor
grants invocation authority; real independent evidence and human gates remain
owned here.

Three skills, layered. Use the smallest set that settles the question.

Before the first planning skill starts, use the Plan gate in [`../93-model-routing-track.md`](../93-model-routing-track.md). The normal `plan` reply accepts the resolved project/feature preference and shows its origin (edition fallback: GPT-6.2 Sol/high); `models` opens verified alternatives; `openai defaults` applies GPT-6.2 Sol/high → GPT-6.2 Sol/medium → GPT-6.2 Sol/high to this feature only. A pre-feature choice creates only a pending route, not a feature folder or alignment counter.

### Explicit invocation after Plan selection

When the resolved alignment route reaches a user-invoked skill, use the
[Plan handoff prompt](../skills/model-router/references/chat-prompts.md#plan-handoff-to-stage-01)
before asking alignment questions. Verify the invocation in the session that
will run Plan. For Option A, the usual commands are `$grill-with-docs` in Codex
and `/grill-with-docs` in Claude Code. Use the exact command supported by the
selected host and name the session where the user should enter it. Check the
installed invocation policy and the host's ability to run the command.

Wait for the user to invoke the skill or choose `manual alignment` when that
route is permitted. If invocation is unavailable after the bounded Check A
checks, name the verified reason and offer manual alignment under the same
Plan selection. Honor an existing manual choice or approved execution. A blocked
binding still follows the binding recovery above before alignment can begin.

### Option A — settled-product project, code-level change

`/grill-with-docs` (Matt). Challenges the plan against the existing `GLOSSARY.md`, sharpens terminology, and updates `GLOSSARY.md` and ADRs inline as decisions crystallise.

Two rules the underlying `/grilling` loop enforces as of upstream v1.1.0, both of which this stage relies on: **facts vs decisions** — a question answerable by exploring the codebase gets explored, but a *decision* is always put to the human and waited on (a grilling agent that answers its own decision questions has broken HITL); and a **confirmation gate** — the plan is not enacted until the human explicitly confirms shared understanding has been reached. Treat that confirmation as this stage's exit condition.

The manual route follows the same discipline: inspect the code or documents
for answerable facts, ask human-owned decisions in small batches and record
their answers, then summarize the proposed understanding and wait for explicit
confirmation before leaving alignment. Record the route and its evidence with
the alignment output.

### Option B — greenfield or strategic-fit unclear

`/office-hours` (gstack) — YC-style office hours, six forcing questions reframing the product before any code is written. Produces a design doc that feeds every downstream stage.

Then `/plan-ceo-review` (gstack) — "find the 10-star product hiding inside the request". Returns one of: Expansion, Selective Expansion, Hold Scope, Reduction.

Then `/grill-with-docs` (Matt) on the technical branches.

### Option C — UI-heavy change

`/plan-design-review` (gstack) alongside the above, before code starts.

After `/grill-with-docs` settles a UI-affecting feature, run the UI preview gate in order: ASCII diagram → human approval → HTML mockup (for interactive or non-trivial UI, using the project's visual language and the settled domain terms) → human approval → implementation planning.

### Option D — developer-facing change (API, CLI, SDK, docs)

`/plan-devex-review` (gstack) alongside the above.

### Option E — all of the above

`/autoplan` (gstack) runs CEO → design → eng review in sequence. Use when you want all three lenses without picking.

### Option F — the destination is nameable but the route is still foggy

After bounded breadth-first grilling, offer the user-invoked `/wayfinder` track when the work will not fit one discovery session and unresolved dependencies or multiple coupled decision domains would control the eventual spec. Read [`../92-wayfinder-track.md`](../92-wayfinder-track.md). Do not start it automatically; wait for the human to invoke it. If grilling exposes no real fog, stay on the normal alignment path.

## Recommended order when the strategic and technical lenses are needed

```
/office-hours
   ↓
/plan-ceo-review
   ↓
/grill-with-docs
   ↓
create/update HTML mockup (if UI-affecting)
   ↓
/plan-eng-review (and /plan-design-review or /plan-devex-review as applicable)
```

## Exit criteria

Every leaf of the design tree has either an answer or an explicit "out of scope". For UI-affecting changes, an ASCII diagram has been approved first, then an HTML mockup has been created or updated and accepted where the gate demands one, or the user has explicitly deferred mockup work. Confirm with the user before moving on to `02-context-and-adrs.md`. If the human invoked Wayfinder, this stage pauses until the map graduates; do not pretend the open decision frontier is settled alignment.

## Where the output lives

Build-time alignment docs go in `planning/{feature-slug}/`:

- `planning/{feature-slug}/office-hours.md` (if run)
- `planning/{feature-slug}/ceo-review.md` (if run)
- `planning/{feature-slug}/design-review.md` (if run)
- `planning/{feature-slug}/eng-review.md` (if run)

These are **ephemeral** under the document lifecycle (see `../30-document-lifecycle.md`). Decisions that survive will be promoted to ADRs at `02-context-and-adrs.md`; the rest is archived on ship.

An open Wayfinder map remains canonical in the tracker and does not create a feature folder yet. Record only the visibility entries required by `../92-wayfinder-track.md`; graduation creates the normal alignment/spec artifacts.

## State update

> **V0.5:** after applying this update, set `last_updated`, recompute the `status:` block at the top of `.playbook-state.yml` (headline, overdue cadences, features by stage), and set `status.computed_at`. Every state write sets `last_updated` — not just `/whats-next`. Update `planning/STATUS.md` / `archive/STATUS.md` too if this stage opened, closed, or archived a feature folder. The recompute is scriptable: ``python3 {playbook-path}/v0.5/scripts/compute-status.py .`` — recompute by hand only if the project cannot run Python.

After alignment is settled, increment in `.playbook-state.yml`. If a verified pending Plan route exists, promote it atomically: create the normal feature folder and active entry, increment alignment exactly once, copy the selection to `active_features[].routing`, then remove the pending route and local handoff. If the human invokes Wayfinder, mark the route `linked_wayfinder`, attach its ID to the map, and create no feature or alignment increment. The routing-disabled legacy path keeps the normal create-and-increment behavior.

```yaml
counters:
  features_in_alignment: +1   # decrement when this moves to stage 03
active_features:
  - slug: {feature-slug}
    status: aligning
    opened: {today}
    routing:
      prompt_policy: {ask_each_lane|defaults_for_feature}
      lanes:
        planning: {verified selection from pending route}
last_run:
  align: {ISO timestamp}
```

---

## Next

- Alignment settled → record decisions via `02-context-and-adrs.md`, then open `03-spec.md`
- Route spans multiple coupled decisions and will not fit one session → offer the user-invoked `../92-wayfinder-track.md`
- Idea fails the grilling → stop; record the decision not to build (the cheapest outcome)
- Change is genuinely a one-liner → skip to `07-implementation-tdd.md`
- Unsure → run `/whats-next`
