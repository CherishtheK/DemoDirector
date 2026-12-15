from pathlib import Path
from typing import Protocol, ContextManager


class RuntimeBackend(Protocol):
    def launch(self, root: Path, log: Path, *, trusted: bool) -> ContextManager[str]:
        """Yield a ready application origin and release resources on exit."""
        ...
