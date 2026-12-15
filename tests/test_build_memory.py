"""A source mismatch must never be used to construct a product demo."""

import json
import pytest
from product_story import take_evidence


def test_validate_actual_recordings(tmp_path):
    runs = {"v1": "a" * 32, "v2": "b" * 32}
    take = "c" * 32
    p = tmp_path / "studio_takes" / take
    p.mkdir(parents=True)
    (p / "runs.json").write_text(json.dumps(runs))
    for tag, name in runs.items():
        folder = tmp_path / name
        folder.mkdir()
        (folder / "demo_final.mp4").write_bytes(b"sample")

        def put(key, obj):
            (folder / (key + ".json")).write_text(json.dumps(obj))

        put("execution_log", [dict(stage="complete")])
        put("verification_report", [dict(passed=True)] * 4)
        scenes = (
            [("Transactions", "Recent"), ("Spending report", "Category")]
            if tag == "v1"
            else [("Insights", "Category"), ("Budgets", "Monthly")]
        )
        put(
            "storyboard",
            dict(
                scenes=[
                    dict(actions=[dict(target=dict(name=b))], assertions=[dict(name=h)])
                    for b, h in scenes
                ]
            ),
        )
        if tag == "v1":
            put("discovery", dict(tag=tag, workspace="case", brief="Tour"))
            old = [dict(button=b, heading=h) for b, h in scenes]
        else:
            source = dict(
                tour=dict(run=runs["v1"], text=json.dumps(dict(views=old))),
                review=dict(run=runs["v1"], text="Lead with the second feature."),
            )
            info = dict(tag=tag, workspace="case", brief="Tour", sources=source)
            put("discovery", info)
    assert take_evidence(take, tmp_path)["runs"] == runs
    info["sources"]["review"]["run"] = runs["v2"]
    put("discovery", info)
    with pytest.raises(ValueError):
        take_evidence(take, tmp_path)
