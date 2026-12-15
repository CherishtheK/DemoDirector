"""Ingest only reviewed excerpts. A raw Entire transcript never goes to the model."""

import json
import subprocess
from agent.graph import BASE

DATASET = "demo_story_evidence"
RECORDS = json.loads((BASE / "data/story_sources.json").read_text())


def document(row):
    return "DemoDirector checkpoint " + row["id"] + "\n" + "\n".join(row["quotes"])


def verify():
    for r in RECORDS:
        commit = subprocess.check_output(
            ["git", "log", "-1", "--format=%B", r["commit"]], text=True
        )
        transcript = subprocess.check_output(
            ["entire", "checkpoint", "explain", r["id"], "--full"], text=True
        )
        if "Entire-Checkpoint: " + r["id"] not in commit or not all(
            q in transcript for q in r["quotes"]
        ):
            raise ValueError("Unverified source " + r["key"])


async def load():
    import cognee

    for r in RECORDS:
        await cognee.remember(document(r), dataset_name=DATASET, self_improvement=False)
        print("Indexed", r["key"], flush=True)


def matching(rows):
    texts = {
        c["text"].strip()
        for row in rows
        if row["dataset_name"] == DATASET
        for c in row["search_result"]
    }
    return [r for r in RECORDS if document(r) in texts]


async def recall():
    import cognee

    rows = await cognee.search(
        "DemoDirector checkpoint",
        datasets=[DATASET],
        query_type=cognee.SearchType.CHUNKS_LEXICAL,
        top_k=15,
    )
    sources = matching(rows)
    if len(sources) != len(RECORDS):
        raise LookupError(
            "Incomplete development memory. Run python story_memory.py load."
        )
    return sources


if __name__ == "__main__":
    import asyncio, sys

    if sys.argv[1:] == ["verify"]:
        verify()
        print("All quotes match Entire and linked commits.")
    elif sys.argv[1:] == ["load"]:
        asyncio.run(load())
    elif sys.argv[1:] == ["check"]:
        print([r["key"] for r in asyncio.run(recall())])
    else:
        raise SystemExit("Use verify, load or check")
