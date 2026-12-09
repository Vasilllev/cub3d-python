from cub3d.graphics import Renderer
from cub3d.parser import parse_scene


def test_shading_reduces_wall_brightness_only() -> None:
    r = Renderer(parse_scene("maps/simple.cub"), 80, 60)
    original = r.render()
    r.shading = True
    shaded = r.render()
    assert shaded.getpixel((40, 0)) == original.getpixel((40, 0))
    assert all(
        a < b for a, b in zip(shaded.getpixel((40, 30)), original.getpixel((40, 30)))
    )
    r.shading = False
    assert r.render().tobytes() == original.tobytes()
