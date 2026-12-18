import argparse
from math import radians

from cub3d.graphics import Renderer
from cub3d.movement import rotate
from cub3d.parser import parse_scene


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Save a frame directly from the game renderer."
    )
    parser.add_argument("scene")
    parser.add_argument("output")
    parser.add_argument("--angle", type=float, default=0, help="turn clockwise, degrees")
    parser.add_argument("--minimap", action="store_true")
    parser.add_argument("--shading", action="store_true")
    args = parser.parse_args()
    scene = parse_scene(args.scene)
    rotate(scene.player, radians(args.angle))
    renderer = Renderer(scene)
    renderer.minimap = args.minimap
    renderer.shading = args.shading
    renderer.render().save(args.output)


if __name__ == "__main__":
    main()
