import pytest
from agent.rescue import repair
from config import PLAN
from models import Storyboard, Take
from tools.editor import FFmpegRenderer
from config import Style


def test_ambiguous_or_assertion_failure():
    scene = Storyboard.model_validate_json(PLAN.read_text()).scenes[1]
    scene.actions[1].target.name = "Add tas"
    failed = Take(
        scene=scene.id,
        phase="record",
        attempt=0,
        failed_action=1,
        snapshot='- button "Add task"\n- button "Add tag"',
    )
    assert repair(scene, failed) is None
    failed.failed_action = None
    assert repair(scene, failed) is None


def test_export_rejects_missing_takes(tmp_path):
    board = Storyboard.model_validate_json(PLAN.read_text())
    with pytest.raises(ValueError, match="verified recording"):
        FFmpegRenderer().render(tmp_path, board, [], Style())
