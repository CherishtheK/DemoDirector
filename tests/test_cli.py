import sys, runpy
from pathlib import Path
from agent import orchestrator


def test_options(monkeypatch):
    values = {}
    monkeypatch.setattr(orchestrator, "run", lambda **kwargs: values.update(kwargs))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            "--trust-local",
            "--ai",
            "--seconds",
            "32",
            "--audience",
            "Developers",
        ],
    )
    runpy.run_path("main.py", run_name="__main__")
    assert values["brief"].seconds == 32 and values["brief"].audience == "Developers"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            "--trust-local",
            "--resume",
            "prior",
            "--redo",
            "finish",
            "--retries",
            "0",
        ],
    )
    runpy.run_path("main.py", run_name="__main__")
    assert (
        values["resume"] == Path("prior")
        and values["redo"] == "finish"
        and values["retries"] == 0
    )
