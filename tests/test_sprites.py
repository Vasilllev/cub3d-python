from pathlib import Path

import pytest

from cub3d.doors import toggle_door
from cub3d.graphics import Renderer
from cub3d.model import SceneFormatError
from cub3d.parser import parse_scene
from cub3d.sprites import project_sprites


def test_sprite_depth_and_transparency() -> None:
    s = parse_scene("maps/bonus.cub")
    assert s.tile(8, 2) == "0"
    r = Renderer(s, 160, 100)
    assert r.sprite is not None and r.sprite.getpixel((0, 0)) == (0, 0, 0, 0)
    s.sprites = ((8.5, 2.5),)
    blocked = r.render().tobytes()
    s.sprites = ()
    assert r.render().tobytes() == blocked
    assert toggle_door(s)
    empty = r.render()
    s.sprites = ((8.5, 2.5), (9.5, 2.5), (1.5, 2.5))
    assert [p.depth for p in project_sprites(s, 160, 100)] == [6, 5]
    shown = r.render()
    assert shown.getpixel((80, 50)) != empty.getpixel((80, 50))
    assert shown.getpixel((70, 40)) == empty.getpixel((70, 40))


def test_sprite_requires_texture(tmp_path: Path) -> None:
    path = tmp_path / "test.cub"
    path.write_text(
        Path("maps/bonus.cub").read_text().replace("SP textures/beacon.png", "")
    )
    with pytest.raises(SceneFormatError, match="требует элемента SP"):
        parse_scene(path)
