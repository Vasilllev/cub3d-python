from cub3d.graphics import Renderer
from cub3d.model import Player, Scene


def test_wall_extent_and_background() -> None:
    s = Scene(
        ("111111", "100001", "100001", "100001", "111111"),
        {},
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
