"""Geometry and data shared by the parser, renderer and controls."""

from dataclasses import dataclass
from math import radians, tan
from pathlib import Path

Color = tuple[int, int, int]
CAMERA_SCALE = tan(radians(66) / 2)
DIRECTIONS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


class CubError(Exception):
    """Expected scene or engine error."""


class SceneFormatError(CubError):
    """Invalid .cub document."""


@dataclass(slots=True)
class Player:
    x: float
    y: float
    dir_x: float
    dir_y: float
    plane_x: float
    plane_y: float

    @classmethod
    def at(cls, col: int, row: int, facing: str) -> "Player":
        dx, dy = DIRECTIONS[facing]
        return cls(col + 0.5, row + 0.5, dx, dy, -dy * CAMERA_SCALE, dx * CAMERA_SCALE)


@dataclass(slots=True)
class Scene:
    grid: tuple[str, ...]
    textures: dict[str, Path]
    floor: Color
    ceiling: Color
    player: Player
    sprites: tuple[tuple[float, float], ...] = ()

    @property
    def width(self) -> int:
        return len(self.grid[0])

    @property
    def height(self) -> int:
        return len(self.grid)

    def tile(self, x: int, y: int) -> str:
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.grid[y][x]
        return " "

    def blocking(self, x: int, y: int) -> bool:
        return self.tile(x, y) not in {"0", "d"}
