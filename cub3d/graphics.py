"""Display adapter. Only this module imports Tk and Pillow."""

from __future__ import annotations

import tkinter as tk
from time import perf_counter, sleep

from PIL import Image, ImageDraw, ImageTk

from .doors import toggle_door
from .model import CubError, Scene
from .movement import TURN_SPEED, move, rotate
from .raycast import camera_x, cast_ray, ray_direction, texture_x, wall_height


class Renderer:
    def __init__(self, scene: Scene, width: int = 960, height: int = 600) -> None:
        if width < 1 or height < 1:
            raise CubError("размер кадра должен быть положительным")
        self.scene = scene
        self.width = width
        self.height = height
        self.strips: dict[str, list[Image.Image]] = {}
        for face, path in scene.textures.items():
            try:
                with Image.open(path, formats=["PNG"]) as source:
                    texture = source.convert("RGB")
                self.strips[face] = [
                    texture.crop((x, 0, x + 1, texture.height))
                    for x in range(texture.width)
                ]
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                raise CubError(f"не удалось прочитать PNG {path}: {exc}") from exc
        self.columns = [camera_x(x, width) for x in range(width)]

    def render(self) -> Image.Image:
        s = self.scene
        image = Image.new("RGB", (self.width, self.height), s.ceiling)
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, self.height // 2, self.width - 1, self.height - 1), fill=s.floor)
        for x, cam in enumerate(self.columns):
            rx, ry = ray_direction(s.player, cam)
            hit = cast_ray(s, s.player, rx, ry)
            height = wall_height(self.height, hit.distance)
            top = (self.height - height) // 2
            material = "DO" if s.grid[hit.cell_y][hit.cell_x] == "D" else hit.facing
            strips = self.strips[material]
            strip = strips[texture_x(hit, len(strips))]
            start, end = max(0, top), min(self.height, top + height)
            visible = (
                0.0,
                (start - top) * strip.height / height,
                1.0,
                (end - top) * strip.height / height,
            )
            pixels = strip.resize((1, end - start), Image.Resampling.NEAREST, box=visible)
            image.paste(pixels, (x, start))
        return image


def run(scene: Scene, width: int = 960, height: int = 600) -> None:
    renderer = Renderer(scene, width, height)
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise CubError(f"не удалось открыть окно: {exc}") from exc
    running = True

    keys: set[str] = set()

    def press(event: tk.Event[tk.Misc]) -> None:
        key = event.keysym.lower()
        if key in keys:
            return
        keys.add(key)
        if key == "e":
            toggle_door(scene)

    def release(event: tk.Event[tk.Misc]) -> None:
        keys.discard(event.keysym.lower())

    def clear_keys(event: tk.Event[tk.Misc]) -> None:
        keys.clear()

    def stop(event: tk.Event[tk.Misc] | None = None) -> None:
        nonlocal running
        running = False

    try:
        root.title("cub3D")
        root.resizable(False, False)
        photo = ImageTk.PhotoImage(Image.new("RGB", (width, height)), master=root)
        canvas = tk.Label(root, image=photo, borderwidth=0, highlightthickness=0)
        canvas.pack()
        root.protocol("WM_DELETE_WINDOW", stop)
        root.bind("<KeyPress>", press)
        root.bind("<KeyRelease>", release)
        root.bind("<FocusOut>", clear_keys)
        root.bind("<Escape>", stop)
        canvas.focus_set()
        last_title = perf_counter()
        previous = last_title
        frames = 0
        while running:
            frame_start = perf_counter()
            root.update()
            if not running:
                break
            dt = min(frame_start - previous, 0.1)
            previous = frame_start
            turn = ("right" in keys) - ("left" in keys)
            if turn:
                rotate(scene.player, turn * TURN_SPEED * dt)
            move(scene, ("w" in keys) - ("s" in keys), ("d" in keys) - ("a" in keys), dt)
            photo.paste(renderer.render())
            frames += 1
            if (elapsed := frame_start - last_title) >= 0.5:
                root.title(f"cub3D · {frames / elapsed:.0f} FPS")
                frames = 0
                last_title = frame_start
            sleep(max(0.0, 1 / 120 - (perf_counter() - frame_start)))
    except tk.TclError as exc:
        raise CubError(f"ошибка окна: {exc}") from exc
    finally:
        root.destroy()


def benchmark(
    scene: Scene, width: int, height: int, frames: int, window: bool
) -> tuple[float, float]:
    """Rotate through one full turn, measuring render and total presentation time."""
    from math import tau

    renderer = Renderer(scene, width, height)
    root = tk.Tk() if window else None
    photo: ImageTk.PhotoImage | None = None
    try:
        if root is not None:
            root.title("cub3D · benchmark")
            photo = ImageTk.PhotoImage(Image.new("RGB", (width, height)), master=root)
            tk.Label(root, image=photo, borderwidth=0).pack()
            root.update()
        for _ in range(12):
            image = renderer.render()
            if photo is not None and root is not None:
                photo.paste(image)
                root.update()
        render_time = 0.0
        start = perf_counter()
        for _ in range(frames):
            rotate(scene.player, tau / frames)
            before = perf_counter()
            image = renderer.render()
            render_time += perf_counter() - before
            if photo is not None and root is not None:
                photo.paste(image)
                root.update()
        return 1000 * render_time / frames, 1000 * (perf_counter() - start) / frames
    finally:
        if root is not None:
            root.destroy()
