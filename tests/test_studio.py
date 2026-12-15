"""The opt-in check runs the real Streamlit control against a learned workspace."""

import json, os
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest


def test_empty_workspace():
    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "studio.py"), default_timeout=15
    ).run()
    ui.text_input[0].set_value("empty_test_space").run()
    assert not ui.exception and ui.button[0].disabled
    assert not ui.get("video")


@pytest.mark.skipif(
    os.getenv("ORBIT_LIVE") != "1",
    reason="Needs the two stage datasets and configured API",
)
def test_live_replay():
    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "studio.py"), default_timeout=240
    ).run()
    ui.checkbox[0].check().run()
    ui.button[0].click().run()
    assert not ui.exception and not ui.error
    assert len(ui.get("video")) == 2
    path = max(
        Path("outputs").glob("*/memory.json"), key=lambda path: path.stat().st_mtime
    )
    memory = json.loads(path.read_text())
    assert {m["source"] for m in memory["memories"]} == {"verification", "feedback"}
    scenes = json.loads((path.parent / "original_plan.json").read_text())["scenes"]
    assert [s["id"] for s in scenes] == ["finish", "add"]
    assert scenes[1]["actions"][-1]["kind"] == "press"
    assert all(
        t["passed"]
        for t in json.loads((path.parent / "verification_report.json").read_text())
    )
