import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("args", "status", "prefix"),
    [
        ([], 2, b"Usage:"),
        (["a", "b"], 2, b"Usage:"),
        (["maps/bad/open_edge.cub"], 1, b"Error\n"),
        (["maps/absent.cub"], 1, b"Error\n"),
    ],
)
def test_command_line(args: list[str], status: int, prefix: bytes) -> None:
    run = subprocess.run(
        [sys.executable, "main.py", *args], capture_output=True, timeout=10
    )
    assert run.returncode == status
    stderr = run.stderr.replace(b"\r\n", b"\n")
    assert stderr.startswith(prefix) and b"Traceback" not in stderr


def test_bad_files_are_exercised() -> None:
    for path in Path("maps/bad").glob("*.cub"):
        from cub3d.model import SceneFormatError
        from cub3d.parser import parse_scene

        with pytest.raises(SceneFormatError):
            parse_scene(path)
