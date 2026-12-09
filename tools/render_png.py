"""Save a frame directly from the game renderer."""

import argparse
from math import radians

from cub3d.graphics import Renderer
from cub3d.movement import rotate
from cub3d.parser import parse_scene


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene")
    parser.add_argument("output")
    parser.add_argument("--angle", type=float, default=0, help="turn clockwise, degrees")
    args = parser.parse_args()
    scene = parse_scene(args.scene)
    rotate(scene.player, radians(args.angle))
    Renderer(scene).render().save(args.output)


if __name__ == "__main__":
    main()
