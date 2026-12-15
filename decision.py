"""Index only a reviewed project-document excerpt, never raw agent transcripts."""

import argparse
import asyncio
import json
import re
from agent.graph import BASE

DATASET = "orbit_decisions"


async def decision(command: str) -> None:
    import cognee

    if command == "load":
        excerpt = (BASE / "data/decision.md").read_text().strip()
        if not re.fullmatch(r"Entire checkpoint [0-9A-Z]{26}\n\n[^\n]{1,600}", excerpt):
            raise ValueError("Provide one reviewed decision paragraph")
        await cognee.remember(excerpt, dataset_name=DATASET, self_improvement=False)
        return
    rows = await cognee.search(
        "Why persist a verified shortcut after a retry?",
        datasets=[DATASET],
        query_type=cognee.SearchType.CHUNKS_LEXICAL,
        top_k=1,
    )
    for row in rows:
        if row["dataset_name"] != DATASET:
            continue
        for chunk in row["search_result"]:
            parts = chunk["text"].strip().split("\n\n", 1)
            if len(parts) == 2 and re.fullmatch(
                r"Entire checkpoint [0-9A-Z]{26}", parts[0]
            ):
                print(
                    "DECISION " + json.dumps(dict(reference=parts[0], answer=parts[1]))
                )
                return
    raise LookupError("Load the reviewed excerpt first")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["load", "ask"])
    asyncio.run(decision(parser.parse_args().command))
