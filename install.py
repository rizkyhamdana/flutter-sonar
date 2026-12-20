"""Install Flutter Sonar without replacing local changes."""
import argparse
from pathlib import Path
import shutil
import runpy

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--project", type=Path, help="Existing project directory")
parser.add_argument("--with-keel", action="store_true",
                    help="Add project instructions for mixed reviews with installed Flutter Keel")
args = parser.parse_args()
if args.with_keel and not args.project:
    parser.error("--with-keel requires --project")
base = (args.project or Path.home()).expanduser().resolve(strict=True)
src = Path(__file__).resolve().parent / "skills" / "flutter-sonar"


def snapshot(folder):
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise SystemExit(f"Review symlink before installing: {path}")
        if path.is_file():
            files[path.relative_to(folder)] = path.read_bytes()
    return files


if not base.is_dir() or src.is_symlink():
    raise SystemExit("Expected a project directory and a local skill folder")
files = snapshot(src)
if Path("SKILL.md") not in files:
    raise SystemExit("Missing SKILL.md")
pending = []
for parent in [".agents", ".claude"]:
    dest = base / parent / "skills" / src.name
    for part in (base / parent, dest.parent):
        if part.is_symlink() or (part.exists() and not part.is_dir()):
            raise SystemExit(f"Review installation path: {part}")
    if dest.is_symlink() or (dest.exists() and snapshot(dest) != files):
        raise SystemExit(f"Existing installation differs. Review {dest}")
    if not dest.exists():
        pending.append(dest)
instructions = []
if args.with_keel:
    pairing = runpy.run_path(str(src / "scripts/pair.py"))
    instructions = pairing["plan"](base)

for dest in pending:
    shutil.copytree(src, dest)
    print(f"Installed {dest}")
if instructions:
    pairing["apply"](instructions)
if not pending and not instructions:
    print("Already installed.")
