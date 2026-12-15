import asyncio
import json
import sys
from types import SimpleNamespace
import pytest
from pocket_decision import CHECKPOINT, DATASET, QUESTIONS, extract, query, BASE
from tools.build_panel import changes


def test_scene_moves_renames_and_omissions():
    old = [dict(heading="One", button="A"), dict(heading="Two", button="B")]
    info = {"sources": {"tour": {"text": json.dumps({"views": old})}}}

    def scene(h, b):
        return dict(assertions=[dict(name=h)], actions=[dict(target=dict(name=b))])

    board = dict(scenes=[scene("Two", "C"), scene("Three", "D")])
    assert changes(info, board) == [
        ("01  A", "Omitted", "One", "Out of cut"),
        ("02  B", "Moved + renamed", "Two", "01  C"),
        ("Outside prior tour", "Added", "Three", "02  D"),
    ]
    assert changes(info, dict(scenes=[scene("One", "A")]))[0][1] == "Kept"


@pytest.mark.parametrize("question", QUESTIONS)
def test_answers_require_checkpoint_and_dataset(monkeypatch, question):
    text = (BASE / "data/pocket_decision.txt").read_text()
    rows = [
        dict(dataset_name="other", search_result=[dict(text=text)]),
        dict(
            dataset_name=DATASET,
            search_result=[dict(text=text.replace(CHECKPOINT, "wrong"))],
        ),
    ]

    async def search(q, **opts):
        assert q == question and opts["datasets"] == [DATASET]
        return rows

    monkeypatch.setitem(
        sys.modules,
        "cognee",
        SimpleNamespace(search=search, SearchType=SimpleNamespace(CHUNKS_LEXICAL=1)),
    )
    with pytest.raises(LookupError):
        asyncio.run(query(question))
    rows[1]["search_result"].append(dict(text=text))
    assert asyncio.run(query(question))["quotes"] == extract(text, question)
