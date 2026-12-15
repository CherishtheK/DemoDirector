"""Read reviewed files from a tagged Pocket commit without changing the checkout."""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from prepare_pocket import ROOT, SOURCE, git


@contextmanager
def release(repo: Path, tag: str, *, trusted: bool):
    if not trusted or repo.resolve() != ROOT.resolve() or tag not in {"v1", "v2"}:
        raise PermissionError(
            "Only the authorized local Pocket releases are available."
        )
    sha = git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
    with TemporaryDirectory(prefix="pocket-") as tmp:
        work = Path(tmp)
        for name in (
            "package.json",
            "package-lock.json",
            "index.html",
            "style.css",
            "main.jsx",
            "README.md",
            "release.json",
        ):
            content = git("show", f"{sha}:{name}")
            expected = SOURCE / (tag + ".json" if name == "release.json" else name)
            if content != expected.read_text().strip():
                raise ValueError(f"Unreviewed release file: {name}")
            (work / name).write_text(content + "\n")
        deps = ROOT / "node_modules"
        if not (deps / "vite/bin/vite.js").is_file():
            raise FileNotFoundError("Install the prepared Pocket dependencies first.")
        (work / "node_modules").symlink_to(deps, target_is_directory=True)
        yield work, sha
