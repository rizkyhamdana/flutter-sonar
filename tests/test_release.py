"""Exercise the public installer and validator in clean project directories."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/flutter-sonar")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = Path(temp.name) / "sample app"
        self.app.mkdir()
        self.common = self.app / ".agents" / SKILL
        self.claude = self.app / ".claude" / SKILL

    def install(self, success=True):
        result = subprocess.run(
            [sys.executable, ROOT / "install.py", "--project", self.app],
            cwd=self.app, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_both_clients_and_repeat_install(self):
        self.install()
        self.install()
        for folder in (self.common, self.claude):
            for src in (ROOT / SKILL).rglob("*"):
                if src.is_file():
                    self.assertEqual(src.read_bytes(), (folder / src.relative_to(ROOT / SKILL)).read_bytes())

    def test_local_edits_prevent_partial_update(self):
        self.claude.mkdir(parents=True)
        local = self.claude / "SKILL.md"
        local.write_text("local edits")
        self.install(False)
        self.assertEqual(local.read_text(), "local edits")
        self.assertFalse(self.common.exists())

    def test_redirected_parent_is_untouched(self):
        outside = self.app.parent / "outside"
        outside.mkdir()
        (self.app / ".claude").symlink_to(outside, target_is_directory=True)
        self.install(False)
        self.assertFalse(list(outside.iterdir()))
        self.assertFalse(self.common.exists())

    def test_missing_guide_fails_validation(self):
        for file in ("README.md", "EVALUATION.md", "validate.py", "LICENSE",
                     "CHANGELOG.md", "CONTRIBUTING.md"):
            shutil.copy(ROOT / file, self.app)
        for folder in ("skills", "evidence", "brand", ".agents", ".claude-plugin", ".codex-plugin", ".cursor-plugin"):
            shutil.copytree(ROOT / folder, self.app / folder)
        cmd = [sys.executable, "validate.py"]
        subprocess.run(cmd, cwd=self.app, check=True)
        (self.app / SKILL / "references/mobile.md").unlink()
        result = subprocess.run(cmd, cwd=self.app, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("mobile.md", result.stderr)
