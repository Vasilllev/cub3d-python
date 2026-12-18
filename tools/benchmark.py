import argparse

from cub3d.graphics import benchmark
from cub3d.parser import parse_scene


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure a full turn with the same renderer as the game."
    )
    parser.add_argument("scene")
    parser.add_argument("--frames", type=int, default=240)
    parser.add_argument("--window", action="store_true")
    args = parser.parse_args()
    if args.frames < 1:
        parser.error("--frames must be positive")
    render, total = benchmark(parse_scene(args.scene), 960, 600, args.frames, args.window)
    print(f"render={render:.2f} ms  total={total:.2f} ms  FPS={1000 / total:.2f}")


if __name__ == "__main__":
    main()
