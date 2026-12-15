"""Compose the actual matched Pocket exports into an English narrated case study."""

import json, math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from product_story import ROOT, ROLES, observed

LIME = "#C0FA98"
WHITE = "#F4FAF8"


def run(*args):
    subprocess.run(args, check=True, timeout=110)


def ff(*args):
    run("ffmpeg", "-v", "error", "-y", *map(str, args))


def stamp(frames):
    seconds, ms = divmod(frames * 40, 1000)
    return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{ms:03}"


def text(d, x, y, s, size, color=WHITE, bold=True, center=False, width=1780):
    while True:
        f = ImageFont.truetype("Arial Bold.ttf" if bold else "Arial.ttf", size)
        if d.textlength(s, font=f) <= width or size <= 19:
            break
        size -= 1
    d.text((x, y), s, font=f, fill=color, anchor="ma" if center else "la")


def plate(i, beat, labels, notes, path, story):
    im = Image.new("RGB", (1920, 1080), "#0C2928")
    d = ImageDraw.Draw(im)
    for j in range(len(ROLES)):
        d.rounded_rectangle(
            (64 + 300 * j, 35, 353 + 300 * j, 42),
            radius=3,
            fill=LIME if j <= i else "#28504D",
        )
    text(d, 64, 69, "DEMODIRECTOR     /     POCKET", 26, LIME)
    text(d, 1770, 69, f"0{i+1} / 06", 25, "#ADC8BF")
    if i == 4:
        control = next(r for r in story["sources"] if r["key"] == "control")
        text(d, 64, 125, beat["title"], 66)
        d.rounded_rectangle((64, 248, 1856, 756), radius=26, fill="#18413E")
        text(d, 116, 295, "ENTIRE    /    " + control["id"], 29, LIME)
        text(d, 116, 374, "“" + control["quotes"][0] + "”", 48, width=1660)
        text(d, 116, 511, "Held fixed", 31, "#b1cec4")
        text(d, 116, 571, "Pocket v2  ·  " + story["facts"]["sha"][:10], 40)
        text(d, 116, 638, "Identical developer brief", 37, WHITE, False)
        text(d, 1030, 511, "What changed", 31, "#b1cec4")
        text(d, 1030, 571, "Prior tour + feedback", 40)
        text(d, 1030, 638, "Transactions  →  Insights first", 37, WHITE, False)
        text(d, 64, 785, control["quotes"][2], 28, "#B4D5CD", False)
    elif i == 5:
        text(d, 960, 300, "DemoDirector", 112, LIME, center=True)
        text(d, 960, 490, beat["title"], 59, center=True)
        text(
            d,
            960,
            670,
            "github.com/CherishtheK/DemoDirector",
            38,
            "#AFD5C5",
            False,
            True,
        )
    else:
        text(d, 60, 112, beat["title"], 65)
        for j, (label, note) in enumerate(zip(labels, notes)):
            x = 64 + 920 * j
            text(d, x, 217, label, 36, LIME if j else WHITE, width=860)
            text(d, x, 791, note, 29, "#B4D5CD", False, width=864)
    d.line((64, 866, 1856, 866), fill="#3A625A", width=2)
    words = beat["line"].split()
    cut = min(
        range(1, len(words)),
        key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))),
    )
    for n, s in enumerate([words[:cut], words[cut:]]):
        text(d, 960, 905 + n * 58, " ".join(s), 39, WHITE, False, True)
    im.save(path)


def layout(story):
    f = story["facts"]
    a, b, c = "default", "remembered", "v1"

    def names(k):
        return "  →  ".join(v["button"] for v in f[k])

    overview = (
        [a, b],
        [2, 2],
        ["Without prior memory", "With the review"],
        [names(a), names(b)],
    )
    if story["script"]["feature"] == "rename":
        obstacle = (
            [c, b],
            [8, 2],
            ["Before   /   Spending report", "After   /   Insights"],
            ["Spending by category", "Same verified destination"],
        )
    else:
        obstacle = (
            [c, b],
            [8, 2],
            [
                "Original tour   /   " + f["runs"][c][:8],
                "Saved v2   /   " + f["runs"][b][:8],
            ],
            ["Source of the review", "Linked to tour " + f["runs"][c][:8]],
        )
    return [
        overview,
        (
            [c, c],
            [2, 8],
            ["01   Transactions", "02   Spending report"],
            ["Remove this opening", "Lead with this report"],
        ),
        obstacle,
        (
            [b, b],
            [2, 8],
            ["01   Insights", "02   Budgets"],
            ["Previous second scene", "New to the tour"],
        ),
        ([], [], [], []),
        ([], [], [], []),
    ]


def render(folder):
    story = json.loads((folder / "story.json").read_text())
    facts = observed(ROOT)
    if facts != story["facts"]:
        raise ValueError("The matched recordings changed. Generate a fresh story.")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        clips = []
        subs = []
        start = 0
        for i, (role, (keys, offsets, labels, notes)) in enumerate(
            zip(ROLES, layout(story))
        ):
            beat = story["script"][role]
            plate(i, beat, labels, notes, work / "card.png", story)
            audio = work / f"{i}.aiff"
            run(
                "say",
                "-v",
                "Samantha",
                "-r",
                "169",
                "-o",
                str(audio),
                "--",
                beat["line"]
                .replace("DemoDirector", "Demo Director")
                .replace("Cognee", "Cog knee"),
            )
            duration = float(
                subprocess.check_output(
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-show_entries",
                        "format=duration",
                        "-of",
                        "csv=p=0",
                        str(audio),
                    ]
                )
            )
            if duration < 1:
                raise ValueError("Local speech synthesis failed")
            frames = math.ceil((duration + 0.8) * 25)
            sec = frames / 25
            subs.append(
                f"{i+1}\n{stamp(start)} --> {stamp(start+frames-1)}\n{beat['line']}\n"
            )
            start += frames
            args = ["-loop", 1, "-framerate", 25, "-i", work / "card.png", "-i", audio]
            filters = []
            for j, (key, offset) in enumerate(zip(keys, offsets)):
                args += [
                    "-ss",
                    offset,
                    "-t",
                    5.94,
                    "-i",
                    ROOT / facts["runs"][key] / "demo_final.mp4",
                ]
                filters.append(
                    f"[{j+2}:v]setpts=(PTS-STARTPTS)*{sec/6},fps=25,scale=872:490,setsar=1,tpad=stop_mode=clone:stop_duration=3[v{j}]"
                )
            filters.append(
                "[0:v][v0]overlay=64:275[t];[t][v1]overlay=984:275[v]"
                if keys
                else "[0:v]null[v]"
            )
            clip = work / f"{i}.mp4"
            ff(
                *args,
                "-filter_complex",
                ";".join(filters),
                "-map",
                "[v]",
                "-map",
                "1:a",
                "-af",
                "adelay=250:all=1,apad",
                "-ar",
                48000,
                "-ac",
                2,
                "-c:a",
                "aac",
                "-t",
                sec,
                "-pix_fmt",
                "yuv420p",
                "-c:v",
                "libx264",
                "-threads",
                4,
                "-preset",
                "veryfast",
                "-crf",
                17,
                clip,
            )
            clips.append("file '" + clip.name + "'")
        (work / "parts.txt").write_text("\n".join(clips) + "\n")
        ff(
            "-f",
            "concat",
            "-i",
            work / "parts.txt",
            "-c:v",
            "copy",
            "-af",
            "aresample=async=1:first_pts=0",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            work / "story.mp4",
        )
        (folder / "captions.srt").write_text("\n".join(subs))
        (work / "story.mp4").replace(folder / "story.mp4")
