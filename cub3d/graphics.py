"""Display adapter. Only this module imports Tk and Pillow."""

from __future__ import annotations

import sys
import tkinter as tk
from time import perf_counter, sleep

from PIL import Image, ImageDraw, ImageTk

from .doors import toggle_door
from .model import CubError, Scene
from .movement import TURN_SPEED, move, rotate
from .raycast import camera_x, cast_ray, ray_direction, texture_x, wall_height
from .sprites import project_sprites


class Renderer:
    def __init__(self, scene: Scene, width: int = 960, height: int = 600) -> None:
        if width < 1 or height < 1:
            raise CubError("размер кадра должен быть положительным")
        self.shading = False
        self.shades: dict[tuple[str, int, int], Image.Image] = {}
        self.minimap = False
        self.scene = scene
        self.width = width
        self.height = height
        self.strips: dict[str, list[Image.Image]] = {}
        self.sprite: Image.Image | None = None
        for face, path in scene.textures.items():
            try:
                with Image.open(path, formats=["PNG"]) as source:
                    if face == "SP":
                        self.sprite = source.convert("RGBA")
                        continue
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
        depths = [0.0] * self.width
        for x, cam in enumerate(self.columns):
            rx, ry = ray_direction(s.player, cam)
            hit = cast_ray(s, s.player, rx, ry)
            depths[x] = hit.distance
            height = wall_height(self.height, hit.distance)
            top = (self.height - height) // 2
            material = "DO" if s.grid[hit.cell_y][hit.cell_x] == "D" else hit.facing
            strips = self.strips[material]
            column = texture_x(hit, len(strips))
            strip = strips[column]
            if self.shading:
                light = (0.86 if hit.side == 1 else 1.0) / (1 + 0.12 * hit.distance)
                level = round(31 * light)
                key = (material, column, level)
                if key not in self.shades:
                    table = [i * level // 31 for i in range(256)]
                    self.shades[key] = strip.point(table * 3)
                strip = self.shades[key]
            start, end = max(0, top), min(self.height, top + height)
            visible = (
                0.0,
                (start - top) * strip.height / height,
                1.0,
                (end - top) * strip.height / height,
            )
            pixels = strip.resize((1, end - start), Image.Resampling.NEAREST, box=visible)
            image.paste(pixels, (x, start))
        if self.sprite is not None:
            self.draw_sprites(image, depths, self.sprite)
        if self.minimap:
            self.draw_minimap(image)
        return image

    def draw_minimap(self, image: Image.Image) -> None:
        s = self.scene
        scale = min(
            12.0, self.width * 0.28 / (s.width + 2), self.height * 0.30 / (s.height + 2)
        )
        ox = oy = max(3, round(scale * 1.7))
        draw = ImageDraw.Draw(image)
        pad = max(2, round(scale * 0.6))
        draw.rectangle(
            (ox - pad, oy - pad, ox + s.width * scale + pad, oy + s.height * scale + pad),
            fill=(28, 38, 39),
            outline=(189, 159, 102),
        )
        colors = {
            "1": (108, 127, 121),
            "0": (44, 55, 55),
            "D": (229, 161, 74),
            "d": (123, 97, 62),
        }
        for y, row in enumerate(s.grid):
            for x, tile in enumerate(row):
                if tile in colors:
                    draw.rectangle(
                        (
                            ox + x * scale,
                            oy + y * scale,
                            ox + (x + 1) * scale,
                            oy + (y + 1) * scale,
                        ),
                        fill=colors[tile],
                    )
        p = s.player
        px, py = ox + p.x * scale, oy + p.y * scale
        for edge in (-1.0, 1.0):
            dx, dy = ray_direction(p, edge)
            extent = min(3.0, cast_ray(s, p, dx, dy).distance) * scale
            draw.line((px, py, px + dx * extent, py + dy * extent), fill=(249, 215, 146))
        radius = max(1.0, scale * 0.27)
        draw.ellipse(
            (px - radius, py - radius, px + radius, py + radius), fill=(255, 225, 164)
        )

    def draw_sprites(
        self, image: Image.Image, depths: list[float], sprite: Image.Image
    ) -> None:
        for depth, left, top, size in project_sprites(self.scene, self.width, self.height):
            y0, y1 = max(0, top), min(self.height, top + size)
            x, end = max(0, left), min(self.width, left + size)
            while x < end:
                if depths[x] <= depth:
                    x += 1
                    continue
                start = x
                while x < end and depth < depths[x]:
                    x += 1
                box = (
                    (start - left) * sprite.width / size,
                    (y0 - top) * sprite.height / size,
                    (x - left) * sprite.width / size,
                    (y1 - top) * sprite.height / size,
                )
                patch = sprite.resize(
                    (x - start, y1 - y0), Image.Resampling.NEAREST, box=box
                )
                image.paste(patch, (start, y0), patch)


def run(scene: Scene, width: int = 960, height: int = 600) -> None:
    renderer = Renderer(scene, width, height)
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise CubError(f"не удалось открыть окно: {exc}") from exc
    running = True

    keys: set[str] = set()
    captured = False

    def capture(event: tk.Event[tk.Misc]) -> None:
        nonlocal captured
        canvas.focus_set()
        canvas.grab_set()
        canvas.configure(cursor="none")
        canvas.event_generate("<Motion>", warp=True, x=width // 2, y=height // 2)
        captured = True

    def release_mouse() -> None:
        nonlocal captured
        if captured:
            captured = False
            canvas.grab_release()
            canvas.configure(cursor="")

    def key_name(event: tk.Event[tk.Misc]) -> str:
        # Windows virtual-key codes preserve WASD and action keys on a Russian layout.
        if sys.platform == "win32" and event.keycode in (65, 68, 69, 70, 77, 83, 87):
            return chr(event.keycode).lower()
        return event.keysym.lower()

    def press(event: tk.Event[tk.Misc]) -> None:
        key = key_name(event)
        if key == "tab":
            release_mouse()
        if key in keys:
            return
        keys.add(key)
        if key == "f":
            renderer.shading = not renderer.shading
        if key == "m":
            renderer.minimap = not renderer.minimap
        if key == "e":
            toggle_door(scene)

    def release(event: tk.Event[tk.Misc]) -> None:
        keys.discard(key_name(event))

    def clear_keys(event: tk.Event[tk.Misc]) -> None:
        keys.clear()
        release_mouse()

    def stop(event: tk.Event[tk.Misc] | None = None) -> None:
        nonlocal running
        running = False

    try:
        root.title("cub3D")
        root.resizable(False, False)
        photo = ImageTk.PhotoImage(Image.new("RGB", (width, height)), master=root)
        canvas = tk.Label(root, image=photo, borderwidth=0, highlightthickness=0)
        canvas.pack()
        canvas.bind("<Button-1>", capture)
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
            if captured:
                dx = canvas.winfo_pointerx() - canvas.winfo_rootx() - width // 2
                dy = canvas.winfo_pointery() - canvas.winfo_rooty() - height // 2
                if dx or dy:
                    rotate(scene.player, dx * 0.003)
                    canvas.event_generate(
                        "<Motion>", warp=True, x=width // 2, y=height // 2
                    )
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
