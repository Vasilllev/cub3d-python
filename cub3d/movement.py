"""Frame-rate independent movement in cells and radians."""

from math import atan2, ceil, cos, floor, hypot, sin

from .model import CAMERA_SCALE, Player, Scene

RADIUS = 0.20
MOVE_SPEED = 3.0
TURN_SPEED = 2.2


def rotate(player: Player, angle: float) -> None:
    heading = atan2(player.dir_y, player.dir_x) + angle
    player.dir_x, player.dir_y = cos(heading), sin(heading)
    player.plane_x, player.plane_y = (
        -player.dir_y * CAMERA_SCALE,
        player.dir_x * CAMERA_SCALE,
    )


def can_stand(scene: Scene, x: float, y: float) -> bool:
    return all(
        not scene.blocking(floor(x + dx), floor(y + dy))
        for dx in (-RADIUS, RADIUS)
        for dy in (-RADIUS, RADIUS)
    )


def move(scene: Scene, forward: float, strafe: float, dt: float) -> None:
    if dt <= 0 or (forward == 0 and strafe == 0):
        return
    p = scene.player
    scale = MOVE_SPEED * dt / max(1.0, hypot(forward, strafe))
    dx = (forward * p.dir_x - strafe * p.dir_y) * scale
    dy = (forward * p.dir_y + strafe * p.dir_x) * scale
    steps = max(1, ceil(max(abs(dx), abs(dy)) / RADIUS))
    dx, dy = dx / steps, dy / steps
    for _ in range(steps):
        if dx and can_stand(scene, p.x + dx, p.y):
            p.x += dx
        if dy and can_stand(scene, p.x, p.y + dy):
            p.y += dy
