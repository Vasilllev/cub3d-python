"""Run a cub3D scene."""

import sys

from cub3d.graphics import run
from cub3d.model import CubError
from cub3d.parser import parse_scene


def main(args: list[str]) -> int:
    if len(args) != 1:
        print("Usage: python main.py <scene.cub>", file=sys.stderr)
        return 2
    try:
        scene = parse_scene(args[0])
        run(scene)
    except (CubError, OSError) as exc:
        print(f"Error\n{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
