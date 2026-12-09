from pathlib import Path

import pytest

from cub3d.graphics import Renderer
from cub3d.model import Player, Scene
from cub3d.parser import parse_scene
from main import main


def test_wall_extent_and_background() -> None:
    s = Scene(
        ("111111", "100001", "100001", "100001", "111111"),
        parse_scene("maps/simple.cub").textures,
        (1, 2, 3),
        (4, 5, 6),
        Player.at(1, 2, "E"),
    )
    image = Renderer(s, 80, 70).render()
    # East wall at x=5, depth 3.5: 70 / 3.5 = 20 pixels.
    assert image.getpixel((40, 24)) == s.ceiling
    assert image.getpixel((40, 25)) != s.ceiling
    assert image.getpixel((40, 44)) != s.floor
    assert image.getpixel((40, 45)) == s.floor


def test_corrupt_png_reports_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "bad.png"
    path.write_bytes(b"not an image")
    scene = tmp_path / "bad.cub"
    scene.write_text(
        Path("maps/simple.cub").read_text().replace("textures/east.png", path.as_posix())
    )
    assert main([str(scene)]) == 1
    assert "Error\nне удалось прочитать PNG" in capsys.readouterr().err


def test_close_wall_uses_middle_rows() -> None:
    s = parse_scene("maps/simple.cub")
    s.player = Player.at(1, 1, "N")
    r = Renderer(s, 8, 64)
    img = r.render()
    # Full wall height 128, top -32. First visible texel is row 16.
    strip = r.strips["NO"][32]
    assert img.getpixel((4, 0)) == strip.getpixel((0, 16))
    assert img.getpixel((4, 63)) == strip.getpixel((0, 47))
