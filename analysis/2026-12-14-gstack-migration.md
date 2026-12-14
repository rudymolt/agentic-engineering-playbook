# Managed gstack migration, 14 December 2026

Adopt [v1.111.2.0](https://github.com/garrytan/gstack/releases/tag/v1.111.2.0)
through the [Playbook provisioner](../v0.5/bundles/gstack/README.md).
This supersedes the gstack hold in the [monthly comparison](2026-12-13-upstream-drift.md)
for managed installs only. Existing consumers stay on their adopted release
until they preview and apply an upgrade.

**Never use upstream uninstall on managed skills.** In disposable homes the
[upstream uninstaller](https://github.com/garrytan/gstack/blob/a3f7389b675ded2cd8de088c7cf67f5f03cdb193/bin/gstack-uninstall)
removed all four edited shipping copies and all four clean controls with
forced removal and state retention. The cases covered full and minimal copies,
editing Claude’s skill text or Codex’s agent metadata. Unrelated files and
state survived. The managed procedure uses the Playbook journals throughout.

## Source and selection

Verified annotated tag `1a9f8c74fdb1aac6d2b15acb854b96adfd448550` at
commit `a3f7389b675ded2cd8de088c7cf67f5f03cdb193`. All 5,827 Git entries
matched the archive. The [integrity record](../v0.5/bundles/gstack/integrity.json)
binds the archive, dependency lock, notices and host files. Bun 1.4.4 installed
the frozen dependencies with lifecycle scripts disabled. All 18 upstream
design authentication tests passed in isolation.

| Upstream change since 1.101.0.0 | Managed decision |
| --- | --- |
| Security skill removed in 1.104.0.0 | Retire the two legacy notices. Keep the disabled historical fingerprint for old installations. Stage 08 still owns security review. |
| Shipping renamed to `gstack-ship` | Keep the same directories, require explicit invocation and check both aliases for collisions. Stage 10 owns release authority. |
| `verify` became `build-check` | Neither belongs to the selected set. Keep project verification commands in the delivery plan. |
| `ci-audit` | Leave optional. Workflow cost analysis needs project-specific runner and billing information. |
| `design-taste` | Leave optional. Reference extraction needs a separate design brief. |
| `digital-twin` | Leave optional. Simulated integrations cannot establish real-environment QA. |
| `port` | Leave optional. Large rewrites need a separately approved migration plan. |

The browser source alias still declares `open-gstack-browser`. Claude’s new
load-time helper starts the raw upstream lifecycle. Managed copies instead read
their local preamble and use the packaged start command. Ship reads the installed
document-release skill. Each host copy includes the upstream license, notice
and license texts.

## Qualification and rollback

Repeat in isolated projects with synthetic homes. Retain both release trees
and runtime receipts. Use the [upgrade procedure](../v0.5/skills/ai-playbook-upgrade-project/MIGRATIONS.md#managed-gstack-111120).

1. Build both pinned archives on Linux ARM64. Verify generated Codex bytes,
   source inventory, five compiled helpers and offline reuse.
2. Install 34 Claude and 33 Codex endpoints from 1.101.0.0. Check conflicting
   files on first install, edited legacy notices on either host, edits to
   retained skills and competing shipping names. Require zero writes to
   either skill inventory for each conflict.
3. Upgrade clean inventories to 33 Claude and 32 Codex endpoints, then replay
   with zero changes. Modify skill files and shipping metadata. Check that
   reinstall and rollback preserve edits. Remove only the synthetic edits.
4. Recover with the **prior release and runtime**. Compare every restored file
   with its original digest, repeat recovery and check the prior inventory.
   Separately test fresh installation, replay and recovery to empty roots.
5. Check review, design-review, devex-review, qa, qa-only and the removed
   security route on both hosts. All 36 decisions across the old, candidate
   and separate local sources retained manual fallbacks. No embedded invocation
   was enabled.

These checks cover managed files and runtime preparation. Live command
resolution, browser access and actual shipping remain host-specific checks.
No personal upgrade or deployment is part of this change.
