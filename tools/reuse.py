"""Copy verified evidence only for unchanged, independent scenes."""

import json, shutil
from pathlib import Path
from models import Storyboard, Take
from tools.editor import duration


def reuse(
    previous: Path, out: Path, board: Storyboard, redo: str | None
) -> dict[str, Take]:
    if (previous / "project.txt").read_text() != (out / "project.txt").read_text():
        raise ValueError("Project path changed")
    old = Storyboard.model_validate_json((previous / "storyboard.json").read_text())
    eligible = {s.id for s in board.scenes if s in old.scenes and s.id != redo}
    result = {}
    for item in json.loads((previous / "verification_report.json").read_text()):
        take = Take.model_validate(item)
        if not take.passed or take.phase != "record" or take.scene not in eligible:
            continue
        stem = f"{take.scene}-record-{take.attempt}"
        if (
            take.video != f"raw_recordings/{stem}.webm"
            or take.screenshot != f"screenshots/{stem}.png"
        ):
            continue
        if not all((previous / p).is_file() for p in (take.video, take.screenshot)):
            continue
        if duration(previous / take.video) <= 0:
            continue
        for path in (take.video, take.screenshot):
            (out / path).parent.mkdir(exist_ok=True)
            shutil.copyfile(previous / path, out / path)
        take.reused_from = previous.name
        result[take.scene] = take
    return result
