from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from story_memory import DATASET, RECORDS, document, matching
import product_story as ps
from product_story import Pitch, assemble, take_evidence, DEFAULT, revise, transcript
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
    pitch = example(source)
    story = assemble(DEFAULT, pitch, RECORDS)
    assert story["quote"] == next(r for r in RECORDS if r["key"] == source)["quotes"][0]
    assert [s[2] for s in story["shots"]] == pitch.lines
    assert story["shots"][6][0] == scene
    assert stamp(1510) == "00:01:00,400"


def example(source):
    return Pitch(
        source=source,
        passage=1,
        pain="The script can't find the original report.",
        reason="The live controls still reach this destination.",
        lines=[f"This is scene {n}." for n in range(9)],
    )


def test_can_draft_without_takes_and_edit_all_lines(tmp_path, monkeypatch):
    async def recall():
        return RECORDS

    monkeypatch.setattr(ps, "STORIES", tmp_path)
    monkeypatch.setattr(ps, "TAKES", tmp_path / "missing")
    monkeypatch.setattr(ps, "recall", recall)
    monkeypatch.setattr(ps, "select", lambda brief, records: example("rename"))
    folder = ps.generate(DEFAULT)
    draft = ps.get_story(folder)
    assert not (folder / "story.mp4").exists()
    assert not (tmp_path / "missing").exists()
    new = transcript(draft).replace("This is", "Here is")
    dest = ps.save(revise(draft, new))
    assert transcript(ps.get_story(dest)) == new
    assert (dest / "pitch.txt").read_text().strip() == new
    assert transcript(draft) != new
    with pytest.raises(ValueError):
        revise(draft, "one line")
    with pytest.raises(ValueError):
        revise(draft, new + "x" * 160)


def test_tampered_source_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(ps, "STORIES", tmp_path)
    story = assemble(DEFAULT, example("trace"), RECORDS)
    story["quote"] = "Made up."
    with pytest.raises(ValueError):
        ps.get_story(ps.save(story))


def test_no_arbitrary_takes(tmp_path):
    with pytest.raises(ValueError):
        take_evidence("../outside", tmp_path)


def test_free_brief_screen():
    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "repo_studio.py"), default_timeout=20
    ).run()
    assert not ui.exception
    assert all("Why this cut changed" not in h.value for h in ui.subheader)
    assert ui.radio[0].value == "Story studio"
    assert not ui.exception and not ui.selectbox
    assert any(b.label == "Draft full pitch" for b in ui.button)
    ui.text_input[0].set_value("").run()
    assert next(b for b in ui.button if b.label == "Draft full pitch").disabled
