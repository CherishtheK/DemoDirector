"""Capture reusable, real studio interactions for the DemoDirector self-demo."""

import argparse, json, subprocess, tempfile, time, uuid
from pathlib import Path
from playwright.sync_api import sync_playwright
from config import BASE

OUT = BASE / "outputs"
ASSETS = OUT / "studio_takes"


class Camera:
    def __init__(self, browser, root):
        self.browser = browser
        self.root = root

    def open(self):
        self.p = self.browser.new_page(
            viewport={"width": 1440, "height": 1000}, color_scheme="light"
        )
        self.p.goto("http://127.0.0.1:8503")
        self.txt("Record a release").click()
        self.txt("Inspect live graph").wait_for(timeout=30000)
        self.p.wait_for_timeout(800)

    def txt(self, s):
        return self.p.get_by_text(s, exact=True).first

    def focus(self, s, y=95):
        self.txt(s).evaluate(
            "(e,y)=>e.closest('[data-testid=stMain]').scrollBy({top:e.getBoundingClientRect().top-y,behavior:'instant'})",
            y,
        )
        self.p.wait_for_timeout(300)

    def click(self, s):
        self.txt(s).click()
        self.p.wait_for_timeout(500)

    def film(self, key, action=None, until=None, seconds=1.2):
        print("Take", key, flush=True)
        with tempfile.TemporaryDirectory(dir=self.root) as tmp:
            n = 0

            def snap():
                nonlocal n
                self.p.screenshot(
                    path=Path(tmp) / f"{n:04}.jpg", type="jpeg", quality=96
                )
                n += 1
                self.p.wait_for_timeout(90)

            for _ in range(3):
                snap()
            if action:
                action()
            start = time.monotonic()
            while time.monotonic() - start < seconds or (
                until and not until.is_visible()
            ):
                if (
                    time.monotonic() - start > 200
                    or self.p.get_by_text("Stopped ·", exact=False).first.is_visible()
                ):
                    raise RuntimeError("Studio failed at " + key)
                snap()
                if until:
                    self.p.wait_for_timeout(640)
            for _ in range(3):
                snap()
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    "6",
                    "-i",
                    str(Path(tmp) / "%04d.jpg"),
                    "-pix_fmt",
                    "yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "14",
                    str(self.root / (key + ".mp4")),
                ],
                check=True,
            )

    def capture(self):
        self.open()
        self.click("New demo workspace")
        field = self.p.get_by_label("Memory workspace", exact=True)
        w = field.input_value()
        assert w.startswith("demo_")
        print("Workspace", w, flush=True)
        self.film("source", lambda: self.txt("Allow Pocket and API calls").click())
        self.focus("Developer brief", 200)
        self.film(
            "record", lambda: self.txt("Record v1").click(), self.txt("Remember review")
        )
        self.focus("Investor review for v1", 400)
        self.film(
            "review",
            lambda: self.txt("Remember review").click(),
            self.p.get_by_text("Saved. Open a fresh", exact=False).first,
        )
        self.p.close()
        self.open()
        field = self.p.get_by_label("Memory workspace", exact=True)
        field.fill(w)
        field.press("Enter")
        self.txt("Remember review").wait_for()
        self.focus("Memory workspace")
        self.film("release", lambda: self.click("v2"))
        self.click("Allow Pocket and API calls")
        self.focus("Developer brief", 170)
        self.film(
            "recall",
            lambda: self.txt("Record v2").click(),
            self.p.get_by_text("Pocket v2", exact=False).first,
        )
        self.focus("Cognee memory")
        self.film(
            "graph",
            lambda: self.txt("Inspect live graph").click(),
            self.txt("Investor review"),
        )
        self.p.wait_for_timeout(1700)
        self.film("evidence")
        self.focus("Saved recordings", 100)
        self.p.locator("video").last.evaluate("v=>{v.muted=true;v.play()}")
        self.film("export", seconds=4)
        self.p.close()
        runs = {}
        for path in OUT.glob("*/discovery.json"):
            info = json.loads(path.read_text())
            if info["workspace"] == w:
                runs[info["tag"]] = path.parent.name
        assert set(runs) == {"v1", "v2"}
        (self.root / "runs.json").write_text(json.dumps(runs))
        (ASSETS / "current.txt").write_text(self.root.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--record-pocket",
        action="store_true",
        required=True,
        help="Launch Pocket and authorize sample model requests.",
    )
    parser.parse_args()
    dest = ASSETS / uuid.uuid4().hex
    dest.mkdir(parents=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        try:
            Camera(b, dest).capture()
        finally:
            b.close()
