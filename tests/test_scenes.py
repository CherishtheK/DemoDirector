from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright
from models import Storyboard, Action
from runtime.local import LocalRuntime
from tools.recorder import capture, inspect_app
from tools.analyzer import analyze

ROOT = Path("examples/demo_target")


def test_plan(tmp_path):
    board = Storyboard.model_validate_json(Path("examples/orbit.json").read_text())
    assert analyze(ROOT).scripts["dev"] == "vite"
    with LocalRuntime().launch(
        ROOT, tmp_path / "vite.log", trusted=True
    ) as url, sync_playwright() as pw:
        browser = pw.chromium.launch()
        assert "Add task" in inspect_app(browser, url)
        for scene in board.scenes:
            take = capture(browser, url, scene, tmp_path, "record")
            assert take.passed, take.error
            assert len(take.timestamps) == len(scene.actions)
            assert (tmp_path / take.video).stat().st_size > 100
        scene.assertions[0].name = "missing"
        failed = capture(browser, url, scene, tmp_path, "rehearse")
        assert (
            not failed.passed
            and failed.snapshot
            and (tmp_path / failed.screenshot).exists()
        )
        browser.close()


@pytest.mark.parametrize("kind", ["eval", "navigate", "press"])
def test_reject(kind):
    with pytest.raises(ValueError):
        Action(kind=kind, value="https://example.org")
