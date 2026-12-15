import time
from pathlib import Path
from contextlib import suppress
from playwright.sync_api import Browser, Page
from models import Scene, Take
from tools.verifier import perform, verify

SIZE = {"width": 1280, "height": 720}


def restrict(page: Page, origin: str) -> None:
    page.set_default_timeout(3000)
    page.context.route(
        "**/*",
        lambda route: (
            route.continue_()
            if route.request.url.startswith(origin + "/")
            else route.abort()
        ),
    )


def inspect_app(browser: Browser, origin: str) -> str:
    page = browser.new_page(service_workers="block")
    try:
        restrict(page, origin)
        page.goto(origin, timeout=10000)
        page.locator("body *:visible").first.wait_for()
        return page.locator("body").aria_snapshot()[:4000]
    finally:
        page.close()


def capture(
    browser: Browser, origin: str, scene: Scene, out: Path, phase: str, attempt: int = 0
) -> Take:
    recording = phase == "record"
    raw = out / "raw_recordings"
    (out / "screenshots").mkdir(exist_ok=True)
    stem = f"{scene.id}-{phase}-{attempt}"
    result = Take(
        scene=scene.id,
        phase=phase,
        attempt=attempt,
        screenshot=f"screenshots/{stem}.png",
    )
    options = dict(record_video_dir=raw, record_video_size=SIZE) if recording else {}
    context = browser.new_context(
        viewport=SIZE, service_workers="block", accept_downloads=False, **options
    )
    start = time.monotonic()
    try:
        page = context.new_page()
        restrict(page, origin)
        page.on(
            "console",
            lambda msg: (
                result.console.append(msg.text) if msg.type == "error" else None
            ),
        )
        page.on("pageerror", lambda error: result.console.append(str(error)))
        if scene.actions[0].kind != "navigate":
            page.goto(origin, timeout=10000)
        for index, action in enumerate(scene.actions):
            result.failed_action = index
            # Presentation pacing only. Readiness relies on Playwright's auto-waits.
            if recording and action.kind in ("fill", "click", "press", "scroll"):
                page.wait_for_timeout(650)
            perform(page, action, origin)
            result.timestamps.append(round(time.monotonic() - start, 3))
        result.failed_action = None
        verify(page, scene.assertions)
        if recording:
            page.wait_for_timeout(350)
        page.screenshot(path=out / result.screenshot)
        result.passed = True
    except Exception as exc:
        result.error = str(exc)[:2500]
        with suppress(Exception):
            result.snapshot = page.locator("body").aria_snapshot()[:4000]
            page.screenshot(path=out / result.screenshot)
    finally:
        result.elapsed = time.monotonic() - start
        context.close()
    if recording and page.video:
        result.video = f"raw_recordings/{stem}.webm"
        Path(page.video.path()).replace(out / result.video)
    return result
