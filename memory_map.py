"""Read a Pocket workspace's real Cognee graphs without calling a model."""

import argparse
import asyncio
import json
import re
from datetime import datetime, timezone

from pocket import PocketGraph


def project_dataset(kind, nodes, edges):
    """Keep the source chunks and their actual entity relations, omitting system nodes."""
    info = {str(node): properties for node, properties in nodes}
    links = [(str(a), str(b), str(verb)) for a, b, verb, *_ in edges]
    records = []
    for key, props in info.items():
        if props.get("type") != "DocumentChunk":
            continue
        match = re.fullmatch(
            rf"Pocket {kind} run ([a-f0-9]{{32}}) [|] (.+)",
            str(props.get("text", "")).strip(),
            re.S,
        )
        if not match:
            continue
        run_id, body = match.groups()
        entities = {
            b: info[b]["name"]
            for a, b, verb in links
            if a == key
            and verb == "contains"
            and b in info
            and info[b].get("type") == "Entity"
            and info[b].get("name")
        }
        relations = [
            (entities[a], verb, entities[b])
            for a, b, verb in links
            if a in entities and b in entities
        ]
        records.append(
            dict(
                run=run_id,
                body=body,
                created=int(props["created_at"]),
                entities=list(entities.values()),
                relations=relations,
            )
        )
    return sorted(records, key=lambda item: item["created"], reverse=True)


async def snapshot(workspace):
    graph = PocketGraph(workspace)
    from cognee.api.v1.datasets import datasets
    from cognee.modules.users.methods import get_default_user
    from cognee.context_global_variables import set_database_global_context_variables
    from cognee.infrastructure.databases.graph import get_graph_engine

    user = await get_default_user()
    available = {ds.name: ds for ds in await datasets.list_datasets()}
    result = {"workspace": workspace, "tour": [], "review": []}
    for kind in ("tour", "review"):
        ds = available.get(graph.dataset(kind))
        if ds is None:
            continue
        async with set_database_global_context_variables(ds.id, user.id):
            db = await get_graph_engine()
            nodes, edges = await db.get_graph_data()
            result[kind] = project_dataset(kind, nodes, edges)
    result["read_at"] = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
    return result


def select_records(data, saved=None):
    """Never pair feedback with a different baseline or show a later edit as a past review."""

    def select(kind, run_id=None):
        original = saved.get(kind) if saved is not None else None
        if saved is not None and not original:
            return None
        return next(
            (
                r
                for r in data[kind]
                if (run_id is None or r["run"] == run_id)
                and (
                    original is None
                    or (r["run"] == original["run"] and r["body"] == original["text"])
                )
            ),
            None,
        )

    tour = select("tour")
    return tour, select("review", tour["run"]) if tour else None


def graph_dot(record, kind):
    """Display real directed relationships. Shorten internal IDs only in labels."""
    nodes = record["entities"]
    names = {name: f"n{i}" for i, name in enumerate(nodes)}
    fill = "#D5F4DC" if kind == "tour" else "#FFE9C9"
    lines = [
        "digraph memory {",
        'graph [rankdir=LR, bgcolor="transparent", pad=0.15, nodesep=0.30, ranksep=0.30];',
        f'node [shape=box,style="rounded,filled",fontname="Arial",fontsize=13,color="{fill}",fillcolor="{fill}",fontcolor="#163B35",margin="0.15,0.12"];',
        'edge [fontname="Arial",fontsize=11,fontcolor="#4D645D",color="#749389",arrowsize=0.65];',
    ]
    for name, key in names.items():
        label = re.sub(r"[a-f0-9]{32}", lambda m: m.group()[:8], name)
        lines.append(f"{key} [label={json.dumps(label,ensure_ascii=False)}];")
    for a, verb, b in record["relations"]:
        lines.append(
            f'{names[a]} -> {names[b]} [label={json.dumps(verb.replace("_"," "))}];'
        )
    lines.append("}")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("workspace")
    result = asyncio.run(snapshot(parser.parse_args().workspace))
    print("MAP " + json.dumps(result))
