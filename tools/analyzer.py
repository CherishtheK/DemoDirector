import json
from pathlib import Path
from models import ProjectAnalysis


def analyze(root: Path) -> ProjectAnalysis:
    package = json.loads((root / "package.json").read_text())
    deps = package.get("dependencies", {}) | package.get("devDependencies", {})
    if not {"react", "vite"} <= deps.keys():
        raise ValueError("Requires React and Vite")
    readme = root / "README.md"
    return ProjectAnalysis(
        name=package.get("name", root.name),
        files=sorted(
            p.name
            for p in root.iterdir()
            if not p.name.startswith(".") and p.name != "node_modules"
        )[:80],
        readme=readme.read_text(errors="replace")[:3000] if readme.is_file() else "",
        scripts=package.get("scripts", {}),
        install="npm ci" if (root / "package-lock.json").exists() else "npm install",
    )
