# Playbook changelog

## Unreleased

- [Shadow merge review](10-process/shadow-merge.md#review-a-large-or-multi-issue-change)
  now covers each issue, shared changes and the combined deployment before
  recording one private assessment. A disposable exercise checks coverage
  and interruption handling.

*Why — Large changes:* One host page can omit files, and individually safe
edits can conflict when deployed together.

- The setup rollback test now checks real file access before simulating a failed
  write. Setup itself is unchanged.

*Why — Runner permissions:* Some non-root accounts can still write to read-only
files. The test missed this and stopped the full verifier early.

## V0.5.14 — 2026-12-29

This release helps agents detect unfinished Cloud setup and missing skills before work begins.

- **Check startup.** Both agent templates require the setup result and a [read-only inventory check](scripts/skill-provisioning.md#before-work-in-cloud). Projects with a managed wrapper can also check its whole-command receipt against the current workspace and release.
- **Preserve installed files.** An optional [cleanup step](scripts/skill-provisioning.md#protect-installed-skills-during-cleanup) protects managed paths in a standalone Cloud clone. Preview the paths before applying it.
- **Upgrade deliberately.** Refresh the adopted launcher, reconcile customised instructions and check that any receipt writer records the workspace ID. Local discovery and upstream skill versions are unchanged.

*Why — Cloud startup:* An agent can open before setup finishes, and a later cleanup can remove skills even after a successful installation.

## V0.5.13 — 2026-12-22

This release adds two commands for checking your agent's understanding and simplifying its answers.

- **Check understanding.** Use `/in-your-own-words` in Claude Code or `$in-your-own-words` in Codex to restate the goal, problem and assumptions before work starts.
- **Simplify an answer.** Use `/bro` or `$bro` to restate the last reply in plain English while keeping risks, uncertainties and decisions visible.
- **Install once.** Bootstrap and upgrade install [both commands](skills/README.md#ask-for-a-clearer-explanation) by default. They run only when requested. Setup flags [existing copies](skills/ai-playbook-upgrade-project/MIGRATIONS.md#communication-commands) for review and preserves customisations.

*Why — shared understanding:* A short restatement can catch a misunderstanding
before work starts or make a technical answer useful to the person deciding.

## V0.5.12 — 2026-12-22

This release adds an optional trial for comparing independent merge advice with human decisions and production outcomes.

### For projects

- **Independent decisions.** In a [shadow merge trial](10-process/shadow-merge.md),
  a fresh read-only reviewer records a recommendation before the owner
  decides. The owner records an initial choice before seeing the advice.
  Report safety findings immediately. A human performs every trial merge.
- **Scope.** Start with descriptive spelling fixes and isolated test additions.
  Owners can explicitly include application changes on branches that publish
  on merge. Check customer impact, affected tests and recovery from failure.
  Payments, permissions and migrations still require human judgement.
- **Private scorecard.** Compare three prior weeks with up to 28 days of
  observation. Track unsafe recommendations, unnecessary referrals, incidents,
  interventions and AI usage by work type. Follow each merge for seven days.
  Keep trial records outside the repository.
- **Upgrades.** The trial stays off until the owner opts in. Preview the
  [upgrade](skills/ai-playbook-upgrade-project/SKILL.md) and preserve local
  edits and earlier records. Older experimental controls pause until the
  owner confirms scope and deployment settings. The migration edition
  remains V0.5.0. Bundled skills and live merge permissions are unchanged.

### For maintainers

- The [offline check audit](../bench/shadow-merge/CHECKS.md) distinguishes
  a missing required job from a proven optional skip. Run the
  [disposable exercises](../bench/shadow-merge/README.md) to test the
  reviewer, including protected work and incomplete evidence. Never use
  project data in the exercises.
- The compatibility check compares the approved configuration with fresh
  operator observations. Verify access and isolation separately. Use the
  [worked scorecard](../bench/shadow-merge/SCORECARD.md) to practise
  accounting for retries, corrections and safety warnings.

*Why — independent judgement:* Seeing the recommendation first can influence
the owner's decision. Recording both choices separately makes disagreement
visible. Following the released change can reveal risks both reviewers missed.

## V0.5.11 — 2026-12-21

This release speeds up offline configuration, restores OpenAI API price estimates and strengthens checks for saved skill choices.

### For projects

- **Offline configuration.** Look up installed skills once across five jobs
  when resolving defaults. Check again on the next request. Load the HTTP
  client only when fetching model evidence. In a [local test](../bench/test-runtime/CONFIGURATION-PERFORMANCE.md#startup-in-isolation)
  with a warm cache, median offline resolution fell from 214 ms to 164 ms.
- **API pricing.** Read the Standard short-context input and output rates
  when OpenAI lists short and long prices in the same cell. Withhold
  ambiguous estimates. Subscription billing and model defaults are unchanged.
- **Claude suggestions.** When available, task advice now suggests Sonnet
  5.6 and Opus 5.6 in the same roles as 5.5. Saved choices stay in place.
- **Upgrades.** Existing projects stay on their chosen tag until upgraded.
  This patch keeps the Matt Pocock, gstack and pstack versions from V0.5.10.
  The edition identifier for migrations remains V0.5.0.

### For maintainers

- [Rehearse skill upgrades](../bench/review-cases/UPGRADES.md) in disposable
  projects. Check saved choices after cancellation, Apply and changes to an
  approved skill. Verify local edits survive, a second install makes no
  changes and recovery restores the original files.
- Check skipped tests at all 56 positions in the two CI log fixtures.
  The [18-review comparison](../analysis/2026-12-21-review-wording.md)
  supported keeping the stage 08 checklist unchanged.
- Run Python 3.9 and zsh compatibility tests in full edition CI. Exercise
  offline configuration in fresh processes and isolate tests that need
  an untagged checkout. Record each eligible feature once in the
  [timing history](../bench/test-runtime/REVIEW-LEDGER.md).

*Why — correctness:* OpenAI began showing two context prices together.
The previous reader could no longer confirm any of the four reviewed
models’ Standard rates. Both price labels and their order must agree
before the playbook uses a short-context rate. Anthropic also replaced
the Sonnet and Opus entries in its model selection guide, so the old
suggestions could no longer be confirmed.

*Why — maintenance batch:* Offline configuration repeated the same work.
The original tests also missed a simulated save after cancellation and
54 invalid results in a deliberately weakened collector. The new checks
catch both faults without changing the review checklist.

## V0.5.10 — 2026-12-14

This release protects project settings during upgrades, checks Cloud QA targets before changing data and makes security review independent of external skills.

### Before you upgrade

- **Cloud QA users** need a version 2 readiness profile and a
  [project guard](delivery/README.md#project-guard-protocol). Verify the actual
  isolated target and run admission again. Version 1 evidence no longer qualifies.
- **Managed gstack users** should keep the prior release, runtime and journals.
  [Preview the upgrade](skills/ai-playbook-upgrade-project/MIGRATIONS.md#managed-gstack-111120)
  and reconcile local edits. Upstream uninstall can delete edited files.
  Use the Playbook provisioner for installation and recovery.
- **All projects** stay on their existing release until they deliberately
  upgrade. The edition identifier remains V0.5.0. Automatic upgrades support
  V0.4 and V0.5 projects with a recorded template base.

### What changed

- **Project settings.** Bootstrap, upgrade and status refresh preserve adjacent
  fields, comments and template records. Invalid cadence rules and stale
  approvals stop the update. Active work takes priority over reminders.
- **Review and shipping.** Stage 08 requires independent security evidence
  even without an external reviewer. Managed gstack 1.111.2.0 retires the old
  security notice. Both hosts require explicit invocation of `gstack-ship`
  and a check that the intended skill owns the command.
- **Cloud recovery.** Bind data operations to the verified target, workspace
  and run. Recover owned services after interruptions and protect evidence
  from other runs.
- **Model routing.** Plan, Build and Verify keep GPT-6.2 Sol. New escalations
  use GPT-6.3 Astra at high effort. Browser QA can use a separate model such
  as GPT-6.1 Terra. Existing approvals retain their recorded choices.
- **Maintainer checks.** Consolidate the glossary, validate documentation
  links and command names, and run benchmark tooling tests in CI. Reuse
  discovery results within one configuration read and recheck before writes.
  Refresh model guidance and pricing checks before each release.

*Why — correctness:* A settings refresh could hide active work or overwrite
project choices. A mislabeled Cloud target could receive data changes.
Security review also needed to work after the upstream skill disappeared.
A provider change removed the previous model recommendation and broke
price extraction. Choosing by discovery order could send routine tasks
to a more expensive model.

*Why — maintenance batch:* The managed gstack update follows the new command
names, keeps upstream notices with each copy and preserves local edits
through the Playbook journals.

## V0.5.9 — 2026-11-19

This release updates Matt Pocock’s skills to v1.3.2 and gstack to v1.101.0.0.

- **Safer issue tracker setup.** Setup checks that it is using the intended
  repository, which matters when you work in a fork. It previews changes,
  keeps your existing label names and tracker settings, and creates only the
  labels that are missing. When the tracker supports it, new tasks link back to
  their parent issue and show which tasks must finish first.
- **One clear debugging route.** Use Matt’s `/diagnosing-bugs` to reproduce a
  problem and find its cause. If the skill is unavailable, follow the Playbook’s
  Debug steps. This also applies to timing-sensitive test failures found in
  review.
- **More predictable gstack upgrades.** Claude and Codex use the helpers shipped
  with the Playbook release. The upgrade preview shows any retired
  `/investigate` copies and flags customized copies for review. You start
  `/land-and-deploy` explicitly.

If your project is pinned to an older Playbook release, preview and apply an
upgrade to v0.5.9 to get these changes. If Configure reports that the source for
a saved skill choice changed, preview and reselect that skill.

*Why — maintenance update:* The newer skills better respect project tracker
settings and give Claude and Codex a consistent path for debugging and upgrades.

## V0.5.8 — 2026-11-18

This patch adopts GPT-6.2 Sol for Plan, Build, and Verify and clarifies Conductor workspace setup and startup qualification.

- Use GPT-6.2 Sol/high for Plan and Verify, including QA and escalated-candidate
  verification, and GPT-6.2 Sol/medium for Build. Bootstrap seeds these defaults,
  and the upgrader migrates exact legacy default blocks. Custom routes and
  existing delivery approvals keep their recorded choices.

*Why — adopt the current Sol model:* OpenAI now lists GPT-6.2 Sol in Codex
  with the reasoning efforts used by the Playbook.

- Document optional workspace display names, route-specific setup prerequisites,
  safe consumer receipt preparation and actual host binding before qualification.
  Add deterministic metadata regression coverage through the existing launcher
  and composed sh/bash setup commands, preserving child failure and adopted state.
  Consumer wrappers require deliberate repair/adoption; existing pins stay fixed.

*Why — keep evidence claims precise:* successful installation alone cannot
  establish that the host ran the complete setup command automatically in the
  intended workspace.

## V0.5.7 — 2026-11-14

This patch shows how to start explicit alignment skills after choosing a Plan model and records bounded startup qualification.

- After Plan selection, show the verified host command for an explicit-only
  alignment skill and offer manual alignment where the selected route allows it.
  After adopting this update, reselect any saved Playbook Stage 01 binding
  through Configure's preview and Apply flow if its source fingerprint changed.
  Resume an approved execution with its retained binding and pinned source.

*Why — make the next action clear:* selecting a planning model can leave the
  user waiting for alignment while the skill is waiting for explicit invocation.

- Record V0.5.6 installed-consumer checkpoint adoption, five-gate live startup
  acceptance, both-host bounded skill behavior and preservation evidence.
  Keep native-dispatch, restart, historical-failure and private-deployment limits
  explicit; close only this feature's planning and retrospective.

*Why — preserve the tested support boundary:* release tests alone cannot prove
  runtime discovery, and explicit-only catalog omissions must be assessed against
  the previously accepted invocation policy.

## V0.5.6 — 2026-11-08

This patch clarifies ordinary build checkpoints, preserves upgrade certification during review, and records the November upstream comparison.

- Start ordinary substantive slices at an adjustable 250-call estimate, broad
  final verification at a separate 300 calls, and multi-slice work at a
  300-minute forecast. Report evidence and revised forecasts at checkpoints;
  preserve explicit hard limits, protected ceilings and cumulative failure guards.
- Review inherited estimates, retained caps and ambiguous legacy instructions
  during bootstrap/upgrade. Preserve project customizations through existing
  merge/adoption boundaries and retain prior release proof on unresolved review.
  Cover pristine bootstrap, conflicting instructions, reviewed conversion,
  deliberate cap retention and idempotent public upgrade with CLI regressions.

*Why — keep productive work moving while preserving owner decisions:* small
  inherited examples can be mistaken for stopping limits. Clear estimates and
  explicit migration review prevent silent cap conversion; unresolved template
  conflicts must retain the prior certification until review is complete.

- Record the November released-source comparison and current installed-source
  audit, including command retirement, invocation differences, dependency closure
  and exact-source incompatibility. Retain all adopted pins and manual fallbacks.

*Why — maintenance batch:* newer sources change workflow ownership and host
  behavior. Recording those differences and the next due date keeps upgrades
  deliberate without presenting source inspection as runtime qualification.

## V0.5.5 — 2026-11-02

This patch preserves completed skill installation history during repeated setup and clarifies Cloud startup activation. Actual Cloud qualification remains a separate acceptance gate.

- Preserve completed host transaction journals during unchanged install and
  recovery replay. Validate all hosts before returning; interrupted work and
  missing managed files still follow the existing recovery and repair paths.

*Why — avoid unnecessary setup writes:* replaying an already completed
  installation rewrote an identical group record and changed its directory
  metadata even though no skill needed updating.

- Correct the Cloud setup configuration source: use the organization's repository
  Setup script field and verify activation separately from local tracked TOML.

*Why — prevent an inactive startup hook:* a checked-in setup command alone does
  not configure Cloud startup. Current host documentation distinguishes these
  settings; historical qualification evidence remains scoped to its tested route.

## V0.5.4 — 2026-11-01

This release completes the selected pinned skill inventories and adds supporting-file repair and source relocation for adopted Cloud setup. Live Cloud qualification of the expanded inventory remains pending.

- Check and repair the complete supporting-file inventory for adopted local
  skills during Cloud setup. Relocate source references with recorded pristine
  bases and three-way merges, and repair missing delivery files under their lock.
  Journal files, bases and state together; preserve conflicting edits and links.

*Why — a skill entrypoint alone is insufficient:* missing references and stale
  source paths can leave installed skills unusable. Setup now checks owned support
  before reporting completion; host discovery and behavior still require live proof.

- Add explicit gstack inventory adoption and Cloud startup replay. Publish selected
  Codex and Claude endpoints from verified off-discovery runtime support, preserving
  source/adapted identities, explicit invocation and unsupported safety notices.
  Repair missing managed files, preserve conflicts and retain recovery history.
  Coordinate both hosts through one durable rollback target, preserve repair history,
  and reject ambiguous duplicate names before publication. Verify rollback runtime support,
  and bind helper interpreters to packaged Bun through verified launchers.

*Why — connect package proof to startup availability:* runtime preparation alone
  creates no discoverable skills. Host activation is now separately checked and
  adopted; actual discovery and behavior remain unverified until live qualification.

- Prepare pinned gstack runtime inputs and frozen native builds through the
  existing provisioner CLI. Keep complete source/build trees outside discovery,
  verify warm caches file by file, and preserve conflicts and earlier repair trees.

*Why — make runtime readiness independently verifiable:* a source package or
  setup marker cannot prove dependency and binary completeness. Runtime-only
  reports retain unverified discovery and behavior until host qualification.

- Record the pinned gstack source archive, complete helper/reference inventory,
  exact document generator and selected host outputs. Verify archive integrity
  before extraction and reject unsafe aliases or redirected publication paths.

*Why — replace setup-marker trust with package evidence:* source files, generated
  host names and runtime readiness are different contracts. This first package
  proof covers source generation and validation; host activation has its own
  checks, and actual Cloud discovery remains pending.

- Bundle all twenty current registry Matt skills at the existing v1.3.1 pin,
  including complete supporting files, source-observed dependencies and unchanged
  invocation controls. Preserve `pr`'s nested credits and attribution file through
  strict metadata validation. Repair wholly absent managed directories on explicit
  install while preserving other skills and the previous recovery target.

*Why — replay the complete selected inventory:* the eleven-skill bundle omitted
  registered workflows and rejected `pr`'s attribution metadata. A missing managed
  directory was also treated as an unknown edit. Disposable-consumer checks cover
  installation, repair and retained changes; runtime discovery and Cloud lifecycle
  qualification remain separate evidence.

- Record V0.5.3 published-release consumer CLI qualification: exact adoption and
  acquisition, offline cache replay, proof refusal and retained-customization
  recreation. Close the release follow-up while distinguishing locally simulated
  Conductor dispatch from actual consumer Cloud/runtime evidence.

*Why — finish the release evidence:* a published annotated tag now supplies the
  provenance that maintainer-candidate tests could not establish. Preserve the
  measured support limits and the unchanged-preview requirement on repeat Apply.

## V0.5.3 — 2026-10-27

This release bundles reviewed project skills with portable adoption and exact-release recovery, and records the qualified maintainer runtime routes.

- Close the shipped provisioning feature, preserve its runtime evidence in durable
  documentation, and record its retrospective and field report. Prepare the
  exact-published-release consumer qualification without claiming it has run.

*Why — complete the release handoff:* future maintainers need current support
  limits and a reachable qualification procedure after the build plans are archived.
  Consumer qualification remains a release follow-up until actual execution.

- Record the selected maintainer Cloud and local qualification on 2026-10-26.
  Fresh/recreated Claude Code and Codex checks pass through the explicit Cloud
  Setup setting, including retained customization and reviewer refusal/fallback.
  Enable the human-approved durable setting and record its readback and guard
  checks. Local exact/newer/customized loading, absent-project refusal, duplicate
  precedence and retained-selection drift checks preserve personal state and the
  Cloud pin. Retain source-loading limits and the deferred consumer release test.

*Why — make rollout claims match actual runtime evidence:* explicit source
  selection and fail-closed checks support the selected maintainer paths without
  claiming default project precedence, branch-TOML-only startup or consumer
  provenance from candidate runs.

- Isolate content conflicts in not-yet-installed project skills during
  installation; later edits to installed skills still refuse and keep recovery
  history. Preserve withheld
  directories, install every unaffected complete skill, and record only managed
  skills in partial-installation history. Repeat partial installs without writes;
  retain rollback and later-edit protection. Cloud setup wires installed skills
  and names withheld aliases with their repairs while install/check/setup remain
  incomplete with exit 2. Local setup remains read-only.

*Why — keep unaffected capabilities available:* the human selected per-skill
  isolation on 2026-10-25 so one unretained project edit cannot prevent a fresh
  workspace from installing unrelated skills. Partial file availability grants
  neither a review pass nor runtime qualification; the dated report above records
  the separately completed maintainer gates.

- Add opt-in Conductor setup composition to inventory adoption's existing
  preview/Apply, preserving prior commands, exports, comments and settings.
  Dispatch on the host environment, verify adopted launcher/bundle identity,
  restore exact releases only in Cloud, and keep local discovery non-mutating.
  Wire whole-directory Claude aliases beside canonical Codex skill directories,
  preserving metadata/support/notices and reporting unknown or linked conflicts.
  Add a distinct maintainer-candidate hook without consumer bootstrap/state.
  The hook needs Python 3.9+, matching Conductor Cloud's current interpreter.
  Withhold only conflicting aliases, name a missing local source with an explicit
  recovery that local setup then reuses, refresh an unmodified hook on inventory
  re-adoption, show the composed setup in preview, and ignore maintainer setup
  output so the candidate checkout and public-content gate stay clean.

*Why — repeat the adopted setup safely:* fresh workspaces need a reachable,
  reproducible inventory while local workspaces retain their selected sources.
  Deliberate composition and rollback preserve project ownership; directory
  wiring remains separate from actual runtime qualification and stage authority.
  One alias conflict or a teammate's different source path must not disable
  other discovery routes or leave a repair the hook itself cannot follow.

- Add deliberate portable inventory adoption to bootstrap/upgrade's existing
  preview and Apply. Bind exact release proof, bundle and launcher hashes;
  preserve settings, job bindings, local sources, setup and customizations.
  Required review and failed computation withhold the new adoption/stamp.
  Keep local discovery as policy and local activation explicit. Exclude runtime
  bytecode from bootstrap skill copies so cache events leave consumer state stable.
  Verify an existing delivery pack through its full manifest-owned validation
  instead of reinstalling identical bytes. Keep pending operations incomplete
  until supported repair; preserve file bytes, modes and mtimes on healthy repeats.
  Refuse linked project state before inventory Apply or rollback writes while
  retaining read-only preview and exact-source proof checks.

*Why — deliberate portable setup:* recreation needs a reachable exact-release
  launcher and a reviewed inventory choice without copying personal source paths
  or silently changing the Cloud pin. Preserving certification on failure and
  ignoring source caches makes repeat setup reflect intentional project changes.
  Validated no-write delivery checks preserve installed metadata without weakening
  drift detection or hiding an interrupted operation.
  A readable linked proof does not authorize changing its external target;
  mutating adoption requires explicit restoration of regular project state.

- Reject nonregular launcher-output and adoption-proof endpoints before reading
  them. Return actionable JSON for FIFOs, preserve their filesystem records,
  and retain regular-file export, proof parsing and linked-proof behavior.

*Why — bounded recovery refusal:* a FIFO without a writer previously blocked
  the recovery interface indefinitely instead of reporting a repair. Checking
  effective file types preserves user-owned endpoints without adding an
  acquisition timeout policy or changing release authority.

- Recover a missing configured Playbook source from exactly the adopted release,
  annotated tag object and commit. Add an explicitly exported portable launcher,
  verified offline reuse and opt-in acquisition into a separate cache before
  invoking the existing provisioner. Preserve settings, adoption and conflicting
  source or project edits; default discovery never downloads. Bootstrap/host
  integration is included in this release; runtime claims remain bounded by the
  dated maintainer report and pending consumer qualification.

*Why — reachable exact recovery:* another machine's saved checkout path must not
  prevent access to the adopted bundle or silently choose a newer release.
  Reusing the existing proof and provisioner keeps recovery separate from
  upgrades, customization ownership and stage authority.

- Make local source discovery the provisioner's default action. Report exact,
  newer, customized, missing, duplicate and unknown sources, file differences,
  saved job routes and explicit repair choices without changing local skills
  or settings. Reuse Configure's exact-source binding and stage-owned selection
  rules; project activation remains explicit and preserves the Cloud pin.
  Keep cyclic, dangling and unreadable sources visible and isolate their
  failures to the affected capability. Bound reads to complete skill directories
  and suppress Git fsmonitor helpers during source observation. Propagate
  supporting-directory traversal failures instead of reporting partial file
  sets as unblocked customizations. Actual
  invocation and runtime claims are limited to the separately recorded maintainer
  matrix; source classification alone grants no qualification.

*Why — safe local coexistence:* repeatable Cloud provisioning must not replace
  a user's existing skills or silently resolve conflicting copies. Discovery
  separates source observations from eligibility and makes deliberate selection
  possible without introducing another approval or version resolver.

- Preserve explicitly retained, committed project skill customizations through
  inventory replacement and recreation. Add previous-installation recovery,
  journaled interrupted-replacement repair, precise conflicts for later or
  unknown edits, and explicit stage-owned fallback reporting. Keep installation
  completeness separate from recovery, discovery, and source qualification.
  Retrying interrupted recovery preserves its original destination and source,
  including rollback of an interrupted install.

*Why — recoverable project ownership:* safe repeat setup needs to distinguish
  managed material from deliberately retained project bytes, and restoring a
  previous installation must preserve work made since replacement. Local
  recovery evidence and portable retention choices make those boundaries
  inspectable without automatically committing or publishing user edits.

- Add explicit project-skill preview/install/check commands and an offline,
  registry-derived bundle of eleven complete reviewed Matt Pocock skills.
  Preserve supporting material, dependency closure, invocation metadata,
  licenses, conflicting files, and repairable initial installation. Keep
  consumer release proof separate from maintainer candidates and runtime
  qualification; automatic setup and deliberate consumer adoption are covered
  by the later integration entries above.

*Why — repeatable project inventory:* fresh workspaces need the reviewed skill
  material without relying on a developer's global install or a second upstream
  download. Explicit activation and integrity checks make this possible while
  preserving existing sources and stage authority.
- Close the shipped capability/authority feature's planning record and retain
  its retrospective, review exception and CI environment repair evidence.

*Why — feature closeout:* remove completed planning from the active-work index
  without losing the decisions, failed attempts or limits of the accepted proof.

- Preserve the selected Python installation on PATH for privileged CI commands
  and their subprocesses, including delivery and checkpoint qualification.

*Why — CI interpreter discovery:* newer hosted runner images no longer provide
  Python 3.12 on sudo's default PATH. Starting the parent verifier by absolute
  path did not make that interpreter available to its generated worker commands.
  An executable workflow regression now covers the reset-PATH boundary.

- Discover deployment/data access and exact-verifier authentication during
  planning; reuse existing authority for necessary scoped preparation, retries
  and owned-copy cleanup. Require actual isolated restoration and current
  pre-change/write coverage when persistent data is at risk, including behavior
  changes without migrations. Keep cost, downtime and live recovery decisions
  explicit, preserve retained backups, and carry bounded evidence through handoffs.

*Why — capability and authority:* late access surprises and repeated prompts
  delayed authorized work, while unconditional rollback guidance blurred the
  permission boundary. Separate capability proof from existing authorization
  and demonstrate recoverability before the live change.

- Clarify stage 01 recovery when the configured playbook path is missing:
  verify an alternative checkout against the pinned release, run its saved
  binding helper, evaluate the applicable skill with bounded discovery, and
  report the chosen route before alignment. Keep an explicit or evidence-backed
  manual route subject to the same human decision
  and confirmation gates.

*Why — alignment fallback:* a missing filesystem path was treated as a reason
  to start manual grilling before checking the relevant skill route. Separating
  source, capability, and user choice makes the decision traceable.

- Distinguish the V0.5.0 edition migration stamp from the verified installed
  release in bootstrap, upgrades, status, and stage 00. Keep the release unknown
  when a clean exact public tag cannot be proved, and store the verified tag
  object and commit for offline warm-path drift detection. Preserve existing
  project customisations and same-edition migration behavior. State validation
  requires the release and both proof hashes together, so an unproven tag name
  cannot appear as an installed release.

*Why — edition and release identity:* comparing the fixed edition stamp with a
  newer changelog release made current projects appear outdated. Separate
  labels and verified provenance make patch-release upgrades and unknown
  sources clear without inventing a release.

## V0.5.2 — 2026-10-13

This release retains verified checkpoint and guidance gains with bounded native failure evidence.

- Accept the measured checkpoint/guidance improvements after complete reference
  qualification and independent correctness review. Retain the 512-object
  fixture threshold and stop further performance experiments; preserve the
  four unmet original speed targets in the public measurement summary.

*Why — maintainer acceptance:* the maintainer chose to ship the verified gains
  rather than require more optimization. Correctness, safety, privacy and final
  release checks remain mandatory; no unmet target is relabelled as passed.


- Decline optional standalone capture when the public unittest stdlib path
  query or directory/source symlink check is unavailable. Native error handling,
  passing guards and reports continue with empty, unknown failure evidence.

*Why — unittest path availability:* an optional trust path check could raise
  before native tests ran. Narrow availability handling declines observation
  before owned hooks without replacing public sources or catching test failures.

- Decline optional subprocess exception evidence when its approved public source
  path, read or compilation is unavailable. Preserve native test execution and
  reports, fixed builtin labels and available native integer return-code proof.

*Why — subprocess source availability:* optional source reads could abort a
  native suite before test loading. Narrow availability handling leaves
  unsupported subprocess metadata unknown without substituting other sources.

- Read fixed builtin labels through the native raw module dictionary slot.
  Decline standalone observation when public unittest source metadata is
  missing, unsupported or unavailable, and require live source agreement.
  Native suites still run and report unknown evidence without result registration.

*Why — module metadata:* module dictionary getters and absent source filenames
  changed native startup and test outcomes. Trusted raw reads and an explicit
  evidence decline preserve native execution without inspecting user metadata.

- Classify detailed failure metadata with fixed builtin labels and source-checked
  native subprocess exceptions. Rebound aliases and unsupported classes stay
  unknown; only an exact native subprocess exception with a plain integer
  return code supplies that field. Checks run at explicit capture entry and
  require live agreement, without querying thrown custom-object metadata.

*Why — exception classification:* a mutable stdlib alias could authorize a custom
  exception label and return code. Source equivalence preserves native positive
  evidence without claiming historical provenance or universal object isolation.

- Capture standalone benchmark failures through the profiler's owned result
  constructor and formatter, preserving native callbacks and conditional cleanup.
  Share bounded metadata extraction with serial capture; initialize standalone
  source checks explicitly after worker timing starts and serial imports after
  startup eligibility. Report process exit separately from suite success, and
  retain unknown phases when effective native dispatch cannot be proved.
  Finite native controls cover ownership, binding and metadata privacy; source
  equivalence and two native frame reads do not establish arbitrary-object,
  saved-callable, audit or concurrent compatibility or performance qualification.

*Why — standalone evidence lane:* native callback interposition changed observable
  behavior; owned construction and formatting retain safe failure evidence while
  leaving callback attributes intact.

- Retain source-bound failing unittest identities and actual traceback locations
  from native serial verification through temporary failure callbacks, preserving
  existing startup customization, draining output in bounded byte chunks and
  excluding assertion values, raw output or failed-run command attribution.

*Why — serial evidence lane:* an unsuccessful qualification preserved its exit
  code but discarded the evidence needed to identify the failing boundary.

- Stage the full privileged qualification verifier in an owned detached
  worktree of the same revision and tree. Preserve real permission-denial tests,
  native failures, clean-state and cleanup gates; include source checks and
  staging in total elapsed time.

*Why — full qualification execution:* capability-restricted test children must
  reach their unchanged CLI source while denied fixture artifacts remain denied.

- Add opt-in final checkpoint qualification after both required CI jobs, with
  three alternating complete measurement pairs, separate native diagnostics,
  actual runner facts, and a full release verifier without skip flags.

*Why — checkpoint qualification lane:* repeatable evidence on a frozen candidate
  distinguishes actual reference target results from preliminary VM timings.

- Replace repeated default-ignorable range scans with equivalent immutable
  character lookup; preserve normalization order and fresh guidance admission.

*Why — Unicode lane:* repeated character classification adds guidance verifier
work; a complete preliminary VM pair improves while every original test remains.


- Record the stopped guidance experiment after independent caller-ownership
  failures; retain the accepted source and all original qualification gates.

*Why — guidance experiment:* passing ordinary tests cannot justify retaining
proposal reuse that shares caller state or returns a stale revision.


- Record the rejected checkpoint validation-reuse experiment and retain the
  existing persistence implementation after complete-file timings show no
  material combined benefit and a coordinator regression.

*Why — checkpoint experiment:* whole-file evidence prevents retaining extra
  admission and hook machinery without a measured verification benefit.

- Restore complete recovery fixture seeds from immutable class/process-owned
  templates to their original reserved paths before sequential tests. Preserve
  approved URLs, checkpoint bytes/history, independent object storage and
  existing within-test fresh resets and matrix publication/reload checks.

*Why — checkpoint seed lane:* repeated initial history construction adds work
  before the same recovery scenarios. Same-path independent copies remove that
  setup cost without changing the immutable approval or tested boundaries.

- Repack exclusively owned, sequential recovery/coordinator fixture remotes
  in the foreground at a measured loose-object threshold before transport
  clones. Configure receiving maintenance safeguards locally and retain every
  real publication, clone and reload.

*Why — checkpoint fixture lane:* accumulated loose objects made transport
  clones repack the same history repeatedly. Owned, quiescent maintenance
  reduces complete-file costs while preserving history and writer-race coverage.

- Extend the delivery profiler with opt-in worker Git diagnostics, complete
  process wall times, fixed-checkout guidance measurements and serial verifier
  attribution. Offer an optional reference-runner baseline after both required
  CI jobs, retaining their existing workloads.

*Why — checkpoint measurement lane:* fixture costs and process overhead need
  reproducible attribution before performance changes can be accepted without
  weakening persistence or matrix coverage.

- Remember the human-confirmed merge email privacy setting in root `AGENTS.md`
  for the exact repository/account pair. Require matching GitHub target and
  merging identity, invalidate on revocation or a disabled-setting report,
  and retain per-checkout noreply configuration and every new main commit check.
  Permit only the two exact public record fields through the privacy checker;
  retain all other marker, path and email checks with regression coverage.

*Why — maintainer merge lane:* repeated confirmation of an unchanged human
  statement interrupted merges without strengthening commit identity checks.
  A bounded, provenance-bearing record avoids repeated prompts while preserving
  privacy and review gates.

- Reuse one live installed-skill inventory scan and each job's route options
  during a public configuration read; compute defaults only when no
  saved skill selection exists. Reuse the validated local
  checkpoint snapshot and its immutable commit payload when writing
  the next Git control commit. Use the standard JSON encoder for canonical
  values with ASCII keys and no floats. Keep fresh scans between calls and
  fresh admission checks during replies, along with the
  Git compare-and-set, remote target, and post-push lineage checks.

*Why — verification lane:* repeated inventory walks and a second local Git
  read and repeat parsing inside checkpoint writes consumed time without adding
  a new decision boundary. The push lease still rejects remote
  movement, and the existing checks still guard mutable inputs and
  concurrent writes; the canonical encoder retains its exact fallback for
  Unicode key ordering and ECMAScript number rendering.

- Keep the full in-process matrices for model advice, guidance, configuration
  recovery, personal presets, and skill publication while sampling representative
  CLI cells with direct library parity checks.

*Why — verification lane:* thousands of subprocess launches repeated the same
  matrix assertions that already run through the library boundary. Sampling
  preserves CLI integration checks and error-path coverage while cutting the
  public verifier's dominant per-cell process cost.

- Forward `--jobs` from the top-level verifier to the delivery verifier when
  parallel execution is requested; keep the default single-process command.

*Why — verification lane:* the top-level verifier already sharded public tests,
  but continued to run the delivery suite serially even when the caller asked
  for concurrent file shards.

- Separate configuration and interim checkpoint fixtures from their test classes
  so imported subclasses no longer inherit unrelated tests. Keep all existing
  test method definitions and fixture behavior.

*Why — verification lane:* unittest discovery was running the same public tests
  111 extra times and delivery tests 14 extra times, inflating gate time and
  confusing failure reports without adding distinct coverage.

- Split the reviewed guidance tests into three balanced unittest file shards and
  move their shared fixture into a non-test module. Preserve all 154 test methods,
  their assertions, and direct execution of each shard.

*Why — verification lane:* a single long file fixes the minimum wall time of
  the three-worker public CI suite. Balanced shards let the existing scheduler
  use its workers without reducing coverage.

## V0.5.1 — 2026-10-09

Guided configuration, evidence-backed model advice, skill bindings, safer upgrades, and updated skill integrations.

- Keep both required PR CI jobs while routing editorial-only README and release
  metadata changes through focused content and generated-file checks. Run the
  full edition suite for agent instructions, process/skill docs, code, and CI.

*Why — CI lane:* required checks cannot disappear on a protected branch, but
  a README or changelog-only PR does not need the entire public test suite.
  Conservative path classification and fail-closed defaults keep functional
  playbook changes on the full gate; final releases still run the full verifier.

- Add explicit `playbook_result` mappings to the five pstack-derived skills,
  including qualified explanations, blocked evidence, draft harnesses and
  complete maintenance audits. Park optional prevention and benchmarking ideas
  in a separate exploration scope.

*Why — correctness lane:* callers need an unambiguous terminal handoff without
mistaking a completed report for review acceptance or permission to update state.
The adapters retain their evidence requirements, scope and upstream provenance.

- Adopt Matt's released v1.3.1 source contract and a pinned installer recipe.
  Rename the domain glossary convention to GLOSSARY.md; migrate managed project
  content, pristine bases and provenance with interruption recovery. Preserve
  user-owned maps and collisions for reviewed migration. Add glossary delivery
  protection, retire the removed conflict skill, and integrate optional PR and
  environment-retro practices under existing stage authority. Ship Matt's full
  pinned workflow as `/matt-retro`, preserving gstack's separate `/retro` command.

*Why — correctness lane:* newer Matt consumers read only the glossary filenames.
A pin-only upgrade could hide existing vocabulary. Coordinated migration keeps
project definitions and recorded bases intact; changed reviewer sources retain
manual adapters until separately qualified. gstack qualification remains a
separate batch. Distinct retro entry names make both workflows available without
installer-order collisions; managed upgrades preserve local customizations.

- Require PR review conversations to be checked and addressed before declaring a
  merge ready, with evidence for stale findings and resolution of handled threads.

*Why — ship lane:* an unresolved review thread can block an otherwise verified
  release PR, and a reviewer can cite a commit outside the current PR. Explicit
  head-bound triage and thread resolution keep the merge decision reviewable.

- Use focused checks for documentation-only PR iterations, reserving the full
  release-readiness suite for the final candidate before shipping.

*Why — verification lane:* repeating a long repository-wide suite after every
  prose edit slows review without replacing the required final-candidate gate.
  Focused checks give fast feedback while the release gate stays authoritative.

- Complete the explicitly deferred Playbook configuration UI feature retro and
  field report; audit shipped slices and learning coverage, retain observational
  evidence gaps, assess the three approved candidates and clear only this
  feature's mirrored pending closeout. The product recovery ignore and monthly
  upstream comparison were reviewed separately in PRs #23 and #25.

*Why — process lane:* PR #20 shipped the feature and PR #22 closed planning, but
  the deferred retro still needed durable incident evidence and candidate decisions.
  Existing evidence-boundary and verifier-route rules cover two candidates; the
  recovery-artifact omission was addressed by separate product PR #23. Shipment
  does not erase failed reviews, privacy failures or exhausted qualification.

- Ignore retained Apply recovery artifacts through bootstrap and supported
  existing-project upgrades using anchored `/.playbook-config-*`. Preserve
  user ignore content, disclose additions in planning, and keep
  `.playbook-config.json` trackable. Retain receipts, completion seals and
  conflict reconciliation unchanged.

*Why — correctness lane:* successful Apply retains evidence needed for later
  reconciliation; missing managed ignores exposed it as untracked project
  content. Safe additive updates keep that evidence out of Git without deleting
  it or hiding the reusable configuration.

- Complete the 2026-10-08 monthly upstream comparison with tagged Matt
  `v1.3.1` and immutable versioned gstack/pstack fallback sources, plus a
  separately attributed supplied Mac audit. Record command behavior, source
  digests, denied embedded checks, removed post-fix architecture handoff,
  manual routes and proposed adoption work.
  Retain pins and historical host qualification; next comparison is 2026-11-08.

*Why — maintenance batch:* newer skill trees change domain-document inputs,
  remove or rename commands, and alter reviewer dependencies and ownership.
  A dated behavioral comparison exposes those risks without upgrading hosts
  or granting compatibility through digest-only changes.

- Close the shipped Playbook configuration UI feature (PR #20, `0a3770e`):
  record final S8 acceptance on `05de2a0`, correct the admitted native Mac
  handoff, archive planning and keep the stage-12 retro visible in closeout state.
  Record the Apply recovery-artifact ignore proposal and overdue upstream
  comparison as separate follow-ups.

*Why — process lane:* shipped planning must stop acting as live instructions.
  Exact-candidate review, full CI and non-root permission evidence now support
  acceptance while retained failures and outstanding retro remain visible.
  Product cleanup and monthly maintenance require their own scope decisions.

- Reconcile independently admitted S8 Mac Conductor and Direct Codex
  walkthroughs, including a differing-Plan local preset's draft-load
  cancellation, the fresh ordinary adopted Verify handoff and both-host
  positive replacement. Keep historical failures and current-tree PR gates
  distinct; preserve private evidence and exhausted qualification limits.

*Why — evidence lane:* historical observations and cloud fixtures could not
  establish current desktop support or a changed preset draft's cancellation.
  Actual host artifacts close those gaps without conferring shipping authority
  or transferring an older tree's verification to later documentation changes.

- Reconcile configuration acceptance evidence, consumer ownership and the
  remaining candidate-bound Direct Codex/Mac Conductor walkthrough gates.

*Why — process lane:* retained technical and helper-CLI proof must stay tied
  to its tested candidate and environment. Public status now distinguishes
  historical results from remaining desktop and fresh replacement acceptance
  proof, so cloud preparation cannot imply completed S8 or shipping.

- Preserve forbidden deleted, struck-through and quoted descendants when
  filtering hidden content from reviewed headings, paragraphs and model links.
  Keep raw/inert fragments excluded and clean visible successors usable.

*Why — correctness lane:* hidden forbidden markup lost its structural evidence
  and falsely confirmed reviewed guidance, authorizing fresh draft replacement.
  Visibility filtering must preserve the separate containing-markup exclusion
  without supplying hidden text, links or adjacency. Advisory caching and
  cycle 9 acceptance and byte-preservation rules remain unchanged.

- Finalize native HTML EOF text and character references before reviewed
  guidance confirmation and pricing extraction, including release checks.
  Preserve valid unclosed visible elements without exposing discarded
  incomplete markup or raw/inert, hidden, foreign and select descendants.

*Why — correctness lane:* dropping a literal `<` at EOF erased changed
  reviewed paragraph text and falsely authorized fresh draft replacement.
  EOF must retain visible text while preserving incomplete-markup exclusion,
  the reviewed list, advisory cache and cycle 9 byte-preserving acceptance.

- Preserve rendered word separators from native HTML `</br>` tokens, using
  the same boundary as `br` starts in reviewed headings, paragraphs and links.
  Retain between-word whitespace positives, hidden self-closing starts,
  raw/inert exclusions, select/foreign barriers and pricing discrimination.

*Why — correctness lane:* dropping an unmatched native `</br>` joined
  separate rendered words and falsely confirmed changed reviewed wording,
  including fresh draft replacement. The repair preserves the reviewed list,
  advisory cache and cycle 9 acceptance and byte-preservation rules.

- Keep declaration context native when select ignores an unrelated end token,
  including a foreign integration ancestor. Respect option/optgroup ends and
  genuine select/template closes; preserve visible guidance and pricing after
  native bogus declarations while foreign CDATA keeps close-like copies inert.

*Why — correctness lane:* a premature foreign ancestor end removed a native
  select from declaration tracking, so foreign CDATA swallowed genuine closes
  and visible reviewed guidance. Fresh draft acceptance wrongly refused the
  unchanged statement. The repair preserves the existing reviewed list,
  advisory cache, ambiguity barriers and cycle 9 acceptance rules.

- Distinguish native declaration boundaries from actual SVG/MathML CDATA
  inside withheld/inert scopes. Preserve genuine template closes and usable
  visible successors; foreign CDATA keeps close-like confirming copies inert.
  Foreign own closes and duplicate integration encodings retain this boundary.
  Cover nested, malformed, integration, raw, hidden and self-closing contexts
  through fresh draft acceptance and release checking on both interpreters.

*Why — correctness lane:* treating every withheld scope as foreign consumed a
  genuine native template close and refused unchanged visible guidance.
  Foreign names entering HTML raw-text mode could instead release inert copies.
  Declaration context must preserve both boundaries without changing the
  reviewed list, advisory cache or cycle 9 acceptance rules.

- Preserve visible native HTML text after the first `>` of CDATA-shaped and
  marked bogus declarations, and honor abrupt empty comment closes before later
  full closes. Genuine comments and harmless closed declarations
  leave visible guidance and pricing usable; raw/inert and foreign scopes
  remain withheld. Cover fresh acceptance and release checking on both supported
  interpreters with independent proposal/project/approval byte assertions.

*Why — correctness lane:* inherited CDATA and comment handling consumed visible
  text past native boundaries, falsely confirmed reviewed wording and authorized a fresh
  draft replacement. Native bogus-comment boundaries must preserve that text;
  the reviewed list, advisory cache and cycle 9 acceptance rules are unchanged.

- Traverse official-page elements, block classification, rendered text and
  reviewed-unit order iteratively. Preserve usable deeply nested visible
  wrappers and inline text, empty-block adjacency, leaf semantics and all
  existing visibility and ambiguity exclusions.

*Why — correctness lane:* a small official page with deeply nested visible
  layout wrappers previously raised an unhandled recursion error instead of
  confirming unchanged reviewed wording. Tree traversal must not depend on
  the interpreter's recursion limit; the reviewed list, 24-hour advisory cache
  and fresh draft-only acceptance rules remain unchanged.

- Normalize native HTML `image` starts to void `img` before visibility
  filtering; recognize void legacy metadata `basefont`/`bgsound`, the void
  legacy control `keygen` and ignored `frame` starts outside a frameset. Preserve visible text successors, actual
  hidden ancestors/containers, foreign/integration and raw/inert exclusions,
  genuine usable guidance and pricing.

*Why — correctness lane:* a hidden legacy image token previously suppressed a
  visible conditional qualifier, falsely confirmed reviewed wording and
  authorized a fresh draft replacement. Native void and ignored starts cannot
  hide following text; the reviewed list, 24-hour advisory cache and cycle 9
  fresh acceptance/byte-preservation rules remain unchanged.

- Preserve inline ruby and annotation descendants in reviewed headings,
  paragraphs and model links. Exclude hidden annotations, retain visible
  qualifiers and apply bounded implied annotation ends before visibility
  filtering, with existing structural and ambiguity barriers unchanged.

*Why — correctness lane:* a hidden ruby annotation previously made unchanged
  reviewed wording look like a nested block and withdrew usable advice. Inline
  classification and annotation ends must preserve visible text together;
  the reviewed list, advisory cache and fresh draft-only acceptance are unchanged.

- Respect native end-tag scope before releasing hidden ancestors, including
  tables, cells, captions and generic closes across structural boundaries.
  Preserve genuine closes and visible successors, including implied table
  ends that release cell/caption formatting markers. Ambiguous partial ancestor
  closes cannot confirm reviewed text, model links or pricing.

*Why — correctness lane:* an unrelated div close inside a hidden ancestor's
  table previously exposed nonrendered guidance and authorized a fresh draft
  replacement. Scope barriers must survive ignored closes; the reviewed list,
  24-hour advisory cache and cycle 9 fresh acceptance rules remain unchanged.

- Retain visibility ambiguity when active HTML formatting survives structural
  ends or is adopted through misnesting, including nested anchors and `nobr`.
  Affected reviewed text, model links and pricing cannot confirm. Preserve
  genuine closed hidden-inline additions, formatting boundaries and visible
  successors; raw/inert and withheld native/foreign children remain excluded.

*Why — correctness lane:* an unclosed hidden formatting element previously
  disappeared at paragraph closure, falsely confirming later reviewed guidance
  and authorizing a fresh draft replacement. Formatting reconstruction must not
  escape visibility checks; the reviewed list and cycle 9 cache/acceptance
  rules remain unchanged.

- Retain ambiguity barriers for ignored table structural tokens, nested forms
  and misplaced document tokens under apparent hidden or closed ancestors.
  A visible qualifier cannot disappear from reviewed headings, paragraphs,
  required links or pricing context. Preserve hidden inline additions, ordinary
  forms, raw-text/inert exclusions and correctly closed visible successors.

*Why — correctness lane:* an ignored table token inside an apparent hidden span
  previously erased a visible heading qualifier and authorized a fresh draft
  replacement. Every ambiguous scope needs the same fail-closed barrier;
  the reviewed list and 24-hour advisory cache/fresh acceptance rules are unchanged.

- Preserve native/foreign ambiguity barriers even when a scope or apparent
  ancestor has a literal `hidden` attribute. Nested selects/buttons, implicit
  control closes, ignored starts and foreign breakouts cannot erase qualifiers
  in reviewed headings, paragraphs, model links or pricing context. Ordinary
  hidden inline additions and correctly closed visible successors remain usable.
  Fresh refusal preserves draft, project, approval and original proposal bytes.

*Why — correctness lane:* a hidden nested select previously erased a visible
  heading qualifier and falsely confirmed reviewed guidance. Literal hidden
  markup cannot establish visibility for ambiguous native content models.

- Withhold native control/fallback and SVG/MathML content-model scopes from
  reviewed guidance and pricing confirmation, including foreign HTML
  integration points. Keep ambiguous barriers for ignored document/table
  tokens and nested forms; preserve raw-text/inert boundaries through native
  nesting, foreign breakouts and self-closing syntax. Correctly closed visible
  successors, ordinary forms and hidden inline additions remain usable.
  Fresh refusal preserves draft, project, approval and original proposal bytes.

*Why — correctness lane:* apparent headings and links inside a native select
  previously confirmed reviewed guidance and authorized a fresh draft edit.
  Only actual rendered confirming blocks may authorize guidance; ambiguous
  content models must fail closed without erasing visible qualifiers.

- Preserve implied paragraph, heading, list-item and table-cell boundaries
  before excluding hidden HTML starts, including nonvoid self-closing syntax.
  Withdraw interrupted source paragraphs and ambiguous guidance in table
  contexts outside cells or captions.
  Preserve empty structural barriers from stray paragraph closes.
  Keep valid visible successors and hidden inline content usable; fresh
  replacement refusal preserves draft, project and approval bytes.

*Why — correctness lane:* removing a hidden block previously joined text
  across a paragraph boundary and falsely confirmed reviewed guidance during
  a fresh acceptance check. Hidden content must not erase structural ends.

- Exclude HTML `hidden` elements and descendants, closed dialogs and closed
  details content outside the first direct summary from guidance and pricing
  evidence. Ignore `datalist` content, nonrendered metadata, image-map areas
  and hidden inputs in block adjacency.
  Preserve visible text, links and successors through nested and nonvoid
  self-closing scopes. Fresh acceptance refuses hidden copies without draft,
  project or approval mutation; the 24-hour advisory cache is unchanged.

*Why — correctness lane:* a hidden copy of a reviewed statement previously
  confirmed as usable guidance. Evidence must come from the visible matched
  block and link, including inline content, rather than nonrendered HTML.

- Keep literal HTML raw-text/RCDATA bodies, conditional `noscript` content and
  `plaintext` out of reviewed guidance and pricing-table confirmation. Respect
  nonvoid self-closing syntax, script escaped/double-escaped transitions and
  `plaintext` through EOF consistently on supported Python versions. Retained
  visible proposals refuse fresh hidden copies without draft, project or
  approval mutation; genuine visible entries after closes remain usable.

*Why — correctness lane:* markup-shaped script and other raw-text content has
  no actual heading, leaf paragraph or model link. A fresh source fetch must
  not turn literal HTML text into affirmative provider guidance or prices.

- Take model task-fit guidance only from a reviewed list shipped with the edition
  (`model-guidance.json`). A live official page confirms an entry only when its
  section heading is immediately followed by the exact reviewed paragraph and
  model link, outside deleted, struck-through or quoted markup and inert
  template descendants; otherwise the
  entry is withdrawn as "provider wording changed since review". Models without
  an entry show "no reviewed guidance yet". `check-model-guidance.py` reports
  unconfirmed entries before a release. Task fit is no longer inferred from
  provider prose; pricing-table parsing is unchanged. Official cached claims and
  retained advice carry a canonical fingerprint of every reviewed entry field
  and must match the current list and latest successful source check. Known
  withdrawals refuse retained replacement acceptance, including recovery drafts.
  Accept replacement retrieves the original reviewed entry's official source
  once before editing the draft, independently of the 24-hour advisory cache
  and cache publication success. Saved confirmation and stale fallback cannot
  authorize acceptance; source failure or withdrawal preserves draft, project
  and approval bytes without reranking. Fresh confirmation still requires all
  existing route gates. CLI regressions pin configuration and source clocks
  and require a usable confirmed baseline before withdrawal or replay tests.
  Legacy claims without a valid fingerprint are dropped and refreshed. Semantic
  claim changes are reported even when only the list changes; equal claims yield
  no notice. Duplicate HTML attributes cannot confirm, and duplicate JSON keys
  or provider labels invalidate the whole list. Withdrawn entries and unlisted
  models have distinct rationale and limitation notices. Empty intervening
  blocks withdraw entries; inline spacing and Unicode default-ignorable
  characters preserve equivalent text. The list requires integer schema 1.

*Why — correctness lane:* five independently reviewed parser designs each
  admitted negated, conditional or misattributed provider prose as replacement
  advice. Interpreting free-form provider pages is unbounded, so the owner chose
  reviewed statements that live pages can only confirm or withdraw. Cache reuse
  must preserve that authority across list changes and later withdrawals, and
  confirmation must reject ambiguous identity and respect rendered text
  equivalence and immediate block adjacency. A fresh check at acceptance keeps
  an unpublished withdrawal from replaying older confirmation across CLI
  processes without adding a durability subsystem; inert fragments cannot
  stand in for rendered provider statements.

- Supply the existing synthetic fixture clock to custom-binding privacy CLI
  calls and the installed-source diagnostic fixture.

*Why — synthetic availability alone left live evidence retrieval enabled:*
  those CLI fixtures omitted the clock that marks controlled offline runs.
  The fixture clock keeps their recommendation checks offline while preserving
  production live retrieval and all existing public-boundary assertions.

- Retain the unpaired project-directory identity as an opaque proposal digest;
  revalidate it against the actual directory before opening save storage.
  Clarify its public representation and the private records in paired previews.

*Why — an absolute project path leaked into public Configure replies:* the
  directory replacement guard exposed its internal locator in serialized
  previews and retained drafts. The digest preserves stale-preview rejection
  while keeping those private locators out of the public helper output.

- Bind every Configure project preview and save to the resolved project
  directory and device/inode, including the helper without personal preferences.
  Keep transaction writes and cleanup relative to the verified directory.
- Bound numeric choices across all Configure editors and retain the sealed
  draft with corrective guidance for non-decimal or oversized digit replies.

*Why — stale directory previews and malformed digit replies bypassed recovery:*
  byte-identical replacement project directories could receive an unpaired
  Apply and leave locks in displaced directories. Superscript or very long
  digit replies could escape as conversion exceptions, losing structured CLI
  recovery and exposing tracebacks. Identity checks now require a fresh preview;
  numeric failures keep the draft without changing settings or launch authority.

- Resolve private source and storage paths with missing-destination support
  while rejecting cycles and access errors on supported Python versions. Use
  the shared guard for custom binding and audit store ancestry checks.

*Why — non-strict cycle resolution changed between Python versions:* newer
interpreters could accept a cyclic personal store or pass a cyclic source to
its reader. Resolution now blocks with portable recovery guidance before those
boundaries, retaining valid aliases, nested new stores and source fingerprints.
The cycle fixture uses strict resolution so its product assertions run on both
interpreter behaviours.


- Restrict historical model-default migration to the actual
  `model_routing.defaults` map, preserving sibling routing maps, comments and
  customised model, runner and reasoning choices.

*Why — an unrelated retained-defaults map matched the migration substring:*
  a custom runner prevented the actual defaults from matching, so the upgrade
  silently rewrote a sibling map instead. Focused library and public-helper
  regressions cover preservation, canonical upgrades and repeat migration.

- Verify cyclic test fixtures with strict path resolution across Python
  versions, keeping all product-boundary denial assertions intact.

*Why — Python 3.14 permits non-strict resolution of cyclic symlinks:* the
  fixture failed before exercising the product and caused cascading setup
  errors; strict resolution proves the cycle on both supported test runtimes.

- Use Configure's unique admitted-route match for personal defaults and named
  presets in bootstrap seed preview and Apply, preserving saved values and
  requiring every explicitly saved identity field to match.

*Why — accepted legacy defaults could not seed a new project:* bootstrap still
required exact identity dictionaries after Configure accepted a unique route
with optional host metadata. The shared matcher now admits the same valid seed
without guessing among variants or adding metadata to the saved choices.

- Match core-only legacy model choices to a unique freshly admitted route when
  the host adds optional provider, label or thinking metadata. Require an
  explicit choice if those fields leave more than one matching route.

*Why — optional host metadata falsely triggered replacement:* S8's fresh
  Conductor adapter admitted the saved model/runner/reasoning tuples, but the
  helper reported all four legacy choices unavailable because its dictionary
  comparison required metadata the older project had never stored.

- Describe an incomplete first source refresh as having no successful check
  date, while retaining the prior-date wording only when one exists.

*Why — S8 live guidance implied a prior success where none existed:* all five
  official source checks had null successful dates, yet each uncertainty line
  said a previous date was retained. The message now matches the evidence.

- Restore full-proposal guidance when typed `Back` leaves a role or skill
  editor, while retaining the reviewed draft and existing save gates.

*Why — an editor prompt persisted after navigation:* S8's live Conductor
  walkthrough returned to the complete preview but still told the user to pick
  a Build route by number. The guidance now matches the active choices without
  selecting, saving or launching a route.

- Run the full public and delivery test files concurrently in PR CI, keep the
  local release command sequential by default, and use current GitHub action
  majors. Exercise real permission denials on ordinary Linux runners.

*Why — CI was slow and the public gate failed before checking denials:* the
  delivery suite spent most of its time in a few independent files, while
  permission fixtures invoked root-only capability changes on a non-root
  runner. File shards retain every test and failure; direct non-root DAC checks
  keep the privacy assertions active on GitHub.

- Bootstrap seeding now rechecks every selected seed skill at the same
  publication and completion points as Configure, and the shared saver requires
  that admission check from every caller.

*Why — one caller skipped the shared guard:* a personal defaults or preset seed
was validated only before saving, so a source, proof, contract, approval,
resolution or catalog change during the write could still publish an ineligible
binding and report a successful bootstrap. Earlier drift now leaves the seed
absent; later drift reports incomplete setup with retained recovery evidence.

- Recheck reviewed skill admission at each destination's publication and save
  completion boundary, including pending personal defaults/presets after
  Recommended and paired completion. Retain recovery evidence on later drift.

*Why — early validation leaves a publication window:* source, proof, approval,
resolution or catalog changes during staging could publish an ineligible reusable
binding and report validated success. Both destinations now use the same current
admission guard before mutation and completion, preserving concurrent bytes and
requiring explicit recovery instead of claiming a partially valid save.

- Refresh current skill options and rejection diagnostics on explicit job-editor
  entry, preserving selected identities and unrelated drafts through fallback
  choice, reusable-save preview and local or paired Apply.

*Why — retained drafts need a complete recovery route:* stale retained catalogs
blocked even an explicitly chosen eligible fallback after source or proof drift.
Job-editor discovery now renews that job's reviewed catalog without substitution,
invocation, weaker save checks or requalification of unchanged stored bindings.

- Recheck newly added or replaced personal defaults/preset job bindings before
  paired project Apply, including when Recommended resets the project draft.
  Retain blocked proposals and preserve older unchanged reusable bindings.

*Why — both save destinations need current eligibility:* a pending personal save
survives the project draft reset. Paired Apply now uses the same source, retained
proof and job-contract boundary as local Apply preference before writing either
destination, so stale bindings cannot be reported as validated reusable data.

- Recheck current skill source, retained contract proof and reviewed eligibility
  before local Apply preference adds or replaces a defaults/preset job binding.
  Preserve blocked drafts and leave older inert reusable bindings untouched.

*Why — local reuse needs the same eligibility boundary as project Apply:* a
source or audit can change after preview. Shape validation alone published stale
bindings as validated; fresh resolution now blocks before any preference write,
without requalifying unrelated presentation, billing or existing reusable data.

- Validate retained token subtotals against the selected rate and requested
  proposal workload before displaying them.

*Why — adequate rates do not establish a subtotal:* caller drafts could retain
an amount with a mismatched billing route, changed rates, boolean amount or
self-consistent assumptions for another workload. Projection now withholds the
unsupported subtotal while preserving suitable draft choices, valid rates and
original dates, without fetching, saving or substituting an amount.

- Project every advice cost payload, including estimate-only caller drafts, and
  require an adequate original selected rate before displaying a token subtotal.

*Why — integrity does not establish cost evidence:* a resealed malformed draft
could retain an unsupported estimate through Explain, Back, Presets and error
recovery. Missing, invalid or expired pricing now withholds the subtotal without
fetching, saving or substituting advice; explicit Refresh and editing remain
the recovery routes.

- Preserve root-selected guidance and independently dated pricing when rejecting
  a divergent or malformed replacement advice copy.

*Why — rejected copies cannot become original evidence:* failed Accept must not
replace the selected claim's text or date with a younger or older nested claim.
Partial roots retain their own evidence, and subsequent Explain and Back keep
it withheld with explicit Refresh/editor recovery instead of re-ranking.

- Retain selected advice through previews and rejected acceptance, and withhold
  nested advice when a persisted or caller-supplied proposal is malformed.

*Why — display recovery must not select new evidence:* Back and rejected Accept
must preserve the original claim and successful date instead of silently ranking
a younger sibling. Every public advice copy needs projection; a content checksum
cannot authorize malformed advice. Refresh and ordinary editing remain explicit.

- Recheck original recommendation claims when rendering delayed Explain,
  display replies and retained drafts, preserving dated limitations and recovery.

*Why — evidence can expire while a sealed proposal waits:* a fresh read does
not extend an individual claim beyond the inclusive 24-hour boundary. Withhold
inadequate suitability, rates and subtotals without substituting a candidate,
fetching on an unrelated reply, writing the cache or changing user choices.

- Revalidate the exact proposed replacement and its original guidance at
  acceptance time, retaining the draft when evidence expires or discovery changes.

*Why — a valid read can expire before acceptance:* the inclusive 24-hour boundary
must hold before editing the draft. Current role/task/risk and route checks keep
cached advice from granting selection; changed discovery requires explicit Refresh
or ordinary role editing. Missing pricing alone does not block suitability, and
Apply retains its independent availability, identity, revision and skill checks.

- Validate each guidance and pricing claim's original successful date on retrieval
  and reuse, independently of source metadata and sibling claims.

*Why — aggregate freshness cannot establish individual evidence:* expired claims
remain visibly stale, and future or missing dates remain incomplete. Withhold
unsupported suitability, replacement, rates and subtotals while preserving exact
successful dates, explicit Apply and intentional configuration choices.

- Reuse bounded local official recommendation evidence for at most 24 hours at
  discovery, checking immediately on first use, explicit Refresh or a changed
  model/version fingerprint. Offer draft-only recovery for unavailable models.

*Why — current advice must preserve intentional choices:* source changes can
affect existing models and costs without granting selection or launch authority.
Retain successful dates on failed refresh, explain material claim changes, and
require a refreshed preview and explicit Apply after replacement acceptance.
Preserve active approvals, personal presets, billing and repair constraints.

- Require exact Anthropic base-context eligibility at table and model-row
  boundaries, and bound numeric rates before validating or estimating costs.

*Why — applicability and arithmetic must both be proven:* extended/long-context
and ambiguous `For ...` qualifications cannot support base workload prices.
Oversized structured integers must remain unknown without conversion overflow,
CLI tracebacks or writes; preserve positive exact rates and task guidance.

- Require affirmative model-associated suitability predicates and explicit
  Standard short-context provenance; bound workload counts before token arithmetic.

*Why — source meaning and numerical limits are evidence boundaries:* unsuitable,
unproven and effort-setting statements must not become task-fit claims. Hyphenated
or HTML-spaced long-context restrictions cannot supply short-context rates, and
oversized JSON counts leave a labelled unknown subtotal rather than a traceback.
Preserve source dates, explicit choices, read-only bytes and private billing.

- Bound official task-fit evidence to the exact model description and pricing
  evidence to the exact table tier and token context. Control paragraphs,
  nonaffirmative wording and ambiguous table context remain unknown.

*Why — nearby text is not evidence:* unrelated catalogue sections and reasoning
controls must not recommend a model, and Batch rates must not become a Standard
workload subtotal. Keep claim-specific sources and successful check dates while
preserving read-only selection and private billing boundaries.

- Add read-only role recommendations at Configure and new lane-selection gates,
  with official-source retrieval, separate task-fit/rate/local-outcome evidence,
  labelled API assumptions and explicit subscription or incomplete-data unknowns.

*Why — advice must not become authority or a fabricated bill:* filter verified
routes and existing gate constraints before comparing, retain effective
preferences and approvals, and keep private billing and outcome evidence local.
No candidate invocation, automatic switch, paid comparison or savings promise
is part of discovery; source dates distinguish retrieval from successful checks.

- Isolate paired rollback publication from mutable backup evidence, report the
  exact reviewed local completion destination and preserve unanswered
  Guided/Expert choices while drafting reusable defaults or presets.

*Why — recovery and reuse must preserve reviewed intent:* a late backup edit
must not become live configuration, completion must identify the actual local
store without leaking it into project files, and saving reusable data must not
silently choose a presentation preference.

- Add local reusable defaults, named presets and billing preferences without
  changing active selections, approvals or history. Preset loading previews a
  draft; explicit Apply revalidates model/skill identities. Bootstrap previews
  new-project seeding and requires the exact reviewed seed revision.

*Why — reuse must not become implicit execution or cross-project mutation:*
keep presentation, billing and local source resolution private, preserve
existing projects and custom qualification, and reject unknown data without
lossy fallback. Combined personal/project saves retain paired recovery evidence,
validate both destinations before completion and preserve concurrent edits
during rollback. Failure results omit unreviewed exception text while keeping
the reviewed personal destination available for local recovery.

- Contain filesystem resolution errors at the path boundary, including cyclic
  QA sources, evidence, installed sources and personal storage. Retain portable
  rejection and explicit recovery at Configure and stage-owned invocation.

*Why — symlink loops can raise path-bearing runtime errors:* expected resolution
failures must not escape as private tracebacks. Preserve saved choices, approvals,
history and local bytes, block affected invocation and Apply, and require explicit
revalidation without automatic fallback, rewriting or execution.

- Guard custom binding catalog construction and public filesystem errors with
  portable recovery diagnostics. Reject dot and empty identity path components
  before publishing inventory rejections, without normalizing saved sources.

*Why — privacy applies before discovery and on rejection:* denied local stores
and noncanonical project keys must not disclose private locators. Preserve
saved choices and external bytes, block unresolved invocation and Apply, and
require explicit recovery without fallback or execution.

- Redact rejected noncanonical local inventory identities with one shared
  portable-identity predicate. Block early selection-state read and parse
  failures with logical artifact, error class and explicit recovery guidance.

*Why — rejection and snapshot failures are public output:* rejecting an unsafe
identity or unreadable state must not disclose its private locator or parser
text. Preserve exact-source choices, saved QA qualification and stored bytes;
require deliberate recovery rather than fallback, execution or rewriting.

- Keep project QA read and qualification rejections portable: name the logical
  artifact and error class, require stage 09 revalidation or an explicitly
  selected fallback, and never echo filesystem or untrusted parser diagnostics.

*Why — QA diagnostics are public configuration output:* unreadable eligibility,
retained evidence and skill sources must block without revealing local locators
or changing saved choices, exact-source checks or stage-owned qualification.

- Reject multiple-link local inventory, approvals and retained evidence at
  discovery, Apply and stage invocation. Redact installed-source read failures
  to a portable error class and exact-source recovery action.

*Why — local isolation includes inode aliases and diagnostics:* external paths
alone do not rule out project hardlinks, and raw filesystem errors can publish
private source locators. These guards block observable aliases and retain
actionable recovery without changing saved choices or execution authority.

- Add portable custom job identities with separately retained machine-local
  bindings and stage-owned exact-source contract audits. Reject project-local
  audit stores, source/resolution drift, unpinned evidence and custom embedded
  upstream claims; preserve stage QA selection and existing execution approvals.

*Why — portable choices without portable private paths:* collaborators can
retain byte-identical project settings while resolving their own qualified
sources, or recover an unresolved choice explicitly. Local audit assertions
do not authenticate independent execution or approval; those gates remain
stage-owned, with no experimental candidate execution or authority expansion.

- Add versioned source-labelled bindings for alignment, specification,
  implementation, code review and application QA through Configure's existing
  save boundary. Stage entry resolves saved choices and blocks source/contract
  drift or collisions; embedded review/QA reuse exact-source report-only checks.
  QA reads only an already selected eligible project route.

*Why — preferences without transferred authority:* users can choose supported
routes or honest manual/adapter fallbacks while preserving active approvals,
history, customisations and stage obligations. Configuration does not execute
candidate skills, create harnesses or enable maintenance. Live host
qualification remains separate.

- Bind personal preference previews to the resolved local and project directory identities. Use descriptor-relative personal writes and recovery bookkeeping so retargeted aliases cannot redirect transaction files into the project; preserve drafts and require a new destination preview after a directory change.

*Why — preserve personal storage isolation:* a one-time directory check allowed a long-lived Configure service to publish personal settings inside a project after an alias changed. Rechecking identity and anchoring storage operations closes that alias race while preserving the existing content completion and paired recovery protocol. External relocation of the opened directory itself still requires filesystem coordination.

- Check paired recovery after the final configuration content-digest comparisons before sealing success. Keep the single content completion point, retained recovery evidence and Back/Edit drafts; cover final-check entry and last-read recovery through both public save directions.

*Why — close the final-check gap:* the preceding paired guard could miss recovery arising during the completing receipt check. A final paired veto catches recovery pending at the content completion point without rechecking later content edits or using timestamps.

- Recheck paired configuration stores throughout either save's staging, capture, publication and completion window. New locks, recovery journals and unfinished/conflicting receipts prevent publication or retain truthful recovery evidence after publication, without discarding sealed role drafts or overwriting concurrent bytes.

*Why — recovery can arise after admission:* checking both stores only before a save allowed the other store's newly pending recovery to coexist with a successful write. Repeated paired checks preserve the active transaction's protocol and the approved content-digest completion point while requiring reconciliation before continuation.

- Extend Configure to all four model roles with typed role/model/runner/reasoning choices, read-only explanations, QA inheritance and observed display-only Coordinator identity. Preview and save guided/expert presentation locally through the accepted content-completion/recovery protocol, separately from project Apply; retain sealed role drafts when a save requires recovery. A shared write guard checks both project and local recovery evidence before either save or local directory creation; Back/Edit preserves the draft until reconciliation permits Apply. Route new projects back to the existing bootstrap gate.

*Why — complete role editing without new execution authority:* users need a complete model proposal that retains project customisations, unrelated drafts and approved execution history, without repeating known onboarding, silently substituting a route or confusing presentation saves with project saves. Recommendation evidence, skill bindings and live host qualification remain separate slices.

- Complete S1 configuration saves with a final content-digest check after durability steps, not filesystem timestamps. Completed receipts permit later edits; unfinished saves and detectable older-receipt conflicts still require non-destructive reconciliation.

*Why — content-based completion:* metadata-only changes cannot date content edits or hide a conflict. A single completion check preserves concurrent bytes and reviewed evidence without retroactively rejecting successful saves.

- Separate S1 journal promotion from certified transaction completion, reconcile pending/conflicting receipts in every preference reader, and retain independent reviewed candidate bytes alongside captured and published inodes. Define the completion seal's linearization boundary so ordinary later project edits remain allowed.

*Why — truthful transaction completion:* an external destination or old-open-inode write before receipt promotion must not become a successful Apply merely because recovery markers disappear. Completion-window and marker-loss regressions require actionable reconciliation without deleting external bytes or mutating approved history.

- Repair S1 configuration races with durable capture and no-clobber publication, retain conflict evidence instead of destructive rollback, bind new escalated-Verify policy to immutable approvals while preserving historical routes, and require request-bound current-availability discovery separately from guidance caches.

*Why — confirmed S1 contract gaps:* arbitrary external edits must survive Apply and recovery; approved execution history must remain readable without rerouting; rereading cached guidance cannot establish current access. Regression tests cover both absent and pre-existing files, retained historical bytes, host dispatch, and adapter clocks without paid launches or S8 claims.

- Add the user-invoked S1 Configure chat path and a shared versioned project-default boundary. Import all legacy roles, preserve runtime records, preview Build edits, revalidate Apply, and roll back or report recovery. Existing lane gates resolve adopted defaults without changing approval or launch authority.

*Why — safe project defaults:* changing one future Build preference must preserve custom roles and active work, with one authoritative source and no silent fallback, substitution or model launch.

- Use GPT-6.1 Sol/high for Plan and Verify (including QA and escalated-candidate verification), and GPT-6.1 Sol/medium for Build. Retain GPT-6 Astra/high for escalated repair. Update bootstrap and upgrade defaults, preserving custom project routes and existing feature selections.

*Why — current model defaults:* the approved model policy now uses GPT-6.1 Sol for planning, implementation and independent verification while retaining bounded Astra escalation for difficult repairs.

- Generate concrete Actions evidence links for runtime history and allow this public repository's run URLs only in the two runtime evidence outputs.

*Why — usable evidence:* placeholder owner links prevented readers from opening the measured runs; scoped link validation keeps unrelated private markers blocked.

- Profile delivery tests with revision-bound repeated timings, retain a reviewed-test ledger, and reuse successful Git ref syntax probes within three selected advance tests. Every record validator, Git checkpoint operation, and existing assertion still runs.

*Why — test runtime:* repeated input-only syntax subprocesses add measurable overhead; a cache confined to each selected test reduces that cost without sharing mutable fixtures or bypassing rejection checks.

- Keep the required `delivery` CI job fast for unrelated changes, while retaining the full delivery suite for runtime changes, delivery contract surfaces, workflow changes, classifier changes, and manual runs.

*Why — proportional verification:* documentation-only pull requests should still pass required public-edition checks without spending more than ten minutes exercising an unaffected delivery runtime.

- Link the public interactive guides from the README and permit that exact link in the root README privacy check. Other personal references remain blocked.

*Why — discoverability:* readers need a direct route to the human-facing guides without weakening the public-content boundary.

- Expand the README with skill sources and installation guidance, Wayfinder, customizable capability routes, coding-agent environments, and Conductor setup and autonomous delivery. Clarify that full bootstrap installs delivery, while capability checks and mission approval govern its use.

*Why — maintenance batch:* readers need to understand which tools are included, what to install separately, and how approved work can progress from planning to a verified pull request.

- Rewrite the root README with an ASCII wordmark, a plain-language overview, a pinned-release quick start, separate human and agent entry points, and acknowledgements including Lauren Tan's pstack.

*Why — maintenance batch:* readers need a self-contained introduction and actionable setup instructions, with clear credit for the upstream work behind the playbook.

- Match the release skill's playbook profile to the public repository name and require `noreply` identities for maintainer commits and GitHub-generated merges.

*Why — correctness and privacy:* the new repository name should not bypass the public release checks; local commit configuration alone does not control GitHub-generated merge metadata.

## V0.5.0 — 2026-09-26

Initial public edition from a reviewed adaptation of the private V0.4.2 source. It begins a new Git history, carries one live edition, and adds an independent public verification and upgrade contract.

*Why — public distribution:* earlier repository history and edition trees contain private records and cannot be exposed safely. A clean public edition makes bootstrap and stable tagged use possible without publishing that history.
