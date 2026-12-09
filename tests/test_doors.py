from pathlib import Path

import pytest

from cub3d.doors import toggle_door
from cub3d.model import SceneFormatError
from cub3d.parser import parse_scene
from cub3d.raycast import cast_ray


def test_open_close_and_clearance() -> None:
    s = parse_scene("maps/bonus.cub")
    assert s.blocking(5, 2)
    assert toggle_door(s) and not s.blocking(5, 2)
    assert cast_ray(s, s.player, 1, 0).cell_x == 12
    s.player.x = 4.9
    assert not toggle_door(s)
    s.player.x = 5.5
    assert not toggle_door(s)
    s.player.x = 4.5
    assert toggle_door(s) and s.blocking(5, 2)


def test_door_requires_header(tmp_path: Path) -> None:
    path = tmp_path / "test.cub"
    data = Path("maps/bonus.cub").read_text()
    path.write_text(data.replace("DO textures/door.png", ""))
    with pytest.raises(SceneFormatError, match="требует элемента DO"):
        parse_scene(path)
