import os, signal, socket, subprocess, time
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from urllib.request import urlopen


class LocalRuntime:
    def __init__(self, *, keyboard_only: bool = False):
        self.keyboard_only = keyboard_only

    @contextmanager
    def launch(self, root: Path, log: Path, *, trusted: bool) -> Iterator[str]:
        if not trusted:
            raise PermissionError("Explicit local project authorization required")
        vite = root / "node_modules/vite/bin/vite.js"
        if not vite.is_file():
            raise FileNotFoundError("Install the trusted project's dependencies first")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        origin = f"http://127.0.0.1:{port}"
        # Skip npm lifecycle scripts. Vite configs and plugins still require trust.
        command = [
            "node",
            str(vite.resolve()),
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--strictPort",
        ]
        env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR") if k in os.environ}
        if self.keyboard_only:
            env["VITE_ORBIT_KEYBOARD"] = "1"
        with log.open("w") as stream:
            process = subprocess.Popen(
                command,
                cwd=root,
                stdout=stream,
                stderr=subprocess.STDOUT,
                env=env,
                start_new_session=True,
            )
            try:
                deadline = time.monotonic() + 25
                while time.monotonic() < deadline:
                    if process.poll() is not None:
                        raise RuntimeError(f"Vite exited. See {log}")
                    try:
                        with urlopen(origin, timeout=1) as response:
                            if response.status == 200:
                                break
                    except OSError:
                        time.sleep(0.15)
                else:
                    raise TimeoutError(f"Startup timed out. See {log}")
                yield origin
            finally:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                except ProcessLookupError:
                    process.wait()
