"""Add project guidance for an existing Flutter Sonar and Keel installation."""
from pathlib import Path

RULE = """<!-- flutter-sonar:begin -->
For Flutter tasks involving both architecture and runtime behavior (including
stale results, refresh races or navigation), read both project skills before
reviewing code. Use .agents/skills/flutter-keel/SKILL.md for architecture and
.agents/skills/flutter-sonar/SKILL.md for state ownership and regression tests.
For architecture-only audits use Keel alone. For runtime-only debugging use
Sonar alone. Skip missing skills.
<!-- flutter-sonar:end -->
"""


def plan(base):
    keel = base / ".agents/skills/flutter-keel/SKILL.md"
    if not (base / "pubspec.yaml").is_file() or not keel.is_file() or not keel.resolve().is_relative_to(base):
        raise SystemExit("Expected a Flutter project with project-local Flutter Keel")
    instructions = []
    for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
        rule = RULE
        if name == "CLAUDE.md":
            rule = rule.replace("read both project skills before", "use the Read tool on both local SKILL.md files before").replace("reviewing code.", "reviewing code. A name-based invocation may select an older global copy.")
        path = base / name
        if path.is_symlink() or (path.exists() and
                                 (not path.is_file() or path.stat().st_nlink != 1)):
            raise SystemExit(f"Review instruction path: {path}")
        content = path.read_text(encoding="utf-8") if path.exists() else ""
        if rule.strip() in content:
            continue
        if "<!-- flutter-sonar:" in content:
            raise SystemExit(f"Review modified routing instructions: {path}")
        instructions.append((path, bool(content), rule))
    return instructions


def apply(instructions):
    for path, separate, rule in instructions:
        with path.open("a", encoding="utf-8") as stream:
            stream.write(("\n\n" if separate else "") + rule)
        print(f"Added Flutter Sonar routing to {path}")


if __name__ == "__main__":
    root = Path.cwd().resolve()
    sonar = root / ".agents/skills/flutter-sonar/SKILL.md"
    if not sonar.is_file() or not sonar.resolve().is_relative_to(root):
        raise SystemExit("Run from a project with Flutter Sonar installed locally")
    apply(plan(root))
