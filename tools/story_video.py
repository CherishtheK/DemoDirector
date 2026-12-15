"""Render one product walkthrough, with captions and no synthetic voice."""

import math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from capture_studio import Camera
from product_story import OUT, TAKES, get_story

LIME = "#C7F79D"
WHITE = "#F8FAFA"


def ff(*args):
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True, timeout=120
    )


def duration(path):
    return float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-of",
                "csv=p=0",
                "-show_entries",
                "format=duration",
                path,
            ]
        )
    )


def stamp(frames):
    seconds, ms = divmod(frames * 40, 1000)
    return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{ms:03}"


def text(d, x, y, s, size, color=WHITE, bold=True, width=1740, anchor="la"):
    while True:
        try:
            f = ImageFont.truetype("Arial Bold.ttf" if bold else "Arial.ttf", size)
        except OSError:
            f = ImageFont.truetype(
                "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size
            )
        if d.textlength(s, font=f) <= width:
            break
        size -= 1
    d.text((x, y), s, font=f, fill=color, anchor=anchor)


# Left-column controls are filmed close up. The other shots show the full work surface.
DETAIL = {
    "export": (
        "DemoDirector",
        "Ready to share.",
        "Save the MP4.",
        (410, 550, 900, 300),
    ),
    "record": (
        "Record a release",
        "One brief.",
        "Two verified scenes.",
        (400, 712, 96, 278),
    ),
    "review": (
        "Keep the feedback",
        "Lead with the",
        "second scene.",
        (406, 456, 90, 378),
    ),
    "release": ("Fresh session", "Same workspace.", "New release.", (408, 550, 92, 60)),
    "recall": (
        "Recall and plan",
        "The review travels",
        "with the project.",
        (404, 598, 92, 392),
    ),
}
CROPS = {
    "source": (1230, 938, 104, 44),
    "outline": (1240, 732, 100, 208),
    "evidence": (850, 798, 478, 60),
    "edit": (1240, 590, 100, 318),
    "insights": (1280, 638, 0, 0),
    "budgets": (1280, 638, 0, 0),
}


def frame(path, shot, index, total):
    key, title, caption = shot
    canvas = Image.new("RGB", (1920, 1080), "#102F2B")
    d = ImageDraw.Draw(canvas)
    text(d, 60, 28, "DEMODIRECTOR", 30, LIME)
    text(d, 340, 28, title, 30)
    text(d, 1755, 30, f"{index+1:02} / {total:02}", 24, "#D6E9E0")
    d.rectangle((0, 82, 1919, 927), fill="#F8FAFC")
    d.rectangle((0, 927, 1919, 931), fill="#305951")
    d.rectangle((0, 927, int(1919 * (index + 1) / total), 931), fill=LIME)
    if key in DETAIL:
        section, a, b, crop = DETAIL[key]
        d.rectangle((0, 82, 906, 926), fill="#17483D")
        text(d, 74, 294, section.upper(), 27, LIME)
        text(d, 72, 384, a, 78, width=750)
        text(d, 72, 487, b, 78, width=750)
        text(d, 74, 667, "POCKET     /     RECORDED IN CHROME", 22, "#C7DED2", False)
        x = 1404
    else:
        crop = CROPS[key]
        x = 960
    if key in ("record", "review", "recall"):
        text(d, 1430, 31, "WAIT SHORTENED", 20, "#AECBBF")
    words = caption.split()
    if len(caption) > 83:
        k = min(
            range(1, len(words)),
            key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))),
        )
        lines = [" ".join(words[:k]), " ".join(words[k:])]
    else:
        lines = [caption]
    for line_no, line in enumerate(lines):
        text(
            d,
            960,
            1002 + (line_no - (len(lines) - 1) / 2) * 53,
            line,
            42,
            WHITE,
            False,
            anchor="mm",
        )
    canvas.save(path)
    return crop, x


def capture_editor(folder, tmp):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        try:
            cam = Camera(browser, tmp)
            p = cam.p = browser.new_page(
                viewport={"width": 1440, "height": 1000}, color_scheme="light"
            )
            p.goto("http://127.0.0.1:8503/?shot=" + folder.name)
            cam.txt("Edit the captions").wait_for(timeout=20000)
            p.wait_for_timeout(750)
            cam.film("outline")
            cam.focus("Edit the captions", 110)
            box = p.get_by_label("01   Start with a repository", exact=True)
            line = box.input_value()
            box.fill("")

            def type_caption():
                box.evaluate(
                    """(el,text) => {
                    let i=0;
                    const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;
                    const timer=setInterval(()=>{
                        i+=2;
                        set.call(el,text.slice(0,i));
                        el.dispatchEvent(new Event('input',{bubbles:true}));
                        if(i>=text.length)clearInterval(timer)
                    },45)
                }""",
                    line,
                )

            cam.film("edit", type_caption, seconds=3.2)
            if box.input_value() != line:
                raise ValueError("Caption preview incomplete")
        finally:
            browser.close()


def render(folder):
    story = get_story(folder)
    takes = TAKES / story["facts"]["take"]
    v2 = OUT / story["facts"]["runs"]["v2"] / "demo_final.mp4"
    with tempfile.TemporaryDirectory(dir=folder) as name:
        tmp = Path(name)
        capture_editor(folder, tmp)
        cues = []
        clock = 0
        parts = []
        for i, shot in enumerate(story["shots"]):
            key, _, caption = shot
            frames = math.ceil(
                max(4.0, min(8, len(caption.split()) / 2.85 + 0.85)) * 25
            )
            if key == "outline":
                frames = max(frames, 190)
            sec = frames / 25
            start = 0
            if key in ("insights", "budgets"):
                video = v2
                start = 2 if key == "insights" else 8
                span = 5.92
            else:
                video = (tmp if key in ("outline", "edit") else takes) / (key + ".mp4")
                span = duration(video)
            (w, h, x, y), center = frame(tmp / "card.png", shot, i, len(story["shots"]))
            part = tmp / f"{i}.mp4"
            ff(
                "-loop",
                1,
                "-framerate",
                25,
                "-i",
                tmp / "card.png",
                "-ss",
                start,
                "-t",
                span,
                "-i",
                video,
                "-filter_complex",
                f"[1:v]crop={w}:{h}:{x}:{y},setpts=(PTS-STARTPTS)*{sec/span},fps=25,scale=1900:834:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos:out_range=tv,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3[screen];[0:v][screen]overlay={center}-w/2:504-h/2:shortest=1,setparams=range=limited:colorspace=bt709,setsar=1[v]",
                "-map",
                "[v]",
                "-an",
                "-frames:v",
                frames,
                "-c:v",
                "libx264",
                "-threads",
                4,
                "-preset",
                "veryfast",
                "-crf",
                16,
                "-pix_fmt",
                "yuv420p",
                part,
            )
            parts.append("file '" + part.name + "'")
            cues.append(
                f"{i+1}\n{stamp(clock)} --> {stamp(clock+frames-1)}\n{caption}\n"
            )
            clock += frames
        (tmp / "list.txt").write_text("\n".join(parts) + "\n")
        ff(
            "-f",
            "concat",
            "-i",
            tmp / "list.txt",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            tmp / "story.mp4",
        )
        if abs(duration(tmp / "story.mp4") - clock / 25) > 0.12:
            raise ValueError("Unexpected clip duration")
        (folder / "captions.srt").write_text("\n".join(cues))
        (tmp / "story.mp4").replace(folder / "story.mp4")
