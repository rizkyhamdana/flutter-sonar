"""Replay reviewed method candidates against a pinned local flutter/samples checkout."""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap

REV = "6e54d9000b5d39be3e29c4938a248da570579347"
HERE = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 replay.py /path/to/flutter-samples")
repo = Path(sys.argv[1]).resolve(strict=True)


def git(*args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def run_tests(name, expected, fail=False):
    proc = subprocess.run(["flutter", "test", "--no-pub", "-r", "expanded"],
                          cwd=app, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if fail:
        valid = (proc.returncode == 1 and "+9 -2:" in proc.stdout
                 and "Actual: [7, 3, 7]" in proc.stdout
                 and "Actual: [[], [7], [7, 3], [3], [3], [3, 7]]" in proc.stdout)
    else:
        valid = proc.returncode == 0 and f"+{expected}: All tests passed!" in proc.stdout
    if not valid:
        raise SystemExit(proc.stdout)
    print(name, "9 passed, 2 expected failures" if fail else f"{expected} passed", flush=True)


with tempfile.TemporaryDirectory(prefix="sonar-replay-") as tmp:
    app = Path(tmp)
    for path in git("ls-tree", "-r", "--name-only", REV, "testing_app/lib",
                    "testing_app/test", "testing_app/pubspec.yaml").decode().splitlines():
        dest = app / Path(path).relative_to("testing_app")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git("show", f"{REV}:{path}"))
    spec = app / "pubspec.yaml"
    spec.write_text(spec.read_text().replace("resolution: workspace\n", "").replace(
        "  analysis_defaults:\n    path: ../analysis_defaults\n", ""))
    shutil.copyfile(HERE / "pubspec.lock", app / "pubspec.lock")
    subprocess.run(["flutter", "pub", "get", "--enforce-lockfile"], cwd=app, check=True)
    model = app / "lib/models/favorites.dart"
    original = model.read_text()
    run_tests("Upstream", 9)
    shutil.copyfile(HERE / "contract_test.dart", app / "test/contract_test.dart")
    run_tests("New contract against upstream", 9, fail=True)
    for client in ("codex", "claude", "agy"):
        methods = (HERE / f"{client}.dart.txt").read_text()
        model.write_text(original[:original.index("  void add(")] +
                         textwrap.indent(methods.rstrip(), "  ") + "\n}\n")
        run_tests(client, 11)
