"""Only verified Orbit evidence and approved scene IDs can influence replay."""

import json
import re
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from config import PLAN
from models import Action, Contract, Storyboard, Target, Take

SCENES = ("overview", "add", "finish")


class Preference(Contract):
    order: list[Literal["overview", "add", "finish"]] = Field(
        min_length=1, max_length=3
    )

    @model_validator(mode="after")
    def check_order(self):
        if len(set(self.order)) != len(self.order):
            raise ValueError("Choose each scene at most once")
        return self


class Memory(Contract):
    source: Literal["verification", "feedback"]
    run_id: str = Field(pattern=r"^[a-f0-9]{32}$")
    note: str = Field(min_length=1, max_length=360)
    preference: Preference | None = None

    @model_validator(mode="after")
    def check_source(self):
        if (self.source == "feedback") != (self.preference is not None):
            raise ValueError("Only feedback sets scene order")
        return self

    def document(self) -> str:
        policy = ",".join(self.preference.order) if self.preference else "enter"
        return f"Orbit {self.source} {self.run_id} policy {policy} | {self.note}"

    @classmethod
    def parse(cls, text: str):
        match = re.fullmatch(
            r"Orbit (feedback|verification) ([a-f0-9]{32}) policy ([a-z,]+) [|] (.+)",
            text.strip(),
            re.S,
        )
        if not match:
            raise ValueError("Unrecognized Cognee source")
        source, run_id, policy, note = match.groups()
        if source == "verification" and policy != "enter":
            raise ValueError("Unsupported shortcut")
        return cls(
            source=source,
            run_id=run_id,
            note=note,
            preference=(
                enforce_omissions(note, Preference(order=policy.split(",")))
                if source == "feedback"
                else None
            ),
        )


def build_plan(memories: list[Memory]) -> Storyboard:
    board = Storyboard.model_validate_json(PLAN.read_text())
    scenes = {scene.id: scene for scene in board.scenes}
    for memory in memories:
        if memory.preference:
            board.scenes = [scenes[key] for key in memory.preference.order]
            board.narrative = board.scenes[0].caption
        elif memory.source == "verification":
            scenes["add"].actions[-1] = Action(
                kind="press", target=Target(by="label", name="Task name"), value="Enter"
            )
            scenes["add"].caption = "Press Enter to add release notes to the sprint."
    return board


def evidence(folder: Path) -> Memory | None:
    """A click timeout alone never authorizes learning a new action."""
    report = [
        Take.model_validate(row)
        for row in json.loads((folder / "verification_report.json").read_text())
    ]
    add = [t for t in report if t.scene == "add"]
    if not any(
        not t.passed
        and t.failed_action == 1
        and 'button "Add task" [disabled]' in t.snapshot
        for t in add
    ):
        return None
    if not all(
        any(t.phase == phase and t.passed and not t.reused_from for t in add)
        for phase in ("rehearse", "record")
    ):
        return None
    board = Storyboard.model_validate_json((folder / "storyboard.json").read_text())
    action = next(s.actions[-1] for s in board.scenes if s.id == "add")
    if action != Action(
        kind="press", target=Target(by="label", name="Task name"), value="Enter"
    ):
        return None
    return Memory(
        source="verification",
        run_id=folder.name,
        note="Orbit keyboard mode disabled Add task. Pressing Enter in Task name created Publish release notes in rehearsal and recording.",
    )


def interpret(note: str) -> Preference:
    """Model translates prose to a closed set of scene IDs. It cannot supply browser code."""
    import os
    from openai import OpenAI

    with OpenAI(timeout=25, max_retries=1) as client:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": 'Return only JSON with key order, an ordered array of distinct allowed scene IDs. overview is the introduction, add creates a task, finish checks off work and shows progress. Default ["overview","add","finish"]. Follow reviewer order and omissions. Keep add unless explicitly excluded. Never invent IDs.',
                },
                {"role": "user", "content": note},
            ],
        )
    parsed = Preference.model_validate_json(response.choices[0].message.content or "")
    return enforce_omissions(note, parsed)


def enforce_omissions(note: str, parsed: Preference) -> Preference:
    """Explicit exclusions take precedence over a model's default scene list."""
    aliases = {
        "overview": "(?:board overview|overview|intro(?:duction)?)",
        "add": "(?:task creation|adding tasks)",
        "finish": "(?:task completion|completed work)",
    }
    order = list(parsed.order)
    for key, alias in aliases.items():
        if re.search(
            rf"(?:^|[.!?;,]\s*|\band\s+)(?:please\s+)?(?:skip|omit|remove|drop)\s+(?:the\s+)?{alias}\b",
            note,
            re.I,
        ):
            if key in order:
                order.remove(key)
    return Preference(order=order)
