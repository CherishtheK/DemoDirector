import json

from control_pair import matched_pair


def make_run(root, name, workspace, sources, sha="same", brief="brief"):
    folder = root / name
    folder.mkdir()
    files = {
        "discovery": dict(
            workspace=workspace,
            tag="v2",
            sha=sha,
            brief=brief,
            sources=sources,
            routes={} if not sources else {"tour": "verified"},
        ),
        "storyboard": {
            "scenes": [
                {
                    "actions": [
                        {"kind": "click", "target": {"by": "button", "name": "Budgets"}}
                    ],
                    "assertions": [{"by": "heading", "name": "Monthly budget"}],
                }
            ]
        },
        "execution_log": [{"stage": "complete"}],
        "verification_report": [{"passed": True}],
    }
    for key, value in files.items():
        (folder / f"{key}.json").write_text(json.dumps(value))
    (folder / "demo_final.mp4").write_bytes(b"video")
    return folder


def memories():
    return {kind: {"run": "a" * 32, "text": kind} for kind in ("tour", "review")}


def test_matches_completed_v2_same_sha_and_brief(tmp_path):
    memory = make_run(tmp_path, "memory", "juniper", memories())
    control = make_run(tmp_path, "control", "control", {})
    assert matched_pair(tmp_path) == (memory, control)


def test_rejects_different_release_or_brief(tmp_path):
    make_run(tmp_path, "memory", "juniper", memories())
    make_run(tmp_path, "control", "control", {}, brief="different")
    assert matched_pair(tmp_path) is None


def test_rejects_incomplete_or_nonempty_control(tmp_path):
    make_run(tmp_path, "memory", "juniper", memories())
    control = make_run(tmp_path, "control", "control", {})
    (control / "demo_final.mp4").unlink()
    assert matched_pair(tmp_path) is None
    (control / "demo_final.mp4").write_bytes(b"video")
    discovery = json.loads((control / "discovery.json").read_text())
    discovery["sources"] = memories()
    (control / "discovery.json").write_text(json.dumps(discovery))
    assert matched_pair(tmp_path) is None
