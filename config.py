from pathlib import Path
from typing import Literal
from pydantic import Field
from models import Contract

BASE = Path(__file__).resolve().parent
EXAMPLE = BASE / "examples/demo_target"
PLAN = BASE / "examples/orbit.json"


class Style(Contract):
    background: str = Field(default="#10182F", pattern="^#[0-9A-Fa-f]{6}$")
    accent: str = Field(default="#62E4C5", pattern="^#[0-9A-Fa-f]{6}$")
    font_size: int = Field(default=30, ge=20, le=40)
    padding: int = Field(default=48, ge=32, le=80)
    width: Literal[1280, 1920] = 1280
    subtitles: Literal["plain", "boxed"] = "plain"


STYLES = {
    "Midnight": Style(),
    "Plum": Style(background="#261635", accent="#FFAE83", subtitles="boxed"),
}
