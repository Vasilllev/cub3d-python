"""Camera rays and grid traversal. Y increases towards the south."""

from math import floor, inf, isfinite
from typing import NamedTuple

from .model import CubError, Player, Scene


class Hit(NamedTuple):
    distance: float
    side: int
    facing: str
    wall_x: float
    cell_x: int
    cell_y: int


def camera_x(column: int, width: int) -> float:
    return 2 * column / width - 1


def ray_direction(player: Player, cam_x: float) -> tuple[float, float]:
    return player.dir_x + player.plane_x * cam_x, player.dir_y + player.plane_y * cam_x


def wall_facing(side: int, ray_x: float, ray_y: float) -> str:
    if side == 0:
        return "EA" if ray_x > 0 else "WE"
    return "SO" if ray_y > 0 else "NO"


def cast_ray(
    scene: Scene, player: Player, ray_x: float, ray_y: float, *, include_open: bool = False
) -> Hit:
    if not (isfinite(ray_x) and isfinite(ray_y)) or (ray_x == 0 and ray_y == 0):
        raise CubError("направление луча должно быть конечным и ненулевым")
    x, y = floor(player.x), floor(player.y)
    dx = abs(1 / ray_x) if ray_x else inf
    dy = abs(1 / ray_y) if ray_y else inf
    sx, sy = (-1 if ray_x < 0 else 1), (-1 if ray_y < 0 else 1)
    next_x = (player.x - x if sx < 0 else x + 1 - player.x) * dx
    next_y = (player.y - y if sy < 0 else y + 1 - player.y) * dy
    grid, w, h = scene.grid, scene.width, scene.height
    for _ in range(2 * (w + h)):
        if next_x < next_y:
            dist = next_x
            next_x += dx
            x += sx
            side = 0
        else:
            dist = next_y
            next_y += dy
            y += sy
            side = 1
        if not (0 <= x < w and 0 <= y < h) or grid[y][x] == " ":
            raise CubError("луч вышел за пределы замкнутой карты")
        if grid[y][x] in "1D" or (include_open and grid[y][x] == "d"):
            along = player.y + dist * ray_y if side == 0 else player.x + dist * ray_x
            return Hit(
                dist, side, wall_facing(side, ray_x, ray_y), along - floor(along), x, y
            )
    raise CubError("превышено предельное число шагов DDA")


def wall_height(screen_height: int, distance: float) -> int:
    return max(1, int(screen_height / max(distance, 1e-8)))


def texture_x(hit: Hit, width: int) -> int:
    index = min(width - 1, int(hit.wall_x * width))
    return width - 1 - index if hit.facing in {"SO", "WE"} else index
