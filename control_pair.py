"""Select recorded Pocket v2 runs for a same-release memory comparison."""

import json
from pathlib import Path


def evidence(folder: Path, workspace: str):
    try:
        discovery = json.loads((folder / "discovery.json").read_text())
        board = json.loads((folder / "storyboard.json").read_text())
        log = json.loads((folder / "execution_log.json").read_text())
        checks = json.loads((folder / "verification_report.json").read_text())
        video = folder / "demo_final.mp4"
        sources = discovery["sources"]
        if (
            discovery["workspace"] != workspace
            or discovery["tag"] != "v2"
            or not discovery["sha"]
            or not discovery["brief"]
            or not isinstance(board["scenes"], list)
            or not board["scenes"]
            or not log
            or log[-1]["stage"] != "complete"
            or not checks
            or not all(check["passed"] for check in checks)
            or not video.is_file()
            or video.stat().st_size == 0
        ):
            return None
        if workspace == "juniper":
            if (
                set(sources) != {"tour", "review"}
                or not all(
                    sources[k].get("run") and sources[k].get("text")
                    for k in ("tour", "review")
                )
                or sources["tour"]["run"] != sources["review"]["run"]
            ):
                return None
        elif workspace == "control":
            if sources or discovery["routes"]:
                return None
        else:
            return None
        for scene in board["scenes"]:
            if not scene.get("actions") or not scene.get("assertions"):
                return None
        return discovery, board
    except (OSError, ValueError, KeyError, TypeError):
        return None


def matched_pair(output: Path):
    """Return actual completed juniper/control v2 folders, or None."""
    runs = {"juniper": [], "control": []}
    for folder in output.iterdir() if output.is_dir() else ():
        if not folder.is_dir():
            continue
        for workspace in runs:
            record = evidence(folder, workspace)
            if record:
                runs[workspace].append((folder, record[0]))
    for memory, memory_info in sorted(
        runs["juniper"], key=lambda x: x[0].stat().st_mtime, reverse=True
    ):
        for control, control_info in sorted(
            runs["control"], key=lambda x: x[0].stat().st_mtime, reverse=True
        ):
            if (memory_info["sha"], memory_info["brief"]) == (
                control_info["sha"],
                control_info["brief"],
            ):
                return memory, control
    return None
