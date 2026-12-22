"""Test the private recorder without requiring Linux namespaces in normal CI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from shadow_rehearsal import save


class PrivateRecordTests(unittest.TestCase):
    def test_no_run_by_default(self):
        command = [sys.executable, "-ISB", str(Path(__file__).with_name("shadow_rehearsal.py"))]
        result = subprocess.run(command, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"--rehearse", result.stderr)

    def test_private_append_only_attempts(self):
        with tempfile.TemporaryDirectory() as root:
            store = Path(root).resolve()
            save(store, {"attempt": "a" * 32, "recommendation": "Blocked"})
            first, = store.iterdir()
            self.assertEqual(first.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                save(store, {"attempt": "a" * 32, "recommendation": "Would merge"})
            save(store, {"attempt": "b" * 32, "recommendation": "Would merge"})
            self.assertEqual(len(list(store.iterdir())), 2)
            self.assertEqual(json.loads(first.read_bytes())["recommendation"], "Blocked")

    def test_refuse_shared_linked_or_worktree_storage(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root).resolve()
            private = base / "private"
            private.mkdir(mode=0o700)
            link = base / "linked"
            link.symlink_to(private)
            shared = base / "shared"
            shared.mkdir()
            shared.chmod(0o755)
            checkout = base / "repo"
            checkout.mkdir()
            (checkout / ".git").touch()
            sub = checkout / "ignored"
            sub.mkdir(mode=0o700)
            for store in (shared, link, sub):
                with self.subTest(directory=store.name):
                    with self.assertRaises(ValueError):
                        save(store, {"attempt": "c" * 32})
                    self.assertEqual(list(store.iterdir()), [])
