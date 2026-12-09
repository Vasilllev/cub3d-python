import math

import pytest

from cub3d.model import CAMERA_SCALE, DIRECTIONS, Player, Scene
from cub3d.movement import move, rotate


@pytest.mark.parametrize("facing", list(DIRECTIONS))
def test_camera(facing: str) -> None:
    p = Player.at(1, 1, facing)
    assert (p.dir_x, p.dir_y) == DIRECTIONS[facing]
    assert p.dir_x * p.plane_x + p.dir_y * p.plane_y == 0
    assert math.hypot(p.plane_x, p.plane_y) == pytest.approx(CAMERA_SCALE)
    rotate(p, math.pi / 2)
    dx, dy = DIRECTIONS[facing]
    assert (p.dir_x, p.dir_y) == pytest.approx((-dy, dx))
    rotate(p, math.pi * 1.5)
    assert (p.dir_x, p.dir_y) == pytest.approx((dx, dy))


def room() -> Scene:
    return Scene(
        ("111111", "100001", "100001", "100001", "100001", "111111"),
        {},
        (1, 1, 1),
        (2, 2, 2),
        Player.at(2, 2, "E"),
    )


def test_frame_rate_and_strafe() -> None:
    for rate in (30, 144):
        s = room()
        for _ in range(rate):
            move(s, 1, 0, 0.5 / rate)
        assert s.player.x == pytest.approx(4)
        move(s, 0, 1, 0.25)
        assert s.player.y == pytest.approx(3.25)


def test_slide_and_no_tunneling() -> None:
    s = room()
    s.player.x = 4.79
    move(s, 1, 1, 0.3)
    assert s.player.x == 4.79 and s.player.y > 3
    move(s, 1, 0, 5)
    assert s.player.x < 4.81
