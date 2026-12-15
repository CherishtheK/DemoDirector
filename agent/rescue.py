"""Repair only a unique, near-identical accessible name. Never edit assertions."""

import re
from difflib import SequenceMatcher
from models import Scene, Take


def repair(scene: Scene, failure: Take) -> Scene | None:
    index = failure.failed_action
    if index is None or failure.passed:
        return None
    target = scene.actions[index].target
    if not target or target.by not in ("button", "label", "heading", "link"):
        return None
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
