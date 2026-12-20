"""Exercise the global CLI without touching real user settings."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILES = (".codex/AGENTS.md", ".claude/CLAUDE.md", ".gemini/GEMINI.md")
NAMES = ("flutter-sonar", "flutter-keel", "keel-audit", "keel-check", "keel-fix", "keel-init")


class GlobalInstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.home = base / "user with spaces"
        self.home.mkdir()
        self.cli = base / "install.cjs"
        shutil.copy(ROOT / "tools/global/install.cjs", self.cli)
        for name in NAMES:
            d = base / "skills" / name
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text(name)
        self.rules = [self.home / f for f in FILES]
        self.rules[0].parent.mkdir()
        self.rules[0].write_bytes(b"Existing instructions\r\n")

    def invoke(self, *args, ok=True):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        p = subprocess.run(["node", self.cli, *args], env=env, cwd=self.home,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout

    def test_install_repeat_and_unpair(self):
        self.invoke("--global-pair", "--dry-run")
        self.assertFalse((self.home / ".agents").exists())
        self.invoke("--global-pair")
        self.assertIn("up to date", self.invoke("--global-pair"))
        for file in self.rules:
            text = file.read_text()
            self.assertEqual(text.count("flutter-sonar-global:begin"), 1)
            for name in NAMES[:2]:
                folder = ".claude" if file == self.rules[1] else ".agents"
                self.assertIn(str(self.home / folder / "skills" / name / "SKILL.md"), text)
        self.invoke("--unpair")
        self.assertEqual(self.rules[0].read_bytes(), b"Existing instructions\r\n")
        self.assertIn("up to date", self.invoke("--unpair"))
        for name in NAMES:
            for folder in (".agents", ".claude"):
                self.assertEqual((self.home / folder / "skills" / name / "SKILL.md").read_text(), name)

    def test_local_edits_prevent_partial_install(self):
        file = self.home / ".claude/skills/keel-init/SKILL.md"
        file.parent.mkdir(parents=True)
        file.write_text("custom")
        self.invoke("--global-pair", ok=False)
        self.assertFalse((self.home / ".agents").exists())
        self.assertEqual(file.read_text(), "custom")

    def test_changed_rule_is_preserved(self):
        self.invoke("--global-pair")
        self.rules[-1].write_text("<!-- flutter-sonar-global:begin --> edited")
        self.invoke("--unpair", ok=False)
        self.assertIn("flutter-sonar-global", self.rules[0].read_text())

    def test_redirected_settings_refused(self):
        self.rules[-1].parent.mkdir()
        self.rules[-1].symlink_to(self.rules[0])
        self.invoke("--global-pair", ok=False)
        self.assertFalse((self.home / ".agents").exists())

    def test_shared_claude_skill_link_preserved(self):
        link = self.home / ".claude/skills/flutter-sonar"
        link.parent.mkdir(parents=True)
        link.symlink_to("../../.agents/skills/flutter-sonar")
        self.invoke("--global-pair")
        self.assertTrue(link.is_symlink())
        self.assertEqual((link / "SKILL.md").read_text(), "flutter-sonar")
