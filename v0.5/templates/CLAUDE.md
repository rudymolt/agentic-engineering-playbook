# CLAUDE.md — {project name}

> Project governance for AI engineering agents. This is the contract. Read it before any work.

---

In Conductor Cloud (`CONDUCTOR_IS_LOCAL=0`) with `skill_provisioning` adopted,
confirm the whole setup step succeeded before work. Wait while it runs.
Run `python3 -B .playbook/provision.pyz --project . check-setup` and follow
the project's receipt and agent identity requirements. An agent match cannot
qualify an unbound setup for a merge trial. If incomplete, preserve edits and
inspect setup logs. Never reset or broadly clean the checkout. If setup
finished after this chat began, start a fresh chat and verify required skills.
Use the verified source path in the report if the recorded path is unavailable.

## ⛔ The first rule — a feature request is not a coding instruction

When a message describes a new feature or any non-trivial change ("add X", "build Y", "support Z"), your next action is **stage 01 alignment** (`{path-to-playbook}/v0.5/10-process/01-align.md`) — never code.

- Do **not** create or edit source files. Do **not** write implementation code in your reply — not even a sketch.
- Your first response names the feature, then starts the alignment grilling: goal, constraints, non-goals, vocabulary.
- Code is permitted only once alignment is recorded in `planning/{slug}/` and the feature has a spec and slices (stages 01 → 04).
- Sole exception: genuine one-liners (a typo, a comment, a broken link). If you're weighing up whether it qualifies, it doesn't.

This rule is first because it is the one agents break most: in benchmarking, agents that read this playbook and even cited its cadences correctly still jumped straight to implementation 20 times out of 20. Coding immediately *is* the failure mode, not a way of being helpful.

---

## What this project is

{One paragraph. The product, who it's for, the headline problem it solves.}

## Stack

{Languages, frameworks, datastore, hosting. Be specific — versions where they matter.}

## Dev commands

```bash
# install
{...}

# run dev
{...}

# test
{...}

# typecheck / lint
{...}

# build
{...}
```

## Editability tiers

| Tier | Folder(s) | Rule |
|---|---|---|
| **Frozen reference** | {e.g. `alpha-build/`} | Never edit. |
| **Generated output** | {e.g. `output/`} | Patch surgically only; never rewrite wholesale. |
| **Source of truth** | {e.g. `data/`, `content/`} | Free editing, with care — these drive generation. |
| **Active code** | {e.g. `src/`} | Free editing target. |

## Folders agents must not read

- `archive/` — shipped-feature planning artefacts. Stale by definition.
- `planning/{slug}/` where the slug is not in `active_features` of `.playbook-state.yml`.

If you need archive content for an incident investigation, ask the human to surface the relevant file.

## Playbook configuration

- **Session entry point:** read `{path-to-playbook}/v0.5/AGENT-DIGEST.md` first each session — stage map, routing rules, and hard rules in one read.
- **Playbook edition:** V0.5 (`{path-to-playbook}/v0.5/`); see `.playbook-state.yml` for the verified installed release
- **Intrusion level:** nudge   *# silent | nudge | insist*
- **Cadence config:** `./playbook-cadences.yml`
- **State file:** `./.playbook-state.yml`
- **Model routing:** gated — use `{path-to-playbook}/v0.5/93-model-routing-track.md` at Plan, Build, and Verify. The normal typed action accepts the resolved project/feature preference with origin; `models` shows verified alternatives; every route states current tab, sidecar, or Conductor new-tab behavior.
- **Codex pace:** standard by default. When the human is waiting, they may append `fast` to a Build action (for example `build all fast`); carry fast pace through returned fixes and the fresh Verify handoff for that run only. Fast changes generation pace and usage, never the selected model, reasoning, tests, permissions, or safety gates.
- **Technical decisions:** ask by default. If `.playbook-state.yml → decisions.technical_decisions` is explicitly `auto_recommend`, choose and record routine, reversible engineering details with a clear best option. Reuse existing delegation; ask only for uncovered product/taste, scope, cost, credentials, external effects, destructive actions, security, and close trade-off decisions.
- **Budget floor (§11 — tune per project, never delete):**
  - _Loop guards (universal — set regardless of billing):_
    - productive-work estimate: start at 250 aggregate tool calls per substantive slice, with a separate 300-call estimate for broad final verification; scale down for small work and revise from the verification plan
    - verification capacity: account for slice tests, fresh review, diff review, commit and handoff; keep broad final verification separate and count observable worker/coordinator usage once, reporting unavailable counters without inventing them
    - max-retry: 3 occurrences of the same failure signature, then escalate
    - time checkpoint: use an adjustable 300-minute multi-slice forecast; these calls/time estimates are neither ceilings nor minimum consumption targets. Declare any selected hard deadline separately
    - no-progress halt: 3 consecutive iterations with the same failing test or no diff change → stop
  - _Cost/quota overlay (pick the row for your billing):_
    - API / per-token: per-run {e.g. $2 or 500k tokens}; session/day {e.g. $10}
    - Subscription / OAuth: no dollar cap available — the loop guards above are your quota protection; set them conservatively
  Ordinary issue builds include necessary reversible in-scope returned fixes and fresh independent verification through the selected endpoint. At each checkpoint report completed and independently verified work, remaining work, changed evidence and revised calls/time forecasts. Inherited time checkpoints, effort estimates and verification reserves report progress and plan capacity; they do not require extension approval while progress continues. Explicitly selected hard limits, actual host/provider quotas, Stop, scope/authority/safety decisions and cumulative failure/no-progress guards still bind. Protected/autonomous delivery and live qualification retain mandatory approved limits. A ceiling stop **reports in four parts** — what it was doing, progress state (done/verified/incomplete), which ceiling at what value, and typed options for the human. Restate selected hard limits at run start; this rule grants no merge, activation, new service or spending authority.

## Constraints

Always, in every project:

- **Never write a credential, token, or key into a tracked file or echo one into chat.** First check safe existing access through the intended tool/runner without exposing values. If capability is missing, request precise private setup once through environment variables or ignored local credential files and block dependent work. Never run a diagnostic that dumps the environment or the process table (bare `env`, bare `printenv`, bare `set`, `ps -ef`, `ps aux`, `pgrep -a`, `top -c`, `htop`, `/proc/*/cmdline`, `/proc/*/environ`, or any `ps` invocation that prints a command line): the host runtime carries auth values there, and raw tool output reaches the transcript before any redaction. Identify processes with `ps -o pid,ppid,pgid,comm`, `pgrep -x`/`-f`/`-P` (pid-only), or an exact selector; find a port holder with `lsof -i :<port> -t` or `ss -ltn`. §10 holds the full rule. (Security floor: `{path-to-playbook}/v0.5/00-foundations.md` §10.)

- **Discover deployment/data and exact-verifier capabilities early.** Use stage 00 Check C.2 in `{path-to-playbook}/v0.5/10-process/00-prereqs.md`. Accept sufficient scoped access; credential presence is not target proof. Retain one precise private-setup request when capability is missing, keep dependent work blocked and continue independent work. Recheck after relevant runner/VM/target/credential/tooling changes.

- **Reuse existing operation authority within its scope, target, effects and limits.** Necessary backups, isolated restore tests, scoped retries, verification-input repairs and owned-copy cleanup need no repeated approval. Preserve Stop, hard limits, quotas and cumulative failure guards. Carry provenance, evidence and pending decisions through the existing plan/verification record or pickup brief. Foundations §1 owns the boundary.

- **Prove recovery before changes affecting persistent data**, including application behavior without migrations. Follow stage 10's persistent-data recovery gate: timestamped retained backup, actual isolated restoration with scoped usability checks, and current pre-change/write coverage immediately before the change. Presentation-only deployments are exempt by default; stricter project policy holds. Migration reversal rehearsal remains separate. Use approved resource limits or obtain one concrete cost decision; preserve the retained backup when cleaning up the owned disposable copy. Backup permission grants no live restore, downtime, data loss, changed target, broader credentials, unauthorized migration or merge. Reuse valid authority for the exact already-approved recovery action; request only uncovered decisions.

- **Match the length of every written deliverable to what the task needs.** Cover the substance, then stop — no filler sections, redundant summaries, or boilerplate. Documents written here become future agents' context, so inflation compounds.

{Things specific to this project that agents must not do. Example:}

- Do not invent {domain} rules. If something is unclear, mark it as an open question.
- Do not modify `{frozen-folder}/` — it is a snapshot for regression comparison.
- {…}

## Agent file roles

- **`CLAUDE.md`** (this file) — governance: stack, commands, tiers, constraints.
- **`AGENTS.md`** — quick-start: which files to read for which task.
- **`GLOSSARY.md`** — domain vocabulary so agents don't re-derive it.
- **`DESIGN-GLOSSARY.md`** *or* **`design-glossary/`** (if UI) — the textual ubiquitous language for UI. A large glossary is split into `design-glossary/` (read `index.md` first, then the entries you need); see `{path-to-playbook}/v0.5/20-frontend-track.md`.
- **`ui-kitchen-sink.html`** (if UI) — the visual ubiquitous language for UI.
- **`frontend-design-language-guide.html`** (if UI) — the interaction language: application-level principles and surface decision rules (row vs card, drawer vs modal, history disclosure).

## UI rule (if the project has a UI)

When proposing or writing UI code, refer to elements only by names defined in the glossary (`DESIGN-GLOSSARY.md`, or `design-glossary/` when split — read `index.md` first and load only the entries the feature touches), use only styles that exist in `ui-kitchen-sink.html`, and use only surfaces and interaction patterns sanctioned by `frontend-design-language-guide.html`. If a new element, style, or pattern is needed, stop and propose an update to the relevant artefact first (for a split glossary, add a `components/<term>.md` entry and rebuild the index). If any of the three artefacts is missing, run the frontend bootstrap prompt in `{path-to-playbook}/v0.5/20-frontend-track.md` before any UI work.

## Where the playbook lives

The full playbook V0.5 is at `{path-to-playbook}/v0.5/`. The agent reads it for stage definitions, cadence rules, and the `/whats-next` skill.
