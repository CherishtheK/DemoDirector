"""Compose a transparent browser window with fixed, resolution-independent graphics."""

import subprocess
from pathlib import Path
from typing import Protocol
from PIL import Image, ImageDraw, ImageFont
from models import Storyboard, Take
from config import Style


class Renderer(Protocol):
    def render(
        self, out: Path, board: Storyboard, takes: list[Take], style: Style
    ) -> Path: ...


def duration(path: Path) -> float:
    seconds = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        timeout=15,
    )
    return float(seconds)


def font(size: int):
    for name in ("Arial Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def fitted(
    draw: ImageDraw.ImageDraw, xy: tuple, text: str, size: int, color: str
) -> None:
    text = " ".join(text.split())
    while size > 18 and draw.textlength(text, font=font(size)) > 1120:
        size -= 2
    while draw.textlength(text, font=font(size)) > 1120:
        text = text[:-4] + "..."
    draw.text(xy, text, font=font(size), anchor="mm", fill=color)


def artwork(
    path: Path, style: Style, label: str, line: str, card: bool
) -> tuple[int, int, int]:
    image = Image.new("RGBA", (1280, 720), style.background)
    draw = ImageDraw.Draw(image)
    height = (720 - 94 - style.padding) // 18 * 18
    width = height * 16 // 9
    x = (1280 - width) // 2
    if card:
        draw.rounded_rectangle((592, 218, 688, 226), 4, style.accent)
        fitted(draw, (640, 320), label, 78, "white")
        fitted(draw, (640, 420), line, 34, style.accent)
    else:
        draw.rounded_rectangle(
            (x - 3, style.padding - 3, x + width + 3, style.padding + height + 3),
            15,
            style.accent,
        )
        draw.rounded_rectangle(
            (x, style.padding, x + width - 1, style.padding + height - 1),
            12,
            (0, 0, 0, 0),
        )
        if style.subtitles == "boxed":
            draw.rounded_rectangle((56, 641, 1224, 703), 16, "#000000")
        fitted(draw, (640, 672), line, style.font_size, "white")
    image.save(path)
    return width, height, x


def ffmpeg(folder: Path, *args: str) -> None:
    subprocess.run(
        ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *args],
        cwd=folder,
        check=True,
        timeout=180,
    )


class FFmpegRenderer:
    def render(
        self, out: Path, board: Storyboard, takes: list[Take], style: Style
    ) -> Path:
        out = out.resolve()
        clips = out / "clips"
        clips.mkdir(exist_ok=True)
        if [t.scene for t in takes] != [s.id for s in board.scenes] or any(
            not t.passed or not t.video for t in takes
        ):
            raise ValueError("A verified recording is required for every scene")
        parts = [(board.title, board.narrative, 2, None)]
        parts.extend(
            (s.title, s.caption, s.seconds, t) for s, t in zip(board.scenes, takes)
        )
        parts.append((board.title, "Thanks for watching", 2, None))
        manifest = []
        for i, (label, line, seconds, take) in enumerate(parts):
            png = f"{i}.png"
            w, h, x = artwork(clips / png, style, label, line, take is None)
            scale = f"scale={style.width}:-2,setsar=1,fps=25,format=yuv420p"
            if take:
                # Remove startup slack before the first operation, preserve the verified final frame.
                source = out / take.video
                length = duration(source)
                lead = max(0, take.timestamps[0] - 0.8)
                start = min(lead, max(0, length - 0.4))
                speed = min(1, (seconds - 0.4) / max(0.1, length - start))
                filters = (
                    f"[0:v]trim=start={start},setpts=(PTS-STARTPTS)*{speed},"
                    f"scale={w}:{h},pad=1280:720:{x}:{style.padding},fps=25,"
                    f"tpad=stop_mode=clone:stop_duration={seconds}[base];"
                    f"[base][1:v]overlay=0:0,{scale}"
                )
                args = ["-i", str(source), "-i", png, "-filter_complex", filters]
            else:
                args = ["-loop", "1", "-i", png, "-vf", scale]
            ffmpeg(
                clips,
                *args,
                "-t",
                str(seconds),
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                f"{i}.mp4",
            )
            manifest.append(f"file '{i}.mp4'")
        (clips / "list.txt").write_text("\n".join(manifest))
        ffmpeg(
            clips,
            "-f",
            "concat",
            "-i",
            "list.txt",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            "joined.mp4",
        )
        joined = clips / "joined.mp4"
        if abs(duration(joined) - sum(p[2] for p in parts)) > 0.12:
            raise RuntimeError("Unexpected video duration")
        return joined.replace(out / "demo_final.mp4")
