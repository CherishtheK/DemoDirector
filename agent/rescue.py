"""Repair only a unique, near-identical accessible name. Never edit assertions."""

import re
from difflib import SequenceMatcher
from models import Scene, Take, Action, Target


def repair(scene: Scene, failure: Take) -> Scene | None:
    index = failure.failed_action
    if index is None or failure.passed:
        return None
    target = scene.actions[index].target
    if not target or target.by not in ("button", "label", "heading", "link"):
        return None
    # Orbit offers a documented keyboard shortcut. Only try it when the live
    # accessibility tree confirms this exact form and its disabled button.
    if (
        scene.actions[index].kind == "click"
        and index > 0
        and target == Target(by="button", name="Add task")
        and scene.actions[index - 1].kind == "fill"
        and scene.actions[index - 1].target == Target(by="label", name="Task name")
        and 'button "Add task" [disabled]' in failure.snapshot
        and "Press Enter to add a task" in failure.snapshot
    ):
        proposal = scene.model_copy(deep=True)
        proposal.actions[index] = Action(
            kind="press", target=proposal.actions[index - 1].target, value="Enter"
        )
        return proposal
    role = "textbox" if target.by == "label" else target.by
    names = re.findall(rf'(?m)^\s*- {role} "([^"]+)"', failure.snapshot)
    ranked = sorted(
        (
            (
                SequenceMatcher(None, target.name.casefold(), name.casefold()).ratio(),
                name,
            )
            for name in names
        ),
        reverse=True,
    )
    if not ranked:
        return None
    score, candidate = ranked[0]
    if score < 0.86 or candidate == target.name:
        return None
    # A runner-up just below the cutoff can still signal ambiguity.
    if len(ranked) > 1 and score - ranked[1][0] < 0.12:
        return None
    proposal = scene.model_dump()
    proposal["actions"][index]["target"]["name"] = candidate
    return Scene.model_validate(proposal)
