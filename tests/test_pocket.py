from pathlib import Path
import json, os
import pytest
from streamlit.testing.v1 import AppTest

from agent.repository import catalog, compile_cut, Cut
from tools.explore import View
from prepare_pocket import ROOT
from pocket import OUT, PocketGraph


def test_rebind_to_live_control():
    prior = {"views": [{"heading": "Details", "button": "Old control"}]}
    pages = [
        View(button="New control", heading="Details", content="Example"),
        View(button="Plan", heading="Budget", content="Example"),
    ]
    assert [row["previous_scene"] for row in catalog(pages, prior)] == [1, None]

    def cut(i):
        return Cut(
            narrative="Sample",
            shots=[dict(view=n, caption="A view", narration="Demo") for n in (1, i)],
        )

    for index in (1, 3):
        with pytest.raises(ValueError):
            compile_cut(cut(index), pages)
    board = compile_cut(cut(2), pages)
    assert board.scenes[0].actions[0].target.name == "New control"
    assert board.scenes[0].assertions[0].name == "Details"


def test_review_requires_matching_tour(monkeypatch):
    import asyncio

    async def mismatch(*args):
        return {
            "tour": "Pocket tour run " + "a" * 32 + " | {}",
            "review": "Pocket review run " + "b" * 32 + " | Old review",
        }

    monkeypatch.setattr(PocketGraph, "sources", mismatch)
    assert "review" not in asyncio.run(PocketGraph("test").history())


@pytest.mark.skipif(not ROOT.exists(), reason="Initialize the Pocket fixture first")
def test_repository_ui():
    page = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "repo_studio.py"), default_timeout=25
    ).run()
    assert not page.exception
    page.query_params["fixture"]="pocket"
    page.run()
    assert next(b for b in page.button if b.label == "Record v1").disabled
    next(b for b in page.button if b.label == "New demo workspace").click().run()
    assert page.text_input[1].value.startswith("demo_")
    assert not page.get("video")
    page.text_input[1].set_value("test_new_workspace").run()
    assert not page.exception and not page.get("video")


@pytest.mark.skipif(
    os.getenv("POCKET_EVIDENCE") != "1",
    reason="Run the fresh juniper demonstration first",
)
def test_verified_versions():
    # The saved v2 comparison belongs to the tour named in the source record.
    # A later v1 rehearsal can legitimately have a different scene order.
    from control_pair import matched_pair

    pair = matched_pair(OUT)
    assert pair is not None
    second, _ = pair
    b = json.loads((second / "discovery.json").read_text())
    first = OUT / b["sources"]["tour"]["run"]
    a = json.loads((first / "discovery.json").read_text())
    assert a["tag"] == "v1" and a["workspace"] == b["workspace"]
    assert a["brief"] == b["brief"] and a["sha"] != b["sha"]
    assert not a["sources"] and set(b["sources"]) == {"tour", "review"}
    assert all(item["run"] == first.name for item in b["sources"].values())
    for folder, expected in (
        (first, ["Transactions", "Spending report"]),
        (second, ["Insights", "Budgets"]),
    ):
        board = json.loads((folder / "storyboard.json").read_text())
        assert [s["actions"][0]["target"]["name"] for s in board["scenes"]] == expected
        attempts = json.loads((folder / "verification_report.json").read_text())
        assert len(attempts) == 4 and all(t["passed"] for t in attempts)
        assert (folder / "demo_final.mp4").stat().st_size > 1000
