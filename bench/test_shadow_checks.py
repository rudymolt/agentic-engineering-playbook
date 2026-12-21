"""Offline acceptance cases for the shadow check audit. No host credentials."""
from dataclasses import replace
import unittest

from shadow_checks import Check, Run, assess


# Synthetic identities. Only the four job names and conclusions replay the observed pattern.
RUN = Run("sample/project", "main", "base-1", "head-1", "pull_request", "run-1")
REQUIRED = frozenset({"edition", "delivery"})
OPTIONAL = frozenset({"checkpoint-baseline", "checkpoint-qualification"})
SUCCESS = (Check("edition", "SUCCESS", RUN), Check("delivery", "SUCCESS", RUN))
SKIPS = (Check("checkpoint-baseline", "SKIPPED", RUN),
         Check("checkpoint-qualification", "SKIPPED", RUN))
# Independent fixture for the target workflow's two dispatch-only jobs.
PROOFS = frozenset((RUN, name) for name in OPTIONAL)


class ShadowCheckTests(unittest.TestCase):
    def test_observed_pattern_requires_both_skip_proofs(self):
        results = SUCCESS + SKIPS
        self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, results, PROOFS), "clear")
        for proof in PROOFS:
            with self.subTest(proof=proof):
                self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, results, {proof}), "blocked")

    def test_completeness_and_identity(self):
        for label, checks, expected in (
            ("all required", SUCCESS, "clear"),
            ("no results", (), "blocked"),
            ("missing required", SUCCESS[:1], "blocked"),
            ("duplicate job", SUCCESS + SUCCESS[:1], "blocked"),
            ("unclassified", SUCCESS + (Check("unknown", "SUCCESS", RUN),), "human"),
            ("optional success", SUCCESS + (replace(SKIPS[0], result="SUCCESS"),), "clear"),
        ):
            with self.subTest(label=label):
                self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, checks, PROOFS), expected)
        for field in vars(RUN):
            stale = replace(RUN, **{field: "other"})
            with self.subTest(field=field):
                checks = (replace(SUCCESS[0], run=stale), SUCCESS[1])
                self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, checks, PROOFS), "blocked")
                old_proofs = {(stale, name) for name in OPTIONAL}
                self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, SUCCESS + SKIPS, old_proofs), "blocked")

    def test_unusable_policy_cannot_clear_checks(self):
        for required, optional in ((None, OPTIONAL), (frozenset(), OPTIONAL),
                                   (REQUIRED, None), (REQUIRED, REQUIRED | OPTIONAL)):
            with self.subTest(required=required, optional=optional):
                self.assertEqual(assess(RUN, required, optional, SUCCESS, PROOFS), "human")

    def test_unresolved_results_veto_even_with_a_skip_proof(self):
        for result in ("PENDING", "QUEUED", "IN_PROGRESS", "FAILURE", "CANCELLED", "TIMED_OUT",
                       "STALE", "NEUTRAL", "UNKNOWN", "", None, "SKIPPED"):
            with self.subTest(result=result):
                required_skip = PROOFS | {(RUN, "edition")}
                failed = (replace(SUCCESS[0], result=result), SUCCESS[1])
                self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, failed, required_skip), "blocked")
                if result != "SKIPPED":
                    extra = replace(SKIPS[0], result=result)
                    self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, SUCCESS + (extra,), PROOFS), "blocked")

    def test_missing_evidence_and_unidentified_run(self):
        self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, None, PROOFS), "blocked")
        self.assertEqual(assess(RUN, REQUIRED, OPTIONAL, SUCCESS + SKIPS, None), "blocked")
        for field in vars(RUN):
            incomplete = replace(RUN, **{field: ""})
            checks = tuple(replace(check, run=incomplete) for check in SUCCESS)
            with self.subTest(field=field):
                self.assertEqual(assess(incomplete, REQUIRED, OPTIONAL, checks, PROOFS), "blocked")
