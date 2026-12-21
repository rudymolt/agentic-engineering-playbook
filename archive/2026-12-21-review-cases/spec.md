# Reproducible review cases

Under the [agreed scope](alignment.md), a maintainer can prepare one
anonymous review at a time without the answer key or the new regression
test. Start from the pinned source, include the proposed change and
enough context to check it offline. Preserve the source checkout.

Both Python variants must pass the original 19 tests. Only the faulty
change must admit later skips. The documentation edit must link to an
existing target. Verify each case with evidence unavailable to the reviewer.

A second maintainer can score the same labelled observations and
reproduce the result table. Keep missed defects, false blocks, unsupported
claims, missing evidence and extra work distinct. Count attempts with
compromised isolation as inconclusive. Never present examples as agent runs.
