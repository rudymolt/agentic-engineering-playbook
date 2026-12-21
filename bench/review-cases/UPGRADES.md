# Offline upgrade rehearsal

Use this during [maintainer review](../../v0.5/MAINTENANCE.md#evaluate-affected-behavior-before-adoption).
Choose checks for the change under consideration. The commands below run
with Python 3.12 from the repository root. They use temporary projects and
synthetic releases. No upstream installer or agent trial is involved.

## Managed skills and saved choices

```sh
python3.12 bench/review-cases/upgrade.py -v
```

The rehearsal changes the bundled TDD guidance in a disposable Git release.
It starts with a saved custom specification skill. Preview must leave the
project alone. Only TDD should update. A second install must have no changes.
Recovery must restore the original managed files. Each fresh job lookup
must still select the saved custom skill without launching it.

A separate project edits the same TDD file before preview. A successful
preview command can report an incomplete inventory. Inspect the conflict
for that skill and verify that the refused install leaves the files intact.

## Related checks

Run the relevant groups. Keep the subshells so each starts from the root.

```sh
# Managed updates and preservation of explicit customizations
(cd v0.5/scripts && python3.12 -m unittest \
  test_skill_adoption.SkillAdoptionTest.test_upgrade_adopts_without_replacing_settings_bindings_setup_or_local_skills \
  test_provision_skills.ProvisionSkillsTest.test_retained_committed_customization_survives_update_and_recreation)

# Embedded reviewer policy and gstack host inventory recovery
(cd v0.5/scripts && python3.12 -m unittest test_upstream_compatibility test_gstack_activation)

# Project harness behavior and maintenance evidence
(cd v0.5/scripts && python3.12 -m unittest test_verification_harness_fixture test_verification_harness_maintenance_fixture)

# Settings changes and approved jobs
(cd v0.5/scripts && python3.12 -m unittest \
  test_playbook_config_roles.RoleConversationTests.test_every_edited_role_rechecks_availability_and_constraints \
  test_custom_skill_bindings.CustomBindingTests.test_custom_labels_round_trip_and_preserved_execution)
```

For a TDD or review change, use the [collector controls](README.md#reproduce-the-dry-run)
to distinguish a missed skip from a legitimate refactor. The offline checks
establish the expected answers. They cannot show how a model will respond.

## Apply the comparison to a real candidate

1. Record exact versions and active job choices. Run the same relevant
   checks with the current and candidate sources. A synthetic bundle
   update exercises the provisioner only. It cannot certify a proposed tag.
2. In isolated homes with the actual release artifacts, preview clean and
   edited projects. Compare file contents before and after preview. Verify
   the affected conflict leaves customizations intact. Apply the reviewed
   clean upgrade, repeat it and check that nothing else changes.
3. Check the actual selected skill and runtime on each supported host.
   Restore the previous release and runtime. Compare restored files, job
   choices and observed host behavior with the original observations.
   For gstack follow the [managed procedure](../../analysis/2026-12-14-gstack-migration.md#qualification-and-rollback).
4. Record the recommendation and any untested host or missing evidence
   in the monthly note. Never infer a live pass from these fixtures.
