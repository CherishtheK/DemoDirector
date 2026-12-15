from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from runtime.local import LocalRuntime

ROOT = Path(__file__).resolve().parents[1] / "examples/demo_target"


def test_capture(tmp_path):
    with LocalRuntime().launch(
        ROOT, tmp_path / "startup.log", trusted=True
    ) as url, sync_playwright() as pw:
        browser = pw.chromium.launch()
        context = browser.new_context(record_video_dir=tmp_path)
        page = context.new_page()
        page.goto(url)
        page.get_by_label("Task name").fill("Release notes")
        page.get_by_role("button", name="Add task").click()
        expect(
            page.get_by_role("button", name="Complete Release notes")
        ).to_be_visible()
        context.close()
        assert Path(page.video.path()).stat().st_size > 100
        browser.close()
