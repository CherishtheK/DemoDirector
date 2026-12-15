from pathlib import Path
import json
import pytest
from agent.memory import Memory, Preference, build_plan, enforce_omissions, evidence
from agent.graph import Graph
from models import Take

ID = "a" * 32


def test_independent_sources():
    shortcut = Memory(source="verification", run_id=ID, note="Enter verified.")
    review = Memory(
        source="feedback",
        run_id=ID,
        note=Path("data/investor-feedback.md").read_text(),
        preference=Preference(order=["finish", "add", "overview"]),
    )
    remembered = Memory.parse(review.document())
    assert Memory.parse(shortcut.document()) == shortcut
    assert [s.id for s in build_plan([]).scenes] == ["overview", "add", "finish"]
    assert build_plan([remembered]).scenes[1].actions[-1].kind == "click"
    board = build_plan([shortcut, remembered])
    assert [s.id for s in board.scenes] == ["finish", "add"]
    assert board.scenes[1].actions[-1].value == "Enter"
    assert board.scenes[1].assertions == build_plan([]).scenes[1].assertions
    assert build_plan([]).scenes[1].actions[-1].kind == "click"


def test_explicit_omission():
    default = Preference(order=["overview", "finish", "add"])
    assert enforce_omissions("Do not skip the overview.", default) == default
    assert enforce_omissions("Skip the intro.", default).order == ["finish", "add"]
    with pytest.raises(ValueError):
        enforce_omissions("Skip overview.", Preference(order=["overview"]))


def test_evidence_requires_verification(tmp_path):
    failed = Take(
        scene="add",
        phase="rehearse",
        attempt=0,
        failed_action=1,
        snapshot='button "Add task" [disabled]',
    )
    (tmp_path / "verification_report.json").write_text(
        json.dumps([failed.model_dump()])
    )
    assert evidence(tmp_path) is None


def test_isolation():
    assert Graph("a").dataset("feedback") != Graph("b").dataset("feedback")
    with pytest.raises(ValueError):
        Graph("../stage")
    with pytest.raises(ValueError):
        Memory.parse(f"Orbit verification {ID} policy eval | unsafe")
    with pytest.raises(ValueError):
        Preference(order=["add", "add"])
    with pytest.raises(ValueError):
        Preference(order=["eval"])
