from typing import Literal, Annotated
from pydantic import BaseModel, ConfigDict, Field, model_validator

Text = Annotated[str, Field(min_length=1, max_length=300)]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProjectAnalysis(Contract):
    name: str
    framework: str = "Vite + React"
    files: list[str]
    readme: str
    scripts: dict[str, str]
    install: str
    start: str = (
        "node node_modules/vite/bin/vite.js --host 127.0.0.1 --port <free> --strictPort"
    )
    default_port: int = 5173


class Target(Contract):
    by: Literal["button", "label", "text", "testid", "heading", "link"]
    name: Text


class Action(Contract):
    kind: Literal["navigate", "click", "fill", "press", "wait_for", "scroll"]
    target: Target | None = None
    value: str = ""

    @model_validator(mode="after")
    def check(self):
        if self.kind == "navigate":
            if self.value != "/":
                raise ValueError("Only the app root is supported")
        elif self.kind == "scroll":
            if self.value not in ("up", "down"):
                raise ValueError("Use up or down")
        else:
            if not self.target:
                raise ValueError("Missing locator")
            if self.kind == "press" and self.value not in (
                "Enter",
                "Tab",
                "Escape",
                "Space",
            ):
                raise ValueError("Unsupported key")
        if len(self.value) > 160:
            raise ValueError("Value too long")
        return self


class Scene(Contract):
    id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,36}$")
    title: Text
    objective: Text
    actions: list[Action] = Field(min_length=1, max_length=12)
    assertions: list[Target] = Field(min_length=1, max_length=6)
    narration: Text
    caption: str = Field(min_length=1, max_length=86)
    seconds: int = Field(ge=3, le=60)
    focus: Target | None = None


class Storyboard(Contract):
    title: Text
    narrative: Text
    scenes: list[Scene] = Field(min_length=1, max_length=10)

    @model_validator(mode="after")
    def unique(self):
        if len({s.id for s in self.scenes}) != len(self.scenes):
            raise ValueError("Scene IDs must be unique")
        return self


class Take(Contract):
    reused_from: str = ""
    scene: str
    phase: Literal["rehearse", "record"]
    attempt: int
    passed: bool = False
    elapsed: float = 0
    timestamps: list[float] = Field(default_factory=list)
    error: str = ""
    failed_action: int | None = None
    console: list[str] = Field(default_factory=list)
    screenshot: str = ""
    video: str = ""
    snapshot: str = ""


class Brief(Contract):
    description: Text = "Orbit launch board"
    features: Text = "Add and complete tasks"
    audience: Text = "Product teams"
    seconds: int = Field(default=20, ge=13, le=120)
