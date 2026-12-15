import json
import pytest
from config import PLAN
from agent.orchestrator import run
from models import Storyboard
from runtime.local import LocalRuntime
from config import EXAMPLE


def test_trust(tmp_path):
    with pytest.raises(PermissionError):
        with LocalRuntime().launch(EXAMPLE, tmp_path / "log", trusted=False):
            pass


def test_recovery(tmp_path):
    plan = tmp_path / "typo.json"
    plan.write_text(PLAN.read_text().replace('"Add task"', '"Add taks"'))
    with pytest.raises(RuntimeError, match="Review add"):
        run(trusted=True, outputs=tmp_path, plan=plan, retries=0)
    plan.write_text(PLAN.read_text().replace('"Add task"', '"Add tas"'))
    out = run(trusted=True, outputs=tmp_path, plan=plan)
    report = json.loads((out / "verification_report.json").read_text())
    assert not report[1]["passed"] and report[2]["passed"]
    assert (out / report[1]["screenshot"]).exists()
    assert Storyboard.model_validate_json(
        (out / "storyboard.json").read_text()
    ) == Storyboard.model_validate_json(PLAN.read_text())
    resumed = run(trusted=True, outputs=tmp_path, resume=out, redo="add")
    rows = json.loads((resumed / "verification_report.json").read_text())
    assert [r["scene"] for r in rows if r["reused_from"]] == ["overview", "finish"]
    assert [r["phase"] for r in rows if not r["reused_from"]] == ["rehearse", "record"]
