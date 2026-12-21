# Preserve the user's skill choice across jobs

Under the [agreed scope](alignment.md), use the existing custom specification
skill fixture and public Configure and job-route interfaces.

- Cancel a proposed switch to manual. Saved data must be byte-identical,
  and a fresh job must still select the custom skill.
- Apply a fresh preview. New jobs use manual. The approved job retains
  the original custom skill while its source remains valid.
- Modify that source. The approved job must block without fallback,
  launch or writes. A new job must still use manual.

Prove the test detects a silent save on cancellation. No downloaded skills,
live qualification, agent comparisons or runtime changes are in scope.
