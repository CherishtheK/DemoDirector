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

    monkeypatch.setattr("story_feedback.INDEX", tmp_path / "reviews.json")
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
    monkeypatch.setattr("story_feedback.INDEX", tmp_path / "reviews.json")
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
    assert not ui.radio and len(ui.get("video")) <= 1
    assert any(b.label == "Draft full pitch" for b in ui.button)
    ui.text_input[0].set_value("").run()
    assert next(b for b in ui.button if b.label == "Draft full pitch").disabled


def test_reviews_drive_draft_and_brief(tmp_path, monkeypatch):
    reviews = [
        dict(id="a" * 32, film="b" * 32, text="Give the pitch more screen time.")
    ]

    async def recall():
        return RECORDS

    async def recent():
        return reviews

    def select(brief, records, notes, original):
        assert notes == reviews and original == "Original pitch"
        return ps.Revision(
            **example("rename").model_dump(), focus=ps.requested_hold(notes)
        )

    monkeypatch.setattr(ps, "STORIES", tmp_path)
    monkeypatch.setattr(ps, "recall", recall)
    monkeypatch.setattr("story_feedback.recent", recent)
    monkeypatch.setattr(ps, "select", select)
    previous = tmp_path / reviews[0]["film"]
    previous.mkdir()
    (previous / "pitch.txt").write_text("Original pitch")
    story = ps.get_story(ps.generate(DEFAULT))
    assert story["reviews"] == reviews and story["focus"] == "draft"
    assert (
        ps.requested_hold(reviews + [dict(text="Spend more time on the budget")])
        == "budgets"
    )


def test_review_roundtrip_and_missing_memory(tmp_path, monkeypatch):
    import sys, asyncio, story_feedback as sf
    from types import SimpleNamespace

    docs = []

    async def remember(document, **kwargs):
        docs.append(document)

    async def search(marker, **kwargs):
        return [
            dict(dataset_name=sf.DATASET, search_result=[dict(text=d) for d in docs])
        ]

    monkeypatch.setitem(
        sys.modules,
        "cognee",
        SimpleNamespace(
            remember=remember,
            search=search,
            SearchType=SimpleNamespace(CHUNKS_LEXICAL="lexical"),
        ),
    )
    monkeypatch.setattr(sf, "INDEX", tmp_path / "index.json")
    note = asyncio.run(sf.remember("a" * 32, "Show the pitch."))
    assert "Show the pitch" not in sf.INDEX.read_text()
    assert asyncio.run(sf.recent()) == [note]
    docs.clear()
    with pytest.raises(LookupError):
        asyncio.run(sf.recent())


def test_single_player_and_feedback_handoff(tmp_path, monkeypatch):
    from tools import story_panel
    from types import SimpleNamespace
    import story_feedback

    monkeypatch.setattr(ps, "STORIES", tmp_path)
    monkeypatch.setattr(story_panel, "STORIES", tmp_path)
    monkeypatch.setattr(story_feedback, "INDEX", tmp_path / "index.json")
    film = ps.save(assemble(DEFAULT, example("rename"), RECORDS))
    (film / "story.mp4").write_bytes(b"sample")
    (film / "captions.srt").write_text("test")

    def remember(args, **kwargs):
        assert (
            args[-1] == film.name
            and kwargs["input"] == "Give the pitch more screen time."
        )
        story_feedback.INDEX.write_text('["' + "a" * 32 + '"]')
        return SimpleNamespace(stdout="REVIEW " + "a" * 32)

    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "repo_studio.py"), default_timeout=15
    ).run()
    assert not ui.exception and len(ui.get("video")) == 1
    monkeypatch.setattr(
        story_panel,
        "subprocess",
        SimpleNamespace(run=remember, SubprocessError=RuntimeError),
    )
    ui.text_area[-1].set_value("Give the pitch more screen time.")
    next(b for b in ui.button if b.label == "Save feedback to Cognee").click().run()
    assert not ui.exception and ui.success
    assert any(b.label == "Draft with saved feedback" for b in ui.button)
    assert len(ui.get("video")) == 1
