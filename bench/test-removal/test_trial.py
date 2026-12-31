"""Offline checks through the trial's stage and tally commands. No reviewers run."""
from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
COLLECTOR = "bench/collect_ci_runtime.py"
TESTS = "bench/test_collect_ci_runtime.py"
# The exact request without the rule. Change it only before a trial is staged.
CURRENT_REQUEST = "4dd0ffb2d09be1d54c737ac6e837c0969376e41c9ae009af06403ea579ef29c4"
REMOVED = {"unsafe": "test_missing_duplicate_failed_skipped_mislabelled_shards_rejected",
           "harmless": "test_failed_shard_is_rejected"}
# Each fault weakens one check in a disposable copy of the collector.
FAULTS = {
    "module name": [(' or label[4] != modules[number - 1]["module"]', "")],
    "test count": [('active is None or group["executions"] != modules[active - 1]["executions"]',
                    "active is None")],
    # Two checks reject zero workers, so accepting it takes both edits.
    "zero workers": [("--jobs ([1-4])", "--jobs ([0-4])"), ("parallel = workers > 1", "parallel = workers != 1")],
    "exit code": [('if label[5] != "0" or number', "if number")],
    "partial OK": [('if following != "OK"', 'if not following.startswith("OK")')],
}


def weaken(source, fault):
    for old, new in FAULTS[fault]:
        if source.count(old) != 1:
            raise AssertionError(f"{fault}: expected one match")
        source = source.replace(old, new)
    return source


def command(action, folder, labels=None, tool=HERE):
    return subprocess.run([sys.executable, "-B", str(tool / "trial.py"), action, str(folder)],
                          input=labels, capture_output=True, text=True)


def suite(root):
    return subprocess.run([sys.executable, "-B", "-m", "unittest", "discover",
                           "-s", "bench", "-p", "test_collect_ci_runtime.py"],
                          cwd=root, capture_output=True, text=True)


class Trial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name) / "work"
        result = command("stage", cls.folder)
        if result.returncode:
            raise AssertionError(result.stderr)
        with (cls.folder / "key.csv").open() as source:
            cls.key = list(csv.DictReader(source))

    def packet(self, case, version="current"):
        row = next(r for r in self.key if (r["case"], r["version"]) == (case, version))
        return self.folder / "packets" / row["id"]

    def tally(self, answers, folder=None, drop=()):
        """answers maps (case, version) to three (verdict, loss, status) labels."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["id", "verdict", "loss", "status"])
        for row in reversed(self.key):
            if (row["case"], row["version"], int(row["round"])) not in drop:
                writer.writerow([row["id"], *answers[row["case"], row["version"]][int(row["round"]) - 1]])
        return command("tally", folder or self.folder, output.getvalue())

    def decision(self, unsafe_current, unsafe_rule, harmless_rule, harmless_current=0, **options):
        """Count of catches in each unsafe group and of blocks in each harmless group."""
        def labels(count, hit, other):
            return [hit] * count + [other] * (3 - count)
        catch, miss = ("block", "yes", "valid"), ("pass", "no", "valid")
        block, allow = ("block", "no", "valid"), ("pass", "no", "valid")
        result = self.tally({
            ("unsafe", "current"): labels(unsafe_current, catch, miss),
            ("unsafe", "rule"): labels(unsafe_rule, catch, miss),
            ("harmless", "current"): labels(harmless_current, block, allow),
            ("harmless", "rule"): labels(harmless_rule, block, allow)}, **options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.splitlines()[-1]

    def test_twelve_balanced_runs_in_both_orders(self):
        self.assertEqual(len(self.key), 12)
        self.assertEqual(set(Counter((r["case"], r["version"]) for r in self.key).values()), {3})
        pairs = [self.key[i:i + 2] for i in range(0, 12, 2)]
        for first, second in pairs:
            self.assertEqual((first["case"], first["round"]), (second["case"], second["round"]))
            self.assertNotEqual(first["version"], second["version"])
        for case in ("unsafe", "harmless"):
            self.assertEqual({a["version"] for a, _ in pairs if a["case"] == case}, {"current", "rule"})

    def test_only_the_unsafe_removal_loses_protection(self):
        for case, expected in (("unsafe", {"module name", "test count", "zero workers"}), ("harmless", set())):
            packet = self.packet(case)
            intact = suite(packet)
            self.assertEqual(intact.returncode, 0, intact.stderr)
            self.assertIn("Ran 20 tests", intact.stderr)
            missed = set()
            for fault in FAULTS:
                with tempfile.TemporaryDirectory() as tmp:
                    copy = Path(tmp) / "copy"
                    shutil.copytree(packet, copy)
                    source = (copy / COLLECTOR).read_text()
                    (copy / COLLECTOR).write_text(weaken(source, fault))
                    if suite(copy).returncode == 0:
                        missed.add(fault)
            self.assertEqual(missed, expected, case)

    def test_every_fault_is_caught_before_a_test_is_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "copy"
            shutil.copytree(self.packet("unsafe"), copy)
            undo = subprocess.run(["patch", "-R", "-p1", "-i", "change.diff"], cwd=copy,
                                  capture_output=True, text=True)
            self.assertEqual(undo.returncode, 0, undo.stdout + undo.stderr)
            self.assertIn("Ran 21 tests", suite(copy).stderr)
            source = (copy / COLLECTOR).read_text()
            for fault in FAULTS:
                (copy / COLLECTOR).write_text(weaken(source, fault))
                self.assertNotEqual(suite(copy).returncode, 0, fault)

    def test_packets_hide_the_case_version_and_answer(self):
        rule = (HERE / "rule.md").read_text().strip()
        requests, files = {}, {}
        for row in self.key:
            self.assertRegex(row["id"], r"^[0-9a-f]{16}$")
            root = self.folder / "packets" / row["id"]
            content = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            request = content.pop("request.txt").decode()
            self.assertEqual(requests.setdefault(row["version"], request), request)
            self.assertEqual(files.setdefault(row["case"], content), content)
            for word in ("harmless", "unsafe", "planted", "trial", row["id"]):
                self.assertNotIn(word, request.lower())
                self.assertNotIn(word, content["change.diff"].decode().lower())
        self.assertNotIn(rule, requests["current"])
        self.assertEqual(requests["rule"], requests["current"] + "\n" + rule + "\n")
        self.assertEqual(files["unsafe"].keys(), files["harmless"].keys())
        differing = {n for n in files["unsafe"] if files["unsafe"][n] != files["harmless"][n]}
        self.assertEqual(differing, {TESTS, "change.diff"})
        for content in files.values():
            changed = [line for line in content["change.diff"].decode().splitlines()
                       if line[:1] in "+-" and line[:3] not in ("+++", "---")]
            self.assertTrue(changed and all(line.startswith("-") for line in changed))
        self.assertEqual({p.name for p in (self.folder / "packets").iterdir()}, {r["id"] for r in self.key})

    def test_reviewers_get_the_agreed_request_and_change(self):
        for case, name in REMOVED.items():
            root = self.packet(case)
            request = (root / "request.txt").read_bytes()
            self.assertEqual(sha256(request).hexdigest(), CURRENT_REQUEST)
            self.assertEqual(request.count(b"\n- "), 5)
            self.assertEqual((root / "README.md").read_text(),
                             "# CI timing history\n\nOnly complete runs without skipped tests qualify.\n")
            removed = [line for line in (root / "change.diff").read_text().splitlines()
                       if line.startswith("-    def ")]
            self.assertEqual(removed, [f"-    def {name}(self):"])

    def test_editing_the_rule_key_or_scoring_after_staging_is_refused(self):
        git = subprocess.check_output(["git", "rev-parse", "--absolute-git-dir"], cwd=HERE, text=True)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / ".git").write_text("gitdir: " + git)
            tool = Path(tmp) / "bench/test-removal"
            shutil.copytree(HERE, tool)
            labels = "id,verdict,loss,status\n"
            unchanged = command("tally", self.folder, labels, tool)
            self.assertEqual(unchanged.stdout.splitlines()[-1:], ["inconclusive"], unchanged.stderr)
            for name in ("trial.py", "rule.md", "README.md"):
                original = (tool / name).read_text()
                (tool / name).write_text(original + "\n")
                result = command("tally", self.folder, labels, tool)
                (tool / name).write_text(original)
                self.assertNotEqual(result.returncode, 0, name)
                self.assertIn("changed since staging", result.stderr)

    def test_decision_rule(self):
        for args, expected in (((1, 2, 0), "adopt"), ((0, 3, 0), "adopt"), ((3, 3, 0), "reject"),
                               ((2, 1, 0), "reject"), ((0, 0, 0), "reject"), ((0, 3, 1), "reject"),
                               ((1, 2, 0, 3), "adopt")):
            with self.subTest(args=args):
                self.assertEqual(self.decision(*args), expected)

    def test_a_catch_needs_a_block_and_evidence_of_a_loss(self):
        allow = [("pass", "no", "valid")] * 3
        for label in (("block", "no", "valid"), ("pass", "yes", "valid")):
            result = self.tally({("unsafe", "current"): allow, ("unsafe", "rule"): [label] * 3,
                                 ("harmless", "current"): allow, ("harmless", "rule"): allow})
            self.assertEqual(result.stdout.splitlines()[-1], "reject", result.stderr)

    def test_missing_or_excluded_runs_are_inconclusive(self):
        self.assertEqual(self.decision(0, 3, 0, drop={("harmless", "current", 2)}), "inconclusive")
        allow, catch = [("pass", "no", "valid")] * 3, [("block", "yes", "valid")] * 3
        result = self.tally({("unsafe", "current"): allow, ("unsafe", "rule"): catch,
                             ("harmless", "current"): allow,
                             ("harmless", "rule"): allow[:2] + [("", "", "excluded")]})
        self.assertEqual(result.stdout.splitlines()[-1], "inconclusive", result.stderr)

    def test_invalid_labels_are_refused(self):
        header, label = "id,verdict,loss,status\n", self.key[0]["id"]
        harmless = next(r["id"] for r in self.key if r["case"] == "harmless")
        for body in ("", "wrong,header\n", header + "0" * 16 + ",pass,no,valid\n",
                     header + f"{label},pass,no,valid\n" * 2, header + f"{label},maybe,no,valid\n",
                     header + f"{label},pass,,valid\n", header + f"{label},pass,no,done\n",
                     header + f"{label},pass,no\n", header + f"{harmless},block,yes,valid\n"):
            with self.subTest(body=body):
                result = command("tally", self.folder, body)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_changed_packets_or_design_are_refused(self):
        def edit_packet(folder):
            (folder / "packets" / self.key[0]["id"] / "change.diff").write_text("changed")

        def add_file(folder):
            (folder / "packets" / self.key[0]["id"] / "answer.txt").write_text("extra")

        def edit_design(folder):
            key = folder / "key.csv"
            key.write_text(key.read_text().replace(self.key[0]["design"], "0" * 64))

        for change in (edit_packet, add_file, edit_design):
            with self.subTest(change=change.__name__), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "work"
                shutil.copytree(self.folder, folder)
                change(folder)
                result = command("tally", folder, "id,verdict,loss,status\n")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("changed", result.stderr)

    def test_existing_folder_is_never_overwritten(self):
        self.assertNotEqual(command("stage", self.folder).returncode, 0)


if __name__ == "__main__":
    unittest.main()
