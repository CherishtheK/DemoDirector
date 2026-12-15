"""Read back exact project-scoped viewer notes. The local index contains IDs only."""

import json, re, uuid
from agent.graph import BASE

DATASET = "demodirector_story_feedback"
INDEX = BASE / "outputs" / "story_reviews.json"


def ids():
    return json.loads(INDEX.read_text()) if INDEX.exists() else []


async def lookup(key):
    import cognee

    if not re.fullmatch("[0-9a-f]{32}", key):
        raise ValueError("Invalid review")
    marker = "review" + key
    rows = await cognee.search(
        marker,
        datasets=[DATASET],
        query_type=cognee.SearchType.CHUNKS_LEXICAL,
        top_k=10,
    )
    for row in rows:
        if row["dataset_name"] != DATASET:
            continue
        for chunk in row["search_result"]:
            text = chunk["text"].strip()
            if text.startswith(marker + " "):
                note = json.loads(text[len(marker) + 1 :])
                if note["id"] == key and re.fullmatch("[0-9a-f]{32}", note["film"]):
                    return note
    raise LookupError("Review missing from Cognee")


async def remember(film, text):
    import cognee

    text = " ".join(text.split())
    if not 1 <= len(text) <= 500 or not re.fullmatch("[0-9a-f]{32}", film):
        raise ValueError("Invalid feedback")
    key = uuid.uuid4().hex
    note = dict(id=key, film=film, text=text)
    await cognee.remember(
        "review" + key + " " + json.dumps(note, ensure_ascii=False),
        dataset_name=DATASET,
        self_improvement=False,
    )
    if await lookup(key) != note:
        raise ValueError("Feedback mismatch")
    tmp = INDEX.with_suffix("." + key)
    tmp.write_text(json.dumps([*ids(), key]))
    tmp.replace(INDEX)
    return note


async def recent():
    return [await lookup(key) for key in ids()[-3:]]


if __name__ == "__main__":
    import asyncio, sys

    film = sys.argv[1]
    if (
        not re.fullmatch("[0-9a-f]{32}", film)
        or not (BASE / "outputs" / "stories" / film / "story.mp4").is_file()
    ):
        raise ValueError("Choose a rendered video")
    print("REVIEW " + asyncio.run(remember(film, sys.stdin.read()))["id"])
