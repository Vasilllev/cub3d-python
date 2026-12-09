"""Entry point for the cub3D lab."""

import sys


def main(args: list[str]) -> int:
    if len(args) != 1:
        print("Usage: python main.py <scene.cub>", file=sys.stderr)
        return 2
    print("Error\nScene loading is not implemented yet", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
