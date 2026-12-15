"""One process per operation keeps Ladybug and asyncio resources off the Streamlit thread."""

import os, re
from dotenv import load_dotenv
from config import BASE
from agent.memory import Memory

load_dotenv(BASE / ".env")
os.environ.setdefault("LLM_MODEL", "openai/gpt-4.1-mini")
os.environ.setdefault("TELEMETRY_DISABLED", "true")


class Graph:
    def __init__(self, project: str):
        if not re.fullmatch("[a-z0-9_]{1,24}", project):
            raise ValueError("Use 1–24 lowercase letters, digits or underscores")
        self.project = project
        self.routes: dict[str, str] = {}

    def dataset(self, source: str) -> str:
        return f"orbit_{self.project}_{source}"

    async def remember(self, memory: Memory) -> None:
        import cognee

        await cognee.remember(
            memory.document(),
            dataset_name=self.dataset(memory.source),
            self_improvement=False,
        )

    async def recall(self) -> list[Memory]:
        texts = await self.sources(
            ("verification", "feedback"),
            "What does the Orbit investor want to see and how did Orbit create the task?",
        )
        memories = []
        for source, text in texts.items():
            memory = Memory.parse(text)
            if memory.source != source:
                raise ValueError("Memory source mismatch")
            memories.append(memory)
        return memories

    async def sources(self, kinds: tuple[str, ...], query: str) -> dict[str, str]:
        import cognee
        from cognee.api.v1.datasets import datasets

        known = {d.name for d in await datasets.list_datasets()}
        selected = {}
        active = [
            self.dataset(source) for source in kinds if self.dataset(source) in known
        ]
        if not active:
            return {}
        # Semantic graph context identifies relevant documents. Preserve exact source
        # text and recency when an earlier review ranks above a new correction.
        contexts = await cognee.search(
            query,
            query_type=cognee.SearchType.GRAPH_COMPLETION,
            datasets=active,
            only_context=True,
            top_k=6,
        )
        by_name = {row["dataset_name"]: str(row["search_result"]) for row in contexts}
        for source in kinds:
            name = self.dataset(source)
            if name not in known:
                continue
            # Read the original graph chunks for exact evidence, including the run ID.
            rows = await cognee.search(
                f"Orbit {source}",
                query_type=cognee.SearchType.CHUNKS_LEXICAL,
                datasets=[name],
                top_k=100,
            )
            chunks = [
                chunk
                for row in rows
                if row["dataset_name"] == name
                for chunk in row["search_result"]
            ]
            if not chunks:
                raise RuntimeError(f"No readable graph evidence for {name}")
            latest = max(chunks, key=lambda row: row["created_at"])
            context = by_name.get(name, "")
            text = latest["text"].strip()
            nodes = re.findall(
                r"__node_content_start__\s*(.*?)\s*__node_content_end__", context, re.S
            )
            match = next((node for node in nodes if node == text), None)
            self.routes[source] = (
                "Graph node + source verified" if match else "Latest indexed source"
            )
            selected[source] = match or text
        return selected
