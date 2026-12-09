from cub3d.graphics import Renderer
from cub3d.parser import parse_scene


def test_minimap_is_confined_to_corner() -> None:
    r = Renderer(parse_scene("maps/bonus.cub"), 320, 200)
    normal = r.render()
    r.minimap = True
    marked = r.render()
    assert marked.crop((0, 0, 105, 75)).tobytes() != normal.crop((0, 0, 105, 75)).tobytes()
    assert (
        marked.crop((110, 0, 320, 200)).tobytes()
        == normal.crop((110, 0, 320, 200)).tobytes()
    )
