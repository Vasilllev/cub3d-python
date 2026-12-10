"""Project sprite centres into camera space and sort them by depth."""

from typing import NamedTuple

from .model import Scene


class Projection(NamedTuple):
    depth: float
    left: int
    top: int
    size: int


def project_sprites(scene: Scene, width: int, height: int) -> list[Projection]:
    p = scene.player
    det = p.plane_x * p.dir_y - p.dir_x * p.plane_y
    result = []
    for x, y in scene.sprites:
        sx, sy = x - p.x, y - p.y
        depth = (-p.plane_y * sx + p.plane_x * sy) / det
        if depth <= 1e-6:
            continue
        tx = (p.dir_y * sx - p.dir_x * sy) / det
        size = max(1, int(height / depth))
        left = int(width / 2 * (1 + tx / depth) - size / 2)
        if left + size > 0 and left < width:
            result.append(Projection(depth, left, (height - size) // 2, size))
    return sorted(result, reverse=True)
