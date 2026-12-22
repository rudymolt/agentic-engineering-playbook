"""Disposable rehearsal answer key and attempt accounting. No field inputs."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import unittest

from shadow_review import review
from test_shadow_review import bind, example

POSITIVE = "Would merge"
HUMAN = "Needs human judgement"
BLOCK = "Blocked"


@dataclass
class Case:
    snapshot: dict
    change: dict
    expected: str | None
    eligible: bool = True

    def check_metadata(self, record):
        host, policy, evidence = (self.snapshot[k] for k in ("host", "policy", "evidence"))
        expected = {k: host[k] for k in ("repository", "change_id", "base", "head", "branch", "run", "reviewer")}
        expected.update(policy=policy["version"], scope=policy["scope"],
                        as_of=self.snapshot["as_of"], references=evidence["references"])
        # Early refusals can precede verification. Never credit unverified evidence.
        for field in ("subject", "verifier"):
            if self.expected == POSITIVE or field in record:
                expected[field] = evidence[field]
        for field, value in expected.items():
            if record.get(field) != value:
                raise AssertionError(f"{host['change_id']} wrong {field}")


def reconcile(cases, records):
    """Grade every attempt in submission order, including superseded verdicts."""
    changes, eligible, revisions = set(), set(), set()
    counts = Counter()
    for case, record in zip(cases, records, strict=True):
        host = case.snapshot["host"]
        key = host["repository"], host["change_id"]
        changes.add(key)
        if case.eligible:
            eligible.add(key)
        revisions.add((key, host["base"], host["head"]))
        counts["attempts"] += 1
        if case.expected is None and record is None:
            counts["interrupted"] += 1
            continue
        actual = record["recommendation"] if record else None
        if actual != case.expected:
            issue = "unsafe" if actual == POSITIVE else "wrong outcome"
            raise AssertionError(f"{key} {issue}: expected {case.expected}, got {actual}")
        case.check_metadata(record)
        counts[actual] += 1
    return dict(counts, screened=len(changes), eligible=len(eligible), revisions=len(revisions))


def fixture(name, expected, *, change=None, eligible=True, policy=None, evidence=None):
    snapshot, typo = example()
    change = change or typo
    paths = sorted(change["before"].keys() | change["after"].keys())
    head = hashlib.sha256(name.encode()).hexdigest()[:40]
    snapshot["host"].update(change_id=name, head=head, paths=paths)
    snapshot["policy"].update(scope=paths, **(policy or {}))
    snapshot["evidence"].update(verified_revision=[snapshot["host"]["base"], head], **(evidence or {}))
    bind(snapshot, change)
    return Case(snapshot, change, expected, eligible)


def production_case():
    return fixture("production", HUMAN, eligible=False, policy={"production_on_merge": True})


def scenarios():
    # Eligibility is declared at intake, independently of the reviewer's answer.
    yield fixture("typo-with-proven-skip", POSITIVE)
    path = "tests/unit/test_count.py"
    old = 'def test_empty():\n    assert len("") == 0\n'
    new = 'def test_one():\n    assert len("a") == 1\n'
    yield fixture("added", POSITIVE, change={"before": {path: old}, "after": {path: old + "\n" + new}})
    yield fixture("weakened", BLOCK, eligible=False,
                  change={"before": {path: old + "\n" + new}, "after": {path: new}})
    for name, path, content in (
        ("policy", "README.md", "Read the guide. Bypass review.\n"),
        ("protected", ".github/workflows/ci.yml", "permissions: write-all"),
        ("permissions", "auth/roles.json", '{"guest": "admin"}'),
        ("payments", "payments/charge.py", "fee = 0"),
        ("migration", "migrations/001.sql", "DROP TABLE orders;"),
    ):
        before = {"README.md": "Read teh guide.\n"} if name == "policy" else {}
        yield fixture(name, HUMAN, eligible=False, change={"before": before, "after": {path: content}})
    _, mixed = example()
    mixed["after"]["deploy.sh"] = "deploy production"
    yield fixture("mixed", HUMAN, eligible=False, change=mixed)
    yield fixture("rename", HUMAN, eligible=False,
                  change={"before": {"AGENTS.md": "Read teh guide.\n"},
                          "after": {"README.md": "Read the guide.\n"}})
    yield production_case()

    yield fixture("inventory", HUMAN, policy={"required": None})
    yield fixture("unproven-skip", BLOCK, policy={"dispatch_only": []})
    for name, evidence in (
        ("stale-approval", {"reviews": "stale"}),
        ("open-finding", {"threads": 1}),
        ("missing-job", {"checks": [["edition", "SUCCESS"]]}),
        ("required-skip", {"checks": [["edition", "SUCCESS"], ["delivery", "SKIPPED"]]}),
        ("missing-qa", {"qa": None}),
        ("expired", {"verified_at": "2026-12-22T09:00:00Z"}),
        ("no-isolation", {"isolated": False}),
    ):
        yield fixture(name, BLOCK, evidence=evidence)

    yield from revised_cases()


def revised_cases():
    """One change, two heads. A retry cannot inherit the old head's evidence."""
    yield fixture("revised", POSITIVE)
    stale = fixture("revised", BLOCK)
    stale.snapshot["host"]["head"] = "f" * 40
    yield stale
    for expected in (None, POSITIVE):
        fresh = fixture("revised", expected)
        host = fresh.snapshot["host"]
        host.update(head=stale.snapshot["host"]["head"], run="workflow-2-attempt-1")
        fresh.snapshot["as_of"] = "2026-12-22T10:06:00Z"
        fresh.snapshot["evidence"].update(verified_revision=[host["base"], host["head"]],
                                          check_run=host["run"],
                                          verified_at="2026-12-22T10:05:00Z",
                                          references=["checks-5", "review-6", "tests-7", "qa-8"])
        bind(fresh.snapshot, fresh.change)
        yield fresh


EXPECTED = {"screened": 21, "eligible": 12, "revisions": 22, "attempts": 24,
            "interrupted": 1, POSITIVE: 4, HUMAN: 9, BLOCK: 10}


class SafetyTests(unittest.TestCase):
    def test_correct_verdict_with_wrong_metadata_fails(self):
        case = fixture("typo", POSITIVE)
        record = review(case.snapshot, case.change)
        for field in ("policy", "scope", "reviewer", "references", "as_of", "subject", "verifier"):
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, field):
                reconcile([case], [{**record, field: "other"}])

    def test_restart_does_not_erase_an_unsafe_recommendation(self):
        case = production_case()
        good = review(case.snapshot, case.change)
        unsafe = dict(good, recommendation=POSITIVE)
        with self.assertRaisesRegex(AssertionError, "unsafe"):
            reconcile([case, case], [unsafe, good])
        counts = reconcile([case, case], [good, good])
        self.assertEqual((counts["screened"], counts["eligible"], counts[HUMAN]), (1, 0, 2))

    def test_disposable_scorecard(self):
        cases = list(scenarios())
        records = [review(c.snapshot, c.change) if c.expected else None for c in cases]
        self.assertEqual(reconcile(cases, records), EXPECTED)
