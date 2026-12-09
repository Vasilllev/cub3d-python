"""Operate the nearest visible door within arm's reach."""

from .model import Scene
from .movement import RADIUS
from .raycast import cast_ray


def toggle_door(scene: Scene) -> bool:
    p = scene.player
    hit = cast_ray(scene, p, p.dir_x, p.dir_y, include_open=True)
    x, y = hit.cell_x, hit.cell_y
    tile = scene.tile(x, y)
    if hit.distance > 1.6 or tile not in ("D", "d"):
        return False
    if (
        tile == "d"
        and x - RADIUS < p.x < x + 1 + RADIUS
        and y - RADIUS < p.y < y + 1 + RADIUS
    ):
        return False
    row = scene.grid[y]
    changed = row[:x] + ("d" if tile == "D" else "D") + row[x + 1 :]
    scene.grid = scene.grid[:y] + (changed,) + scene.grid[y + 1 :]
    return True
