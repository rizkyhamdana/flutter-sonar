"""Build the offline npm payload from this tree and a pinned Keel checkout."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

KEEL = "65104ea1f0b48ce558977ccb051c3503ae809210"
root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("keel", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    package = Path(tmp) / "package"
    shutil.copytree(root / "tools/global", package)
    shutil.copy(root / "LICENSE", package)
    shutil.copy(root / "README.md", package)
    shutil.copytree(root / "skills/flutter-sonar", package / "skills/flutter-sonar",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    git = ["git", "-C", str(args.keel)]
    paths = subprocess.check_output(git + ["ls-tree", "-r", "--name-only", KEEL,
                                          "skills", "LICENSE"], text=True).splitlines()
    for path in paths:
        dest = package / ("KEEL-LICENSE" if path == "LICENSE" else path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(subprocess.check_output(git + ["show", f"{KEEL}:{path}"]))
    subprocess.run(["npm", "pack", "--ignore-scripts", "--pack-destination",
                    str(args.output.resolve())], cwd=package, check=True)
