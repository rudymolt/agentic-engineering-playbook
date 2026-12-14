# Monthly upstream review · 13 December 2026

**14 December update.** The [managed gstack migration](2026-12-14-gstack-migration.md)
supersedes this review’s gstack hold for Playbook-managed projects. The warning
about upstream uninstall still applies.

On 13 December we retained all three source pins. The gstack candidate removed local edits in a
disposable uninstall test. Stage 08 owns security review. Stage 10 requires
explicit user intent and verified command ownership. The next source review
is due **13 January 2027**, or earlier for a changed upstream contract.

The [source ledger](2026-12-13-upstream-sources.json) records the reviewed
commits, tag objects, source and directory hashes, installed entries, host
metadata, compatibility results and fallbacks for 60 routes. We checked
GitHub release pages and tag targets twice on the review date. We preserved
the earlier dates for provider documentation and exact embedded reviewer
audits. Source comparison cannot establish live host resolution.

## Package decisions

| Source | Review | Decision |
| --- | --- | --- |
| [Matt v1.3.2](https://github.com/mattpocock/skills/releases/tag/v1.3.2) | The annotated tag resolves to `d1478fc`. All 60 distributed files including the license reproduce the bundle record. The local retro reference matches the upstream source. | Retain the 20 skills and local retro attribution. The implementation and code review skills still lack the required report-only contract. |
| [gstack v1.101.0.0](https://github.com/garrytan/gstack/releases/tag/v1.101.0.0) | Reconstructed the Git archive at `2767d22`. All 5,143 source entries, 34 selected Claude directories and 33 generated Codex directories match the package. The Claude Codex wrapper is excluded on Codex. | Keep the managed pin. Preserve the four unsupported Codex hook notices and manual review fallbacks. |
| [gstack v1.111.0.0](https://github.com/garrytan/gstack/releases/tag/v1.111.0.0) | Verified 5,800 archive entries at `04fe900`. The release changes naming, installation selection, startup helpers and notices. Recovery failed on edited files. | Defer adoption. Repeat ownership, recovery, runtime and host checks after an upstream fix. |
| [Cursor plugins](https://github.com/cursor/plugins/releases) | No release or tag. The [pstack subtree](https://github.com/cursor/plugins/tree/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack) at `aa9d1df` is an observation only. | Keep `93b00b8` as source material for five local adapters. No remote installation. |

The observed pstack creation workflow adds clean launch and feature coverage
guidance. Maintenance is unchanged. Why expands historical evidence, How
delegates explanation, and Blast Radius tests the underlying safety assumption.
Keep local stage ownership, evidence and caller acceptance. The 15 additional
source skills remain optional. No new dependency or invocation is selected.

## gstack compatibility and recovery

The release adds build-check, ci-audit, design-taste, digital-twin and port.
The old verify workflow moved to build-check. The security command cso is
absent. The package selection now includes a smaller default set, so confirm
each endpoint and preserve explicit selections on upgrades. The MIT license
is unchanged. The candidate adds an ibelick notice and updates credits
including pstack. The ledger retains license, notice, generator, startup
helper and dependency lock hashes for both versions.

- **Build and design setup.** Bun 1.4.4 installed both frozen locks with
  lifecycle scripts disabled and no lock drift. Generated Codex inventories
  for both versions and a separate candidate Claude render. All 18 candidate
  design authentication tests passed in a disposable home, including invalid
  home settings with the operating system fallback mocked. Older versions
  require a known absolute home before design setup.
- **Shipping.** The pin declares `ship` in both host files. Its Codex directory
  is `gstack-ship`. The new version declares `gstack-ship` on both hosts.
  Its Codex metadata permits implicit invocation. The managed adapter now
  requires user invocation for shipping. Follow the
  [ownership procedure](../v0.5/10-process/10-ship-and-deploy.md#1-release-engineer-and-command-ownership)
  and use manual stage 10 on collision, missing capability or unknown source.
- **Upgrade drill.** In a disposable project the two-host journal installed
  the old shipping trees, upgraded to the new trees, replayed without writes,
  detected duplicate declarations and preserved edited metadata on attempted
  reinstall and recovery. After removing only the test edit, recovery restored
  both original inventories. This drill covered the shipping directories.
  No shipping command, push, deployment or live host dispatch ran.
- **Blocking uninstall failure.** In a network-disabled Linux container the
  candidate uninstaller preserved unrelated skills and directories containing
  extra notes. It deleted a generated Claude shipping file with an appended
  edit and a customized Codex metadata file. Its generated banner and
  filename checks cannot prove unchanged content. The older uninstaller
  also has broad directory matches. Use the managed journal, verify backups
  and inspect customisations before any removal. Do not invoke upstream
  uninstall on personal or managed inventories.

### Follow-up on v1.111.1.0

The [patch release](https://github.com/garrytan/gstack/releases/tag/v1.111.1.0)
published later on 13 December protects nested state directories. The
[uninstaller](https://github.com/garrytan/gstack/blob/2f2e799f262306c130b2c251f99dbd0311b74cbe/bin/gstack-uninstall)
still accepts edited generated files. We kept the managed pin at 1.101.0.0 that day.
The source ledger above describes the earlier comparison with 1.111.0.0.

- Verified annotated tag `85816f9f48a907d26982bd02fd8bc250bd9d8683`
  and all 5,822 Git entries at `2f2e799f262306c130b2c251f99dbd0311b74cbe`.
  The Git archive SHA-256 was `217375567c204b744e448db0e77dc576dabc63a1bbe99189911ef4441ccc37d6`.
  The lock, license and notices matched the previous candidate. Bun 1.4.4
  installed the frozen lock with lifecycle scripts disabled. Codex generation
  and all 18 design authentication tests passed.
- In separate disposable macOS homes with network access and writes outside
  the test area denied, test both the full shipping directory and a minimal
  copy containing the skill and, for Codex, its agent metadata. Compare clean
  copies with a comment appended to Claude's `SKILL.md` or Codex's
  `agents/openai.yaml`. Exercise both affirmative confirmation and forced
  removal with state retention. All eight clean copies and **all eight edited
  copies** were removed. Unrelated skills, extra notes and state survived.
  Never run this drill on real installations.
- The managed two-host shipping journal detected duplicate declarations,
  replayed without writes, refused to overwrite edited metadata and restored
  the original inventories after the synthetic edit was removed. Five
  reviewer sources differed on each host and the security command was absent.
  All twelve checks retained manual fallbacks. No live commands were dispatched.

Before considering upstream uninstall, require edited copies to survive byte for byte alongside
the clean removal controls. Recheck host command resolution, reviewer
compatibility, dependencies and rollback against the exact proposed tag.

## Installed-state audit and embedded checks

The host report below omits the home path. Its evidence is point-in-time.
The installer records no exact Matt revision. Entry hashes matched for all
20 current Matt skills. The retained older names are outside the active
inventory. The separate gstack installation is 1.109.0.0 at `5a0f2a3`.
Of 34 registered entries, two match the pin, 31 differ and cso is absent.
The prefixed shipping entries were present on both hosts. Missing or
unregistered commands confer no authority.

### Embedded reviewer manifest

| Key | Tested version | Installed digest | Verdict | Reason |
|---|---|---|---|---|
| code-review | v1.3.2 | matches | **incompatible** | tested source does not provide the required embedded report-only mode |
| cso | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | — | **missing** | installed source not found |
| design-review | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | 9e1b6c2e9fa8 | **drifted** | installed skill is outside tested source |
| devex-review | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | 8dabca01c709 | **drifted** | installed skill is outside tested source |
| implement | v1.3.2 | matches | **incompatible** | tested source does not provide the required embedded report-only mode |
| qa | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | 22864f33346c | **drifted** | installed skill is outside tested source |
| qa-only | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | ac4949654c3a | **drifted** | installed skill is outside tested source |
| review | 1.101.0.0 (2767d229fb8c6aafa89f640a58ae1dbb3f67ca7d) | 4091aa415728 | **drifted** | installed skill is outside tested source |

### mattpocock-skills

- Registered current skills: 20; installed: 20
- Registered but not installed: none
- Removed upstream but still installed: resolving-merge-conflicts, caveman, zoom-out
- Stale copies of renamed skills still installed: none
- Installed but not in the registry (adoption candidates or private skills): ask-matt, teach

### gstack

- Registered current skills: 34; installed: 33
- Registered but not installed: cso
- Removed upstream but still installed: none
- Stale copies of renamed skills still installed: none
- Installed but not in the registry (adoption candidates or private skills): benchmark-models, build-check, captain, ci-audit, context-restore, context-save, design-motion, deslop-shared-libs, diagram, digital-twin, eval-plan, health, ios-clean, ios-design-review, ios-fix, ios-qa, ios-sync, landing-report, make-pdf, modernize, open-gstack-browser, pair-agent, plan-tune, port, runaway-stopper, scrape, skillify, spec, sync-gbrain, test-audit, ubicloud, write-skill

### pstack

- Registered current skills: 0; installed: 0
- Registered but not installed: none
- Removed upstream but still installed: none
- Stale copies of renamed skills still installed: none
- Installed but not in the registry (adoption candidates or private skills): none


### Disposition

All 40 exact-source checks in disposable repositories denied embedded
invocation. Incompatible modes, digest drift and missing sources use the
recorded manual routes. Design and QA workflows can write changes, review
can apply fixes, DevEx records findings and QA-only invokes session helpers.
The installation alone cannot establish the required read-only behavior.
Retain the existing integration digests. Recheck each actual host path
after a release, model, settings, alias or local source change.
