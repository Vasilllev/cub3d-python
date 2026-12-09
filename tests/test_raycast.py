import pytest

from cub3d.model import CubError, Player, Scene
from cub3d.raycast import camera_x, cast_ray, ray_direction, texture_x, wall_height


@pytest.fixture
def room() -> Scene:
    return Scene(
        ("11111", "10001", "10001", "10001", "11111"),
        {},
        (1, 2, 3),
        (4, 5, 6),
        Player.at(2, 2, "E"),
    )


@pytest.mark.parametrize(
    ("rx", "ry", "side", "face"),
    [(1, 0, 0, "EA"), (-1, 0, 0, "WE"), (0, 1, 1, "SO"), (0, -1, 1, "NO")],
)
def test_axes(room: Scene, rx: int, ry: int, side: int, face: str) -> None:
    hit = cast_ray(room, room.player, rx, ry)
    assert (hit.distance, hit.side, hit.facing, hit.wall_x) == (1.5, side, face, 0.5)
    assert texture_x(hit, 64) == (31 if face in ("WE", "SO") else 32)


def test_diagonal_distance(room: Scene) -> None:
    hit = cast_ray(room, room.player, 1, -0.25)
    assert hit.distance == 1.5 and hit.wall_x == 0.125


def test_flat_wall(room: Scene) -> None:
    for x in range(61):
        dx, dy = ray_direction(room.player, camera_x(x, 61))
        assert cast_ray(room, room.player, dx, dy).distance == 1.5
    assert wall_height(600, 2) == 300 and wall_height(600, 0.5) == 1200


def test_guard(room: Scene) -> None:
    with pytest.raises(CubError):
        cast_ray(room, room.player, 0, 0)
    room.grid = ("00000",) * 5
    with pytest.raises(CubError):
        cast_ray(room, room.player, 1, 0)
