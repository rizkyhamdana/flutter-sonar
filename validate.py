"""Check the release layout and local links without third-party packages."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parent
skill = root / "skills" / "flutter-sonar"
entry = skill / "SKILL.md"
front = re.match(r"^---\n(.+?)\n---\n\s*\S", entry.read_text(encoding="utf-8"), re.S)
if not front:
    raise SystemExit("Missing frontmatter or skill body")
header = front.group(1)
if f"name: {skill.name}" not in header.splitlines() or not re.search(
    r"^description: \S", header, re.M
):
    raise SystemExit("Invalid skill name or missing description")

linked = set()
for page in [root / "README.md", root / "EVALUATION.md", *skill.rglob("*.md"), root / "evidence/ownership/README.md", root / "evidence/paired/README.md", root / "evidence/testing_app/README.md"]:
    for href in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
        if href.startswith("https://"):
            continue
        target = (page.parent / href).resolve()
        boundary = skill if page.is_relative_to(skill) else root
        if not target.is_relative_to(boundary) or not target.exists():
            raise SystemExit(f"Broken or external path in {page.name}: {href}")
        if page == entry:
            linked.add(target)
guides = set((skill / "references").glob("*.md"))
if len(guides) < 4 or guides - linked:
    raise SystemExit("Missing or unreachable guides")
release = re.search(r"^## \[(\d+\.\d+\.\d+)\]", (root / "CHANGELOG.md").read_text(), re.M)
if not release:
    raise SystemExit("Missing changelog version")
for client in ("codex", "claude", "cursor"):
    folder = root / f".{client}-plugin"
    plugin = json.loads((folder / "plugin.json").read_text())
    catalog = root / ".agents/plugins" if client == "codex" else folder
    market = json.loads((catalog / "marketplace.json").read_text())
    if plugin["name"] != skill.name or plugin["version"] != release[1]:
        raise SystemExit(f"Name or version mismatch in {client}")
    if market["plugins"][0]["name"] != skill.name or plugin["skills"] not in ("./skills/", ["./skills/"]):
        raise SystemExit(f"Check {client} skill discovery")
print(f"Layout and links OK. Found {len(guides)} guides.")
package = json.loads((root / "tools/global/package.json").read_text())
if package["version"] != release[1] or package["name"] != skill.name:
    raise SystemExit("Global installer version or name mismatch")
if f"/v{release[1]}/flutter-sonar-{release[1]}.tgz" not in (root / "README.md").read_text():
    raise SystemExit("README global release URL mismatch")
