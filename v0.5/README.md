# AI Engineering Playbook — V0.5

> Read [AGENT-DIGEST.md](AGENT-DIGEST.md) first. This folder is the live public edition.

**Current release:** V0.5.12 · [Changes](CHANGELOG.md#v0512--2026-12-22)

V0.5 is a human-led, agent-assisted engineering process with 13 stages, optional tracks, project templates, local skills, deterministic checks, and an optional delivery runtime. This repository contains one edition and begins with a new public Git history.

## Start a project

Pin a public release tag in a stable local checkout. Ask an agent to invoke [`/ai-playbook-bootstrap-project`](skills/ai-playbook-bootstrap-project/SKILL.md), which runs a read-only plan before writing project files. The deterministic helper is `python3 v0.5/scripts/bootstrap-project.py PROJECT --playbook-path PLAYBOOK_CHECKOUT --project-name NAME --ui no --ci existing`; use the skill to choose options and inspect changes before applying them.

The bootstrap installs `CLAUDE.md`, `AGENTS.md`, `GLOSSARY.md`, state and cadence files, planning/archive scaffolding, and selected local skills. It records the absolute path to the pinned checkout. In project state, `playbook_version: V0.5.0` names the **edition used for migrations**; `playbook_release: v0.5.12` names the **installed release** when a clean checkout's annotated tag matches the public repository. The state also records that verified tag object and commit so later sessions can detect local checkout changes without a network request. If the tag cannot be verified, the release and proof are `null` and status says `unknown (unverified source)`. An unknown release is not evidence that the project is out of date. Application projects should use a pinned release checkout so their instructions do not change before a deliberate upgrade.

### Check understanding or simplify an answer

In releases containing the [communication commands](skills/README.md#ask-for-a-clearer-explanation),
use `/in-your-own-words` to check what the agent thinks you want or `/bro` to
simplify its last reply. In Codex use `$in-your-own-words` or `$bro`. Both
are installed by default and run only when you ask.

## Use and maintain the playbook

- The [agent digest](AGENT-DIGEST.md) routes each request to the right stage. Stage files live under [`10-process/`](10-process/).
- [`index.html`](index.html) is the interactive guide for humans. The [operating guide](50-how-to-write-code-with-ai.html) and [theory guide](60-the-theory-behind-the-playbook.html) provide more detail.
- [`skills/`](skills/) contains bootstrap, upgrade, release, model-routing, and other local skills. [`delivery/`](delivery/) holds the optional process-attested delivery runtime.
- [`92-wayfinder-track.md`](92-wayfinder-track.md) covers user-invoked discovery; [`93-model-routing-track.md`](93-model-routing-track.md) covers verified Plan, Build, and Verify route choices.
- [`templates/`](templates/) is the source for project-managed files. Agents should use the bootstrap and upgrade tools rather than hand-copying from memory.
- [`MAINTENANCE.md`](MAINTENANCE.md) describes public maintenance and release checks. [`CHANGELOG.md`](CHANGELOG.md) starts with V0.5.0.

Run `python3 v0.5/scripts/verify-playbook.py` from the repository root before a release. The verifier covers unit tests, documentation and skill conventions, links, generated manifests, and the delivery checks supported by the host.

**Conductor setup lane:** when bootstrap runs in Conductor, the bootstrap skill inspects project-specific workspace settings and presents the exact setup and run-command changes in its read-only plan before applying them. Select `--adopt-skills --conductor-setup` in that same preview/Apply when adopting the shared provisioning hook (configuration composition requires Python 3.11+). It preserves existing setup, restores the adopted inventory in Cloud, and only discovers locally. See [setup and activation](scripts/skill-provisioning.md#optional-conductor-setup-adoption); fixtures do not establish actual runtime qualification.

## Optional shadow merge trial

A project owner can [request an independent recommendation](10-process/shadow-merge.md)
even when merging deploys to production. Record the owner's initial choice
before revealing the advice. Installation and upgrades leave observation
off by default. Trial records stay private. The human performs every trial merge.

## Existing projects

Use `/ai-playbook-configure` to review and edit Plan, Build, Verify and escalated
repair defaults through guided or expert typed chat, with migration preview
and explicit Apply. QA inherits Verify unless explicitly overridden. Coordinator is display-only. Configure keeps
escalation constraints and active work unchanged. Presentation, billing,
reusable personal defaults and named presets save only to an explicitly
previewed local destination; no model launches.

Use `Edit skills` to review the five stage-owned job bindings for alignment,
specification, implementation, code review and application QA. A selected
skill must pass its source and contract checks at Apply and again at its owning
stage; a saved binding does not grant permission to run it. `Presets` and
`Load preset <name>` change only the draft. `Save defaults` or
`Save preset <name>` followed by `Apply preference` saves reusable choices to
the reviewed personal destination; project `Apply` is a separate action.

The [configuration boundary](scripts/playbook-config.md) is also the
effective-default reader for existing lane gates. New projects still use the
existing bootstrap approval gate, which can preview seeding personal defaults
or a named preset without replacing existing project configuration. Loading a
preset edits a draft; only explicit Apply changes an existing project.
Explain shows claim-specific sources, successful check dates, uncertainty and
published API rates where established. Explicit Refresh rechecks advice; ordinary
checkpoints reuse it for up to 24 hours. An unavailable saved route stays visible
until an explicit replacement or another selection is previewed. Source outages
retain the last actual successful date and do not create new recommendations.

At Plan, Build and Verify boundaries, the agent shows the effective saved route
and any supported evidence-backed advice. The human selects the route; the
stage checks live availability and identity before launch. For an approved
feature, `build one`, `build all` and `build to <slice>` control how many eligible
slices run before the next handback. An optional `fast` suffix requests Codex
fast mode for that Build and its returned fixes and fresh Verify when available.
The [model routing track](93-model-routing-track.md) and
[build guide](10-process/07-implementation-tdd.md) contain the gates and limits.

Matt's pinned v1.3.2 skills use `GLOSSARY.md`. Existing projects should run
the [upgrade skill](skills/ai-playbook-upgrade-project/SKILL.md) to preview
managed glossary migration and preserve local edits; new projects receive the
current filename at bootstrap. `/matt-retro` and gstack's `/retro` are separate
commands. The bundled pstack-derived skills return explicit `playbook_result`
outcomes and next stages for agent handoffs.

Projects already using a private V0.4.2 checkout should use the tested [transition guide](skills/ai-playbook-upgrade-project/MIGRATIONS.md) to adopt a public V0.5 release without overwriting their content. Projects still on V0.3 first use their private migration bridge. No earlier edition source tree is distributed here.

## License and attribution

Original public work is under [Apache-2.0](../LICENSE). The adapted upstream skills carry their own `NOTICE` files; retain those notices when redistributing.

## Explicit project skill inventory

The [project provisioner](scripts/skill-provisioning.md) previews, installs, checks, and
recovers eleven complete reviewed upstream skills from an available verified
release. Explicit retention preserves committed project customizations, while
replacement and recovery protect later edits and unknown content. Activation is
explicit. Bundled files
and passing fixture tests do not establish actual runtime qualification;
bootstrap/upgrade can deliberately adopt the portable inventory in their existing
preview/Apply gate. That records exact provenance and discovery policy without
activating local duplicates or changing saved choices. Automatic host setup and
actual runtime qualification remain pending.
