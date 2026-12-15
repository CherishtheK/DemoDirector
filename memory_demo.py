"""Rehearse a new take or save an investor review. Each invocation performs live recall."""

import argparse, asyncio, json, re
from pathlib import Path
from agent.graph import Graph
from agent.memory import Memory, build_plan, evidence, interpret
from agent.orchestrator import run
from config import BASE
from runtime.local import LocalRuntime

OUT = BASE / "outputs"


def emit(label: str, **data) -> None:
    print("ORBIT " + json.dumps(dict(stage=label, **data)), flush=True)


async def execute(args):
    graph = Graph(args.project)
    emit("Opening Cognee", project=graph.project)
    if args.command == "feedback":
        if not re.fullmatch("[0-9a-f]{32}", args.run_id):
            raise ValueError("Run ID required")
        folder = OUT / args.run_id
        if json.loads((folder / "memory.json").read_text())["project"] != graph.project:
            raise ValueError("Review belongs to another project")
        note = " ".join(input().split())
        if not 1 <= len(note) <= 320:
            raise ValueError("Review must be 1–320 characters")
        review = Memory(
            source="feedback", run_id=folder.name, note=note, preference=interpret(note)
        )
        emit("Saving feedback", order=review.preference.order)
        await graph.remember(review)
        emit("Saved", memory=review.model_dump())
        return
    if not args.trust_local:
        raise PermissionError("Authorize the bundled project first")
    memories = await graph.recall()
    audit = dict(
        project=graph.project,
        routes=graph.routes,
        memories=[m.model_dump() for m in memories],
    )
    emit("Recalled", **audit)
    board = build_plan(memories)
    # Sync Playwright must execute outside Cognee's running event loop.
    folder = await asyncio.to_thread(
        run,
        trusted=True,
        plan=board,
        backend=LocalRuntime(keyboard_only=True),
        notify=lambda message: emit(message),
    )
    (folder / "memory.json").write_text(json.dumps(audit, indent=2))
    learned = evidence(folder)
    if learned:
        emit("Saving verified recovery", folder=folder.name)
        await graph.remember(learned)
    emit("Ready", folder=folder.name, learned=bool(learned))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run", "feedback"])
    parser.add_argument("--project", default="stage")
    parser.add_argument("--run-id", default="")
    parser.add_argument("--trust-local", action="store_true")
    asyncio.run(execute(parser.parse_args()))
