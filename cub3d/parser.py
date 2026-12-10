"""Read the header and validate the padded map before creating a scene."""

from pathlib import Path

from .model import DIRECTIONS, Color, Player, Scene, SceneFormatError

WALLS = {"NO", "SO", "WE", "EA"}
REQUIRED = WALLS | {"F", "C"}


def parse_color(value: str) -> Color:
    fields = [part.strip() for part in value.split(",")]
    if len(fields) != 3 or any(not s.isascii() or not s.isdecimal() for s in fields):
        raise SceneFormatError("цвет должен содержать три целых числа 0–255")
    digits = [s.lstrip("0") or "0" for s in fields]
    if any(len(s) > 3 for s in digits):
        raise SceneFormatError("компонент цвета вне диапазона 0–255")
    r, g, b = map(int, digits)
    if max(r, g, b) > 255:
        raise SceneFormatError("компонент цвета вне диапазона 0–255")
    return r, g, b


def texture_path(value: str, folder: Path) -> Path:
    path = Path(value)
    if path.suffix.lower() != ".png":
        raise SceneFormatError("текстура должна иметь расширение .png")
    for candidate in (path, folder / path):
        if candidate.is_file():
            return candidate.resolve()
    raise SceneFormatError(f"текстура не найдена: {value}")


def parse_grid(
    lines: list[str], first: int, elements: set[str]
) -> tuple[tuple[str, ...], Player]:
    while lines and not lines[-1].strip(" "):
        lines.pop()
    if not lines:
        raise SceneFormatError("отсутствует карта")
    width = max(map(len, lines))
    rows: list[str] = []
    player: Player | None = None
    for y, line in enumerate(lines):
        if not line.strip(" "):
            raise SceneFormatError(f"строка {first + y}: пустая строка внутри карты")
        row = list(line.ljust(width))
        for x, tile in enumerate(row):
            where = f"строка {first + y}, колонка {x + 1}"
            if tile in DIRECTIONS:
                if player is not None:
                    raise SceneFormatError(f"{where}: игрок задан повторно")
                player = Player.at(x, y, tile)
                row[x] = "0"
            elif tile == "D" and "DO" not in elements:
                raise SceneFormatError(f"{where}: дверь D требует элемента DO")
            elif tile == "X" and "SP" not in elements:
                raise SceneFormatError(f"{where}: спрайт X требует элемента SP")
            elif tile not in "01DX ":
                raise SceneFormatError(f"{where}: недопустимый символ {tile!r} в карте")
        rows.append("".join(row))
    if player is None:
        raise SceneFormatError("карта не содержит игрока")
    for y, row_text in enumerate(rows):
        for x, tile in enumerate(row_text):
            if tile not in "0DX":
                continue
            if (
                x == 0
                or y == 0
                or x == width - 1
                or y == len(rows) - 1
                or any(" " in row[x - 1 : x + 2] for row in rows[y - 1 : y + 2])
            ):
                raise SceneFormatError(
                    f"строка {first + y}, колонка {x + 1}: карта не замкнута"
                )
    return tuple(rows), player


def parse_scene(filename: str | Path) -> Scene:
    path = Path(filename)
    if path.suffix != ".cub":
        raise SceneFormatError("ожидается файл с расширением .cub")
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeError as exc:
        raise SceneFormatError("файл сцены должен быть в UTF-8") from exc
    seen: set[str] = set()
    colors: dict[str, Color] = {}
    textures: dict[str, Path] = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        key, _, value = line.strip().partition(" ")
        if key not in REQUIRED | {"DO", "SP"}:
            if REQUIRED <= seen:
                grid, player = parse_grid(lines[number - 1 :], number, seen)
                sprites = tuple(
                    (x + 0.5, y + 0.5)
                    for y, row in enumerate(grid)
                    for x, tile in enumerate(row)
                    if tile == "X"
                )
                floor_grid = tuple(row.replace("X", "0") for row in grid)
                return Scene(
                    floor_grid, textures, colors["F"], colors["C"], player, sprites
                )
            missing = ", ".join(sorted(REQUIRED - seen))
            raise SceneFormatError(
                f"строка {number}: неизвестная строка или пропущены элементы {missing}"
            )
        if key in seen:
            raise SceneFormatError(f"строка {number}: повторный элемент {key}")
        seen.add(key)
        try:
            if key in WALLS | {"DO", "SP"}:
                textures[key] = texture_path(value.strip(), path.parent)
            else:
                colors[key] = parse_color(value)
        except SceneFormatError as exc:
            raise SceneFormatError(f"строка {number}: {exc}") from exc
    if missing_keys := (REQUIRED - seen):
        raise SceneFormatError(f"отсутствуют элементы: {', '.join(sorted(missing_keys))}")
    raise SceneFormatError("отсутствует карта")
