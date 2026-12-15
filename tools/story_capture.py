"""Capture the two approved product views from one local release."""

from agent.orchestrator import run
from agent.repository import Shot, Cut, compile_cut
from prepare_pocket import ROOT
from tools.releases import release
from tools.explore import explore
import json


def capture(story):
    def planner(browser, origin, analysis, out):
        views = explore(browser, origin)
        shots = []
        for heading, index in [("Spending by category", 6), ("Monthly budget", 7)]:
            view = next(i for i, v in enumerate(views, 1) if v.heading == heading)
            shots.append(
                Shot(view=view, caption=heading, narration=story["shots"][index][2])
            )
        return compile_cut(
            Cut(narrative="Pocket spending and budgets", shots=shots), views
        )

    with release(ROOT, "v2", trusted=True) as (root, sha):
        dest = run(trusted=True, root=root, planner=planner)
    checks = json.loads((dest / "verification_report.json").read_text())
    if len(checks) != 4 or not all(c["passed"] for c in checks):
        raise ValueError("Incomplete Pocket verification")
    return dict(runs={"v2": dest.name}, sha=sha, checks=len(checks))
