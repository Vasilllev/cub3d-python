from pathlib import Path

import pytest

from cub3d.model import SceneFormatError
from cub3d.parser import parse_color, parse_scene
from main import main


def test_simple_scene() -> None:
    s = parse_scene("maps/simple.cub")
    assert (s.width, s.height) == (10, 8)
    assert (s.player.x, s.player.y, s.player.dir_x, s.player.dir_y) == (4.5, 3.5, 0, -1)
    assert s.tile(4, 3) == "0"
    assert (s.floor, s.ceiling) == ((60, 60, 70), (150, 190, 230))
    assert {k: p.name for k, p in s.textures.items()} == {
        "NO": "north.png",
        "SO": "south.png",
        "WE": "west.png",
        "EA": "east.png",
    }


def test_irregular() -> None:
    assert parse_scene("maps/irregular.cub").grid[-1] == "11111   "


def test_reordered_local_paths(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    texture = tmp_path / "local.png"
    texture.write_bytes(Path("textures/east.png").read_bytes())
    cwd = tmp_path / "other"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    path = tmp_path / "local.cub"
    path.write_text(
        "C 0,1,2\n\nWE local.png\nEA local.png\nF 3, 4, 5\nSO local.png\nNO local.png\n111\n1S1\n111\n\n"
    )
    assert parse_scene(path).textures["EA"] == texture
    (cwd / "local.png").write_bytes(texture.read_bytes())
    assert parse_scene(path).textures["EA"] == cwd / "local.png"


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("open_edge", "строка 10, колонка 5: карта не замкнута"),
        ("open_space", "карта не замкнута"),
        ("diagonal", "строка 10, колонка 3: карта не замкнута"),
        ("double_player", "строка 10, колонка 4: игрок задан повторно"),
        ("no_player", "карта не содержит игрока"),
        ("invalid_tile", "строка 10, колонка 4: недопустимый символ '2'"),
        ("empty_line", "строка 11: пустая строка внутри карты"),
        ("bad_color", "строка 6: компонент цвета"),
        ("missing_texture", "строка 1: текстура не найдена"),
        ("duplicate_header", "строка 7: повторный элемент F"),
        ("missing_header", "пропущены элементы EA"),
    ],
)
def test_bad_files(name: str, message: str, capsys: pytest.CaptureFixture[str]) -> None:
    path = Path(f"maps/bad/{name}.cub")
    with pytest.raises(SceneFormatError, match=message):
        parse_scene(path)
    assert main([str(path)]) == 1
    assert capsys.readouterr().err.startswith("Error\n")


@pytest.mark.parametrize(
    ("text", "rgb"), [("0,0,0", (0, 0, 0)), (" 255, 7, 003 ", (255, 7, 3))]
)
def test_color(text: str, rgb: tuple[int, int, int]) -> None:
    assert parse_color(text) == rgb


@pytest.mark.parametrize(
    "text", ["256,0,0", "1,-1,0", "0,0", "1,0,0,1", "x,1,0", "0,,2", "1.5,2,3"]
)
def test_invalid_color(text: str) -> None:
    with pytest.raises(SceneFormatError):
        parse_color(text)


def test_cli_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == main(["a", "b"]) == 2
    assert "Usage:" in capsys.readouterr().err
    with pytest.raises(OSError):
        parse_scene(tmp_path / "absent.cub")
    assert main([str(tmp_path / "absent.cub")]) == 1
    assert capsys.readouterr().err.startswith("Error\n")
