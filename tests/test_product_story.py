from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from story_memory import DATASET, RECORDS, document, matching
from product_story import Angle, assemble, take_evidence, DEFAULT
from tools.story_video import stamp


def test_only_exact_reviewed_quotes_are_used():
    rows = [
        dict(
            dataset_name=DATASET,
            search_result=[
                dict(text=document(RECORDS[0])),
                dict(text=document(RECORDS[1]) + " forged"),
            ],
        ),
        dict(dataset_name="other", search_result=[dict(text=document(RECORDS[2]))]),
    ]
    assert matching(rows) == RECORDS[:1]
    assert matching([]) == []


@pytest.mark.parametrize(
    "source,scene", [("rename", "insights"), ("trace", "evidence")]
)
def test_actual_passage_selects_clip_and_copy(source, scene):
    angle = Angle(
        source=source,
        passage=1,
        pain="A reviewer loses context.",
        hook="Can we still find it?",
        proof="The recorded interaction preserves context.",
        payoff="Send the verified tour.",
        reason="Use the saved source for this audience.",
    )
    story = assemble(DEFAULT, angle, RECORDS, {})
    assert story["quote"] == next(r for r in RECORDS if r["key"] == source)["quotes"][0]
    assert story["shots"][0][2] == angle.hook
    assert story["shots"][7][0] == scene
    assert story["shots"][7][2] == angle.proof
    assert story["shots"][-1][2] == angle.payoff
    assert stamp(1510) == "00:01:00,400"


def test_no_arbitrary_takes(tmp_path):
    with pytest.raises(ValueError):
        take_evidence("../outside", tmp_path)


def test_free_brief_screen():
    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "repo_studio.py"), default_timeout=20
    ).run()
    assert not ui.exception
    assert all("Why this cut changed" not in h.value for h in ui.subheader)
    ui.radio[0].set_value("Story studio").run()
    assert not ui.exception and not ui.selectbox
    assert any(b.label == "Find a story" for b in ui.button)
    ui.text_input[0].set_value("").run()
    assert next(b for b in ui.button if b.label == "Find a story").disabled
