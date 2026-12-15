"""Build two local Git releases from reviewed source. No downloads or npm scripts."""

import shutil
import subprocess
from pathlib import Path
from config import BASE

SOURCE = BASE / "examples/pocket"
ROOT = BASE / "outputs/prepared/pocket"


def git(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def prepare() -> None:
    ROOT.mkdir(parents=True, exist_ok=False)
    subprocess.run(["git", "init", "-q", "-b", "main", str(ROOT)], check=True)
    git("config", "user.name", "DemoDirector Fixture")
    git("config", "user.email", "fixture@example.invalid")
    (ROOT / ".gitignore").write_text("node_modules/\n")
    for path in SOURCE.iterdir():
        if path.name in {
            "index.html",
            "main.jsx",
            "style.css",
            "README.md",
            "package.json",
            "package-lock.json",
        }:
            shutil.copyfile(path, ROOT / path.name)
    for version, change in [
        ("v1", "Show transactions and spending report"),
        ("v2", "Rename Spending report to Insights and add Budgets"),
    ]:
        shutil.copyfile(SOURCE / f"{version}.json", ROOT / "release.json")
        git("add", "--all")
        git("commit", "-qm", change)
        git("tag", version)
        print(version, git("rev-parse", "--short", "HEAD"))


if __name__ == "__main__":
    prepare()
