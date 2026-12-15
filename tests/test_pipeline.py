import json
from agent.orchestrator import run
from tools.editor import duration


def test_pipeline(tmp_path):
    out = run(trusted=True, outputs=tmp_path)
    assert abs(duration(out / "demo_final.mp4") - 20) < 0.1
    assert len(json.loads((out / "verification_report.json").read_text())) == 6
    assert "00:00:02,000" in (out / "subtitles.srt").read_text()
