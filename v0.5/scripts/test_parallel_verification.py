"""CI parallelism must retain every ordinary unittest module and failure."""

from contextlib import redirect_stdout
from io import StringIO
import importlib.util
import os
import textwrap
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from parallel_verification import run_parallel, test_files


ROOT = Path(__file__).resolve().parents[2]


class ParallelVerificationTests(unittest.TestCase):
    def test_delivery_command_receives_parallel_jobs_only_when_requested(self):
        script = ROOT / "v0.5/scripts/verify-playbook.py"
        spec = importlib.util.spec_from_file_location("verify_playbook_under_test", script)
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        delivery = next(command for command in verifier.COMMANDS if verifier.DELIVERY_COMMAND in command)
        for jobs in (1, 3):
            with self.subTest(jobs=jobs), \
                    patch.object(verifier, "test_files", return_value=("test_fixture.py",)), \
                    patch.object(verifier, "run_parallel", return_value=0), \
                    patch.object(verifier.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run, \
                    redirect_stdout(StringIO()):
                self.assertEqual(verifier.main(["--skip-drift", "--jobs", str(jobs)]), 0)
                calls = [call.args[0] for call in run.call_args_list if verifier.DELIVERY_COMMAND in call.args[0]]
                expected = delivery if jobs == 1 else (*delivery, "--jobs", "3")
                self.assertEqual(calls, [expected])

    def test_benchmark_tests_run_outside_timed_edition_command(self):
        workflow = (ROOT / ".github/workflows/playbook-ci.yml").read_text()
        edition = workflow.split("  edition:", 1)[1].split("  delivery:", 1)[0]
        step = edition.split("- name: Verify public edition and content boundary", 1)[1]
        script = textwrap.dedent(step.split("run: |\n", 1)[1].split("      - name:", 1)[0])
        self.assertIn("python3 -m unittest discover -s bench -p 'test_*.py'", script)
        self.assertNotIn('"-s", "bench"', (ROOT / "v0.5/scripts/verify-playbook.py").read_text())
        with tempfile.TemporaryDirectory() as temporary:
            stub = Path(temporary) / "python3"
            stub.write_text("""#!/bin/bash
if [[ $1 == -m ]]; then
    echo benchmark
    exit "$BENCH"
fi
echo edition
exit "$EDITION"
""")
            stub.chmod(0o755)
            for verify, bench in ((0, 0), (1, 0), (0, 2), (1, 2)):
                with self.subTest(verify=verify, bench=bench):
                    env = dict(os.environ, PATH=temporary + os.pathsep + os.environ["PATH"],
                               RUNNER_TEMP=temporary, EDITION=str(verify), BENCH=str(bench))
                    result = subprocess.run(["bash", "-eo", "pipefail", "-c", script],
                                            env=env, capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, verify or bench, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), ["edition", "benchmark"])

    def test_file_shards_match_the_whole_public_suite(self):
        directory = ROOT / "v0.5/scripts"
        files = test_files(directory)
        self.assertTrue(files)
        self.assertEqual(files[:4], ("test_conductor_setup.py", "test_skill_publication.py",
                                     "test_personal_presets.py", "test_playbook_config_roles.py"))
        self.assertEqual(files[4:], tuple(sorted(files[4:])))
        self.assertEqual(len(files), len(set(files)))
        loader = unittest.TestLoader()
        whole = loader.discover(str(directory), pattern="test_*.py").countTestCases()
        sharded = sum(unittest.TestLoader().discover(str(directory), pattern=name).countTestCases()
                      for name in files)
        self.assertEqual(sharded, whole)

    def test_parallel_commands_run_every_shard_and_report_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            commands = []
            for index, exit_code in enumerate((0, 3, 0)):
                marker = root / str(index)
                commands.append((sys.executable, "-c",
                                 "from pathlib import Path; import sys; "
                                 "Path(sys.argv[1]).write_text('ran'); sys.exit(int(sys.argv[2]))",
                                 str(marker), str(exit_code)))
            output = StringIO()
            with redirect_stdout(output):
                result = run_parallel(commands, cwd=root, jobs=2)
            self.assertEqual(result, 3)
            self.assertEqual([path.read_text() for path in sorted(root.iterdir())], ["ran"] * 3)
            self.assertIn("exit 3", output.getvalue())


if __name__ == "__main__":
    unittest.main()
