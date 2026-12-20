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
        for folder in ("tools", "skills", "evidence", "brand", ".agents", ".claude-plugin", ".codex-plugin", ".cursor-plugin"):
            shutil.copytree(ROOT / folder, self.app / folder)
        cmd = [sys.executable, "validate.py"]
        subprocess.run(cmd, cwd=self.app, check=True)
        (self.app / SKILL / "references/mobile.md").unlink()
        result = subprocess.run(cmd, cwd=self.app, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("mobile.md", result.stderr)


class PairingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = Path(temp.name) / "sample app"
        self.app.mkdir()
        (self.app / "pubspec.yaml").write_text("name: sample")
        self.keel = self.app / ".agents/skills/flutter-keel/SKILL.md"
        self.keel.parent.mkdir(parents=True)
        self.keel.write_text("local Keel")
        self.install = [sys.executable, ROOT / "install.py", "--project", self.app]
        self.names = ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]

    def test_pair_and_repeat(self):
        prior = b"# Local rules\r\nKeep this."
        (self.app / "AGENTS.md").write_bytes(prior)
        subprocess.run(self.install + ["--with-keel"], check=True, capture_output=True)
        script = self.app / ".agents" / SKILL / "scripts/pair.py"
        subprocess.run([sys.executable, script], cwd=self.app, check=True, capture_output=True)
        self.assertTrue((self.app / "AGENTS.md").read_bytes().startswith(prior))
        self.assertEqual(self.keel.read_text(), "local Keel")
        for name in self.names:
            text = (self.app / name).read_text()
            self.assertEqual(text.count("<!-- flutter-sonar:begin -->"), 1)
            for skill in ["flutter-sonar", "flutter-keel"]:
                self.assertIn(f".agents/skills/{skill}/SKILL.md", text)

    def test_standalone_does_not_create_rules(self):
        subprocess.run(self.install, check=True, capture_output=True)
        self.assertFalse(any((self.app / name).exists() for name in self.names))

    def test_missing_keel_stops_before_install(self):
        self.keel.unlink()
        self.assert_rejected()

    def test_modified_block_stops_before_install(self):
        (self.app / "GEMINI.md").write_text("<!-- flutter-sonar:begin -->\nlocal edits")
        self.assert_rejected()

    def test_redirected_rules_are_untouched(self):
        outside = self.app.parent / "outside"
        outside.write_text("unchanged")
        (self.app / "GEMINI.md").symlink_to(outside)
        self.assert_rejected()
        self.assertEqual(outside.read_text(), "unchanged")

    def assert_rejected(self):
        result = subprocess.run(self.install + ["--with-keel"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.app / ".agents" / SKILL).exists())
        self.assertFalse((self.app / "AGENTS.md").exists())
