import json
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from story_memory import DATASET, RECORDS, document, matching
from product_story import ROLES, Script, ground, observed
from tools.story_video import layout, stamp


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


@pytest.mark.parametrize("feature", ["rename", "trace"])
def test_story_binds_observations_to_different_evidence(feature):
    chapters = {k: dict(title="Test title") for k in ROLES}
    chapters["takeaway"]["line"] = "Check the tour in the saved review."
    director = Script(feature=feature, rationale="Test source selection.", **chapters)
    facts = dict(
        default=[dict(button="Transactions")],
        remembered=[dict(button="Insights"), dict(button="Budgets")],
        v1=[{}, dict(button="Spending report", heading="Same page")],
        review="Keep the second scene.",
        runs={"v1": "aaa", "remembered": "bbb"},
    )
    script = ground(director, facts)
    assert facts["review"] in script["request"]["line"]
    assert "Transactions" in script["opening"]["line"]
    assert ("Same page" in script["obstacle"]["line"]) == (feature == "rename")
    plan = layout(
        dict(facts={**facts, "v1": [{"button": "A"}, {"button": "B"}]}, script=script)
    )
    assert plan[0][0] == ["default", "remembered"]
    assert len(plan) == len(ROLES)
    assert stamp(1510) == "00:01:00,400"


def test_reject_missing_footage(tmp_path):
    with pytest.raises(ValueError):
        observed(tmp_path)


def test_story_screen():
    ui = AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "repo_studio.py"), default_timeout=18
    ).run()
    ui.radio[0].set_value("DemoDirector story").run()
    assert not ui.exception
    assert len([e for e in ui.expander if e.label == "Read checkpoint"]) == 3
    ui.selectbox[0].set_value("Engineering leads").run()
    assert not ui.exception and any(
        b.label == "Generate story video" for b in ui.button
    )
