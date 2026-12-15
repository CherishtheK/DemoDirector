"""Retrieve reviewed excerpts from one Entire checkpoint, scoped to the Pocket build."""

import argparse
import asyncio
import json
from agent.graph import BASE

DATASET = "pocket_build_decisions"
CHECKPOINT = "01M9XKJ8WGPQYD8MSRMVB84BFF"
QUESTIONS = {
    "Why did we add a no-memory control?": ("Motivation", "Design"),
    "What did we keep constant across both runs?": ("Design",),
    "How did the two recordings differ?": ("Outcome", "Caveat"),
}


def extract(text, question):
    header, *lines = text.strip().splitlines()
    if header != f"Entire checkpoint {CHECKPOINT}":
        raise ValueError("Unrecognized checkpoint")
    fields = dict(line.split(" | ", 1) for line in lines)
    return [fields[name] for name in QUESTIONS[question]]


async def query(question):
    import cognee

    if question not in QUESTIONS:
        raise ValueError("Select a build question")
    rows = await cognee.search(
        question,
        datasets=[DATASET],
        query_type=cognee.SearchType.CHUNKS_LEXICAL,
        top_k=3,
    )
    for row in rows:
        if row["dataset_name"] != DATASET:
            continue
        for chunk in row["search_result"]:
            try:
                quotes = extract(chunk["text"], question)
            except (ValueError, KeyError):
                continue
            return dict(question=question, quotes=quotes, checkpoint=CHECKPOINT)
    raise LookupError("No matching decision in Cognee")


async def load():
    import cognee

    text = (BASE / "data/pocket_decision.txt").read_text().strip()
    for question in QUESTIONS:
        extract(text, question)
    await cognee.remember(text, dataset_name=DATASET, self_improvement=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["load", "ask"])
    parser.add_argument(
        "--question", choices=list(QUESTIONS), default=next(iter(QUESTIONS))
    )
    args = parser.parse_args()
    if args.command == "load":
        asyncio.run(load())
    else:
        print("ANSWER " + json.dumps(asyncio.run(query(args.question))))
