"""Prepare the trusted version, recall two sources, explore, plan, verify and record."""

import argparse, asyncio, json, re
from pathlib import Path

from agent.graph import Graph
from agent.orchestrator import run
from agent.repository import catalog, direct
from config import BASE
from prepare_pocket import ROOT
from tools.explore import explore
from tools.releases import release

BRIEF = "Give investors a concise tour of the team's spending tools."
REVIEW = "Start with the second scene from our previous demo. Drop its first scene. Then show a new feature."
OUT = BASE / "outputs"


def emit(stage: str, **details):
    print("POCKET " + json.dumps(dict(stage=stage, **details)), flush=True)


class PocketGraph(Graph):
    def dataset(self, source: str) -> str:
        return f"pocket_{self.project}_{source}"

    async def save(self, kind: str, run_id: str, text: str):
        import cognee

        await cognee.remember(
            f"Pocket {kind} run {run_id} | {text}",
            dataset_name=self.dataset(kind),
            self_improvement=False,
        )

    async def history(self):
        sources = await self.sources(
            ("tour", "review"),
            "Which Pocket features were shown in the previous investor demo and what did the reviewer request?",
        )
        parsed = {}
        for kind, text in sources.items():
            match = re.fullmatch(
                rf"Pocket {kind} run ([0-9a-f]{{32}}) [|] (.+)", text.strip(), re.S
            )
            if not match:
                raise ValueError("Unrecognized Pocket source")
            parsed[kind] = dict(run=match[1], text=match[2])
        if "review" in parsed and (
            "tour" not in parsed or parsed["review"]["run"] != parsed["tour"]["run"]
        ):
            parsed.pop("review")
        return parsed


def produce(args, history, routes):
    prior = json.loads(history["tour"]["text"]) if "tour" in history else {}
    feedback = history.get("review", {}).get("text", "")
    with release(args.repo, args.tag, trusted=args.trust_local) as (root, sha):
        emit("Launch", tag=args.tag, sha=sha)

        def live_plan(browser, origin, analysis, out):
            views = explore(browser, origin)
            rows = catalog(views, prior)
            audit = dict(
                repo=str(args.repo),
                sha=sha,
                tag=args.tag,
                workspace=args.workspace,
                brief=args.brief,
                routes=routes,
                sources=history,
                discovered=rows,
            )
            (out / "discovery.json").write_text(json.dumps(audit, indent=2))
            emit("Discovered", views=[v.button for v in views])
            board = direct(analysis, views, args.brief, prior, feedback)
            emit("Selected", scenes=[s.title for s in board.scenes])
            return board

        folder = run(
            trusted=True, root=root, planner=live_plan, notify=lambda msg: emit(msg)
        )
    return folder


async def execute(args):
    graph = PocketGraph(args.workspace)
    if args.command == "review":
        if not re.fullmatch("[0-9a-f]{32}", args.run_id):
            raise ValueError("A completed v1 run is required")
        folder = OUT / args.run_id
        audit = json.loads((folder / "discovery.json").read_text())
        if (
            audit["tag"] != "v1"
            or audit["workspace"] != args.workspace
            or not (folder / "learned.json").is_file()
        ):
            raise ValueError(
                "Review must refer to the learned v1 tour in this workspace."
            )
        review = " ".join(input().split())
        if not 1 <= len(review) <= 300:
            raise ValueError("Provide a short sample review")
        await graph.save("review", folder.name, review)
        emit("Review saved", workspace=args.workspace)
        return
    if not args.trust_local or args.repo.resolve() != ROOT.resolve():
        raise PermissionError("Authorize the prepared Pocket repository")
    if not 1 <= len(args.brief.strip()) <= 250:
        raise ValueError("Enter a short product brief")
    emit("Querying Cognee")
    history = await graph.history()
    emit("Recalled", sources=list(history))
    folder = await asyncio.to_thread(produce, args, history, graph.routes)
    if args.tag == "v1":
        board = json.loads((folder / "storyboard.json").read_text())
        tour = {
            "views": [
                dict(
                    button=s["actions"][0]["target"]["name"],
                    heading=s["assertions"][0]["name"],
                )
                for s in board["scenes"]
            ]
        }
        emit("Saving verified tour")
        await graph.save("tour", folder.name, json.dumps(tour))
        (folder / "learned.json").write_text(json.dumps(tour, indent=2))
    emit("Ready", run_id=folder.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "review"])
    parser.add_argument("--workspace", default="juniper")
    parser.add_argument("--tag", choices=["v1", "v2"], default="v1")
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--brief", default=BRIEF)
    parser.add_argument("--run-id", default="")
    parser.add_argument("--trust-local", action="store_true")
    asyncio.run(execute(parser.parse_args()))
