import json, time, uuid
from pathlib import Path
from typing import Callable
from playwright.sync_api import sync_playwright, Browser
from config import BASE, EXAMPLE, PLAN, Style
from runtime.base import RuntimeBackend
from runtime.local import LocalRuntime
from models import Storyboard, Take, Brief, ProjectAnalysis
from agent.director import plan_story
from agent.rescue import repair
from tools.reuse import reuse
from tools.analyzer import analyze
from tools.recorder import inspect_app, capture
from tools.editor import Renderer, FFmpegRenderer, duration
from tools.exporter import export


def run_scene(
    browser: Browser,
    origin: str,
    board: Storyboard,
    index: int,
    out: Path,
    phase: str,
    retries: int,
    attempts: list[Take],
    event: Callable[[str, str], None],
) -> Take:
    """Keep all evidence and update only the failed scene in the working plan."""
    scene = board.scenes[index]
    for attempt in range(retries + 1):
        event(phase, f"{scene.id} · attempt {attempt+1}")
        take = capture(browser, origin, scene, out, phase, attempt)
        attempts.append(take)
        event("assertions_passed" if take.passed else "attempt_failed", scene.id)
        if take.passed:
            break
        event("diagnose", take.error[:180])
        fixed = repair(scene, take) if attempt < retries else None
        if fixed is None:
            raise RuntimeError(f"Review {scene.id} in {out}: {take.error}")
        scene = board.scenes[index] = fixed
        (out / "storyboard.json").write_text(board.model_dump_json(indent=2))
        event("retry", str(scene.actions[take.failed_action]))
    return take


def run(
    *,
    trusted: bool = False,
    root: Path = EXAMPLE,
    plan: Path | Storyboard | None = None,
    retries: int = 1,
    resume: Path | None = None,
    redo: str | None = None,
    brief: Brief | None = None,
    style: Style = Style(),
    outputs: Path = BASE / "outputs",
    notify: Callable[[str], None] = print,
    backend: RuntimeBackend = LocalRuntime(),
    renderer: Renderer = FFmpegRenderer(),
    planner: Callable[[Browser, str, ProjectAnalysis, Path], Storyboard] | None = None,
) -> Path:
    """Run a local production, persist state transitions and return its directory."""
    if not 0 <= retries <= 3:
        raise ValueError("Choose 0 to 3 retries")
    if redo and not resume:
        raise ValueError("Use redo with resume")
    if planner and (brief or plan or resume):
        raise ValueError("Live discovery requires a fresh plan")
    if brief and (plan or resume):
        raise ValueError("Choose AI or a saved plan")
    root = root.resolve()
    out = outputs / uuid.uuid4().hex
    out.mkdir(parents=True)
    events = []
    attempts: list[Take] = []

    def save() -> None:
        (out / "verification_report.json").write_text(
            json.dumps([t.model_dump() for t in attempts], indent=2)
        )
        (out / "execution_log.json").write_text(json.dumps(events, indent=2))

    def event(stage: str, detail: str = "") -> None:
        events.append(dict(stage=stage, detail=detail, time=time.time()))
        save()
        notify(f"{stage} {detail}")

    try:
        event("analyze", str(out))
        analysis = analyze(root)
        (out / "project_analysis.json").write_text(analysis.model_dump_json(indent=2))
        event("launch")
        (out / "project.txt").write_text(str(root))
        (out / "style.json").write_text(style.model_dump_json(indent=2))
        recordings = {}
        with backend.launch(
            root, out / "startup.log", trusted=trusted
        ) as origin, sync_playwright() as pw:
            browser = pw.chromium.launch()
            event("inspect")
            snapshot = inspect_app(browser, origin)
            (out / "application.txt").write_text(snapshot)
            event("plan")
            plan = plan or (resume / "storyboard.json" if resume else PLAN)
            if planner:
                board = planner(browser, origin, analysis, out)
            elif brief:
                board = plan_story(analysis, snapshot, brief)
            elif isinstance(plan, Storyboard):
                board = plan.model_copy(deep=True)
            else:
                board = Storyboard.model_validate_json(plan.read_text())
            if redo and redo not in {scene.id for scene in board.scenes}:
                raise ValueError("Unknown scene")
            (out / "original_plan.json").write_text(board.model_dump_json(indent=2))
            (out / "storyboard.json").write_text(board.model_dump_json(indent=2))
            if resume:
                recordings = reuse(resume, out, board, redo)
                attempts.extend(recordings.values())
                for key in recordings:
                    event("reused", key)
            for phase in ("rehearse", "record"):
                for index, scene in enumerate(board.scenes):
                    if scene.id in recordings:
                        continue
                    take = run_scene(
                        browser,
                        origin,
                        board,
                        index,
                        out,
                        phase,
                        retries,
                        attempts,
                        event,
                    )
                    if phase == "record":
                        if duration(out / take.video) <= 0:
                            raise RuntimeError("Empty recording")
                        recordings[scene.id] = take
                    event("verified", scene.id)
            browser.close()
        event("edit")
        renderer.render(out, board, [recordings[s.id] for s in board.scenes], style)
        event("export")
        export(out, board)
        event("complete", str(out))
    except Exception as exc:
        event("failed", str(exc))
        raise
    return out
