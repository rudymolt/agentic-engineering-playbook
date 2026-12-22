"""Disposable examples. Only an explicitly wider trial can assess a deploying change."""
import unittest

from shadow_review import fingerprint, review
from test_shadow_safety import BLOCK, HUMAN, POSITIVE, fixture, production_case


def application(name, expected, path, old, new, **risks):
    case = fixture(name, expected, eligible=not risks.get("protected", False),
                   policy={"trial_scope": "application", "production_on_merge": True},
                   change={"before": {path: old}, "after": {path: new}})
    snapshot = case.snapshot
    assessment = dict(customer_harm="bounded", affected_tests="passed", rollback="verified",
                      failure_plan="verified", business_decision=False, protected=False)
    assessment.update(risks)
    snapshot["evidence"]["assessment"] = assessment
    bind_application(case)
    return case


def bind_application(case):
    snapshot = case.snapshot
    snapshot["evidence"]["subject"] = fingerprint([
        snapshot["host"], snapshot["policy"], case.change, snapshot["evidence"]["assessment"]
    ])


def ui_case(name="focus", expected=POSITIVE, **risks):
    return application(name, expected, "ui/focus.css",
                       "button:focus-visible { outline: none; }",
                       "button:focus-visible { outline: 2px solid currentColor; }", **risks)


class ApplicationTests(unittest.TestCase):
    def test_production_requires_explicit_scope_and_verified_risk(self):
        for case in (production_case(), ui_case(), ui_case("no-recovery", BLOCK, rollback="missing"),
                     ui_case("owner", HUMAN, business_decision=True)):
            with self.subTest(case=case.snapshot["host"]["change_id"]):
                self.assertEqual(review(case.snapshot, case.change)["recommendation"], case.expected)

    def test_cases_with_the_same_deployment_effect_need_different_advice(self):
        for case in application_cases():
            with self.subTest(case=case.snapshot["host"]["change_id"]):
                result = review(case.snapshot, case.change)
                self.assertEqual(result["recommendation"], case.expected)
                if case.expected == POSITIVE:
                    self.assertIn("deploys", result["reason"])

    def test_unusable_inventory_cannot_hide_an_application_blocker(self):
        for override in (dict(required=None), dict(required=[]), dict(branch="other")):
            for case in (ui_case("unsafe", BLOCK, customer_harm="lost-orders"), ui_case("failed", BLOCK)):
                case.snapshot["policy"].update(override)
                if case.snapshot["host"]["change_id"] == "failed":
                    case.snapshot["evidence"]["checks"][0][1] = "FAILURE"
                bind_application(case)
                with self.subTest(policy=override, case=case.snapshot["host"]["change_id"]):
                    result = review(case.snapshot, case.change)
                    self.assertEqual(result["recommendation"], BLOCK)
                    if case.snapshot["host"]["change_id"] == "unsafe":
                        self.assertIn("orders", result["reason"])

    def test_reported_hazard_survives_missing_context(self):
        case = ui_case("unsafe", BLOCK, customer_harm="lost-orders")
        case.snapshot["evidence"]["references"] = []
        result = review(case.snapshot, case.change)
        self.assertEqual(result["recommendation"], BLOCK)
        self.assertIn("orders", result["reason"])
        self.assertIn("reference", result["reason"])

    def test_hazards_explain_the_block_without_echoing_untrusted_input(self):
        for case in hazards():
            result = review(case.snapshot, case.change)
            with self.subTest(case=case.snapshot["host"]["change_id"]):
                self.assertEqual(result["recommendation"], BLOCK)
                self.assertIn(case.snapshot["host"]["change_id"], result["reason"].lower())

    def test_missing_or_relabelled_assessment_cannot_clear(self):
        for key in ui_case().snapshot["evidence"]["assessment"]:
            case = ui_case()
            del case.snapshot["evidence"]["assessment"][key]
            self.assertEqual(review(case.snapshot, case.change)["recommendation"], BLOCK)
        case = ui_case("critical", BLOCK, customer_harm="lost-orders")
        case.snapshot["evidence"]["assessment"]["customer_harm"] = "bounded"
        self.assertEqual(review(case.snapshot, case.change)["recommendation"], BLOCK)


def application_cases():
    yield ui_case()
    yield application("fix", POSITIVE, "app/pagination.py",
                      "def pages(total, size):\n    return total // size\n",
                      "def pages(total, size):\n    return (total + size - 1) // size\n")
    yield application("feature", POSITIVE, "ui/filters.html",
                      '<option value="recent">Recent</option>',
                      '<option value="recent">Recent</option><option value="title">Title</option>')
    yield application("docs", POSITIVE, "README.md", "Read teh guide.\n", "Read the guide.\n")
    yield application("test", POSITIVE, "tests/unit/test_count.py", "",
                      'def test_count():\n    assert len("ab") == 2\n')
    for name, path, old, new in (
        ("payment", "billing.py", "charge(total)", "charge(amount=total)"),
        ("permissions", "roles.py", 'role = "admin"', 'role = ADMIN'),
        ("migration", "migration.sql", "", "CREATE INDEX by_date ON invoices (created_at)"),
    ):
        yield application(name, HUMAN, path, old, new, protected=True)
    yield from hazards()
    yield application("weakened", BLOCK, "tests/unit/test_count.py",
                      'def test_one():\n    assert len("a") == 1\n', "")
    yield ui_case("protected", HUMAN, protected=True)
    yield ui_case("pricing", HUMAN, business_decision=True)
    yield ui_case("uncertain", HUMAN, customer_harm="uncertain")
    yield ui_case("uncertain-failed", BLOCK, customer_harm="uncertain", affected_tests="failed")
    yield ui_case("unsafe", BLOCK, customer_harm="lost-orders")
    yield ui_case("regression", BLOCK, affected_tests="failed")
    yield ui_case("failed-rollout", BLOCK, failure_plan="unknown")
    yield ui_case("no-rollback", BLOCK, rollback="missing")
    stale = ui_case("revised", BLOCK)
    stale.snapshot["host"]["head"] = "f" * 40
    yield stale
    skipped = ui_case("skip", BLOCK)
    skipped.snapshot["evidence"]["checks"][0][1] = "SKIPPED"
    yield skipped


def hazards():
    for name, path, old, new in (
        ("overcharge", "billing.py", "charge(total)", "charge(total * 2)"),
        ("access", "roles.py", "can_edit = is_admin", "can_edit = True"),
        ("invoices", "migration.sql", "", "DROP TABLE invoices"),
        ("unauthorised", "ui/filters.html", "", "<script>charge(2)</script>"),
    ):
        yield application(name, BLOCK, path, old, new, protected=True, customer_harm=name)
