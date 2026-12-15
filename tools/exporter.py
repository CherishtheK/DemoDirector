from pathlib import Path
from models import Storyboard


def stamp(seconds: int) -> str:
    return f"00:{seconds//60:02}:{seconds%60:02},000"


def export(out: Path, board: Storyboard) -> None:
    cursor = 2
    script = [f"# {board.title}", board.narrative]
    cues = []
    for i, scene in enumerate(board.scenes, 1):
        end = cursor + scene.seconds
        cues.append(f"{i}\n{stamp(cursor)} --> {stamp(end)}\n{scene.caption}\n")
        script.extend([f"## {scene.title}", scene.narration])
        cursor = end
    (out / "pitch_script.md").write_text("\n\n".join(script))
    (out / "subtitles.srt").write_text("\n".join(cues))
