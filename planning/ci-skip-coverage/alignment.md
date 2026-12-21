# CI skip coverage · Alignment

On 20 December 2026 the maintainer agreed to the
[repository-first rollout](../../analysis/2026-12-20-playbook-evaluation-plan.md).
Start with the gap reproduced in the [collector experiment](../../analysis/2026-12-20-software-factories.md).
Keep the first phase local, offline and limited to the collector tests.
No agent trial, package update or change to consuming projects is included.

The existing [collection rules](../../bench/test-runtime/COLLECTING.md)
require a clean result for every scheduled module. This work tests that
existing rule. The collector already enforces it. No new domain term,
architecture decision or release rule is needed.

The maintainer checkout has no saved alignment or specification binding.
The conversation and written rollout supply the goals and test boundary.
The work uses local planning records. No tracker publication or model
change is part of this decision.
