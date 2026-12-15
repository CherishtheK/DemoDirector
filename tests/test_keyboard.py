import json
from agent.orchestrator import run
from runtime.local import LocalRuntime


def test_real_keyboard_recovery(tmp_path):
    out = run(trusted=True, backend=LocalRuntime(keyboard_only=True), outputs=tmp_path)
    report = json.loads((out / "verification_report.json").read_text())
    attempts = [r for r in report if r["scene"] == "add"]
    assert [r["passed"] for r in attempts] == [False, True, True]
    assert "[disabled]" in attempts[0]["snapshot"]
    assert attempts[-1]["video"]
    assert '"Enter"' in (out / "storyboard.json").read_text()
