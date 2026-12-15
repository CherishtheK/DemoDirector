"""Render one product walkthrough, with captions and no synthetic voice."""

import math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from capture_studio import Camera
from product_story import OUT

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


CROPS = {
    "source": (478, 538, 100, 72),
    "export": (1250, 420, 96, 64),
    "record": (1250, 438, 96, 64),
    "outline": (1240, 924, 100, 42),
    "history": (500, 604, 84, 76),
    "draft": (790, 646, 550, 68),
    "evidence": (496, 820, 88, 70),
    "edit": (796, 698, 548, 72),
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
    crop = CROPS[key]
    x = 960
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
            p.get_by_label("Full pitch transcript", exact=True).wait_for(timeout=20000)
            p.wait_for_timeout(750)
            cam.film("outline")
            p.get_by_text("The discovery", exact=False).first.evaluate(
                "(e)=>e.closest('[data-testid=stMain]').scrollBy({top:e.getBoundingClientRect().top-98,behavior:'instant'})"
            )
            p.wait_for_timeout(500)
            box = p.get_by_label("Full pitch transcript", exact=True)
            cam.film("history")
            cam.film("draft", lambda: box.focus())

            def highlight():
                box.evaluate(
                    "(el)=>{el.focus();el.setSelectionRange(0,el.value.indexOf('\\n'));}"
                )

            cam.film("edit", highlight)
            cam.film("evidence")
            for key, label in [
                ("source", "Viewer feedback"),
                ("record", "Recording brief"),
                ("export", "Viewer feedback"),
            ]:
                elements = p.get_by_role("heading", name=label, exact=False)
                section = elements.first if key == "source" else elements.last
                section.evaluate(
                    "(e)=>e.closest('[data-testid=stMain]').scrollBy({top:e.getBoundingClientRect().top-98,behavior:'instant'})"
                )
                p.wait_for_timeout(450)
                if key == "source":
                    p.get_by_text("View story memory", exact=True).first.click()
                    p.wait_for_timeout(900)
                cam.film(key)
        finally:
            browser.close()


def render(folder, story, facts):
    v2 = OUT / facts["runs"]["v2"] / "demo_final.mp4"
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
            if key == "draft":
                frames = max(frames, 190)
            if key == (
                story["shots"][6][0] if story["focus"] == "proof" else story["focus"]
            ):
                frames += 50
            sec = frames / 25
            start = 0
            if key in ("insights", "budgets"):
                video = v2
                start = 2 if key == "insights" else 8
                span = 5.92
            else:
                video = tmp / (key + ".mp4")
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
