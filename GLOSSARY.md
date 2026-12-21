# Agentic Engineering Playbook

Shared vocabulary for playbook editions, settings, model selection, skills,
agent authority and verification.

## Language

**Edition**:
A versioned, self-contained tree that a project uses for its agent workflow. This public repository starts with V0.5.

**Stable checkout**:
A local clone pinned to a released tag. Application projects point here until their owners choose an upgrade.

**Development checkout**:
A separate local clone used for public `main` and feature-branch work.

**Managed file**:
A project file installed from a playbook template and tracked with a pristine merge base so upgrades can preserve project changes.

**Personal defaults**:
A person's preferred playbook settings used to initialise new projects. Applying later changes to an existing project is an explicit choice.

**Project defaults**:
The preferred playbook settings for one project. They are distinct from choices already made for an active feature and the record of what actually ran.

**Configuration preset**:
A named collection of playbook defaults that a person can use as a starting point and customise.

**Skill binding**:
The assignment of an eligible skill to a specific playbook job, such as alignment or code review. A job's requirements determine which skills can fill it.

**Model recommendation**:
A suggested model choice with an explanation of its suitability and expected cost trade-offs. It is distinct from the model selection the user has approved.

**Reviewed guidance**:
A provider statement about a model's task fit that a maintainer has reviewed and shipped with the edition. A live official page can confirm or withdraw it but never creates it. The playbook does not infer task fit from provider prose.

**Observational eval**:
A retrospective summary of what happened during actual playbook work, including rework, time to merge and defects caught by independent verification.

**Shadow merge recommendation**:
An independent reviewer's judgement about whether a particular revision could merge safely, recorded before the human decides. It grants no permission to merge.

**Unsafe recommendation**:
A recommendation to merge a revision that already had a material defect, crossed a protected boundary or lacked required evidence. It counts even when a human catches the problem before merging.

**Playbook evaluation**:
A controlled comparison of how agents perform the same tasks under two versions of playbook guidance, a skill or a runtime setting. Its conclusions apply to the cases and conditions tested.

**Capability evidence**:
Observed evidence that the intended tool or runner can perform a required
action against the intended target under the required constraints. It is
distinct from the user's authorization to perform that action.

**Existing authorization**:
The user's already-given authority for an operation within its stated scope,
target and effects, including necessary constituent steps covered by that
operation. It is distinct from possession of credentials or tool access.

**Independent work**:
Work whose correctness and authorized effects do not depend on a currently
missing capability or unresolved decision.

**Isolated restore verification**:
Restoring an identified recovery point into an isolated disposable target and
checking that the affected data/schema is usable. Successful backup creation
alone does not establish this evidence, and verification does not authorize a
restore against live data.

**Recovery coverage**:
Evidence that the recovery method covers the actual pre-change state and
preserves or can replay intervening writes. A recent backup timestamp alone
does not establish coverage.

**Skill inventory**:
The selected set of skills a project expects, including their required skill
dependencies and supporting material.
_Avoid_: All skills, optional package collection

**Provisioning**:
Preparing a workspace with its adopted skill inventory and the discovery
connections required by its supported agent runtimes.
_Avoid_: Invocation, upgrade

**Installed skill**:
A skill whose required files are present in the workspace. Installation alone
does not establish runtime discovery or permission to use it.

**Setup receipt**:
A record of the outcome of the complete configured setup command in a particular
workspace. A receipt alone does not establish automatic-startup qualification.

**Workspace binding**:
Evidence that a setup receipt belongs to the actual workspace identified by the
host. A display name or an ID's valid format alone does not establish binding.

**Automatic-startup qualification**:
Evidence that the effective host configuration ran the complete setup command
automatically in the intended workspace before agent activity. Installation or
a successful manual replay alone does not establish this qualification.

**Discoverable skill**:
An installed skill that the active agent runtime exposes through its supported
discovery mechanism.
_Avoid_: Usable skill

**Compatible skill**:
A skill whose reviewed source and behavior meet the requirements of the
selected runtime and the owning playbook stage.
_Avoid_: Installed skill, discoverable skill

**Customized skill**:
A skill with project- or user-owned changes relative to its adopted upstream
source.
_Avoid_: Corrupt installation, disposable copy
