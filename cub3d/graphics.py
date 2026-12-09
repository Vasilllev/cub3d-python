"""Display adapter. Only this module imports Tk and Pillow."""

from __future__ import annotations

import tkinter as tk
from time import perf_counter, sleep

from PIL import Image, ImageDraw, ImageTk

from .model import CubError, Scene
from .raycast import camera_x, cast_ray, ray_direction, wall_height


class Renderer:
    def __init__(self, scene: Scene, width: int = 960, height: int = 600) -> None:
        if width < 1 or height < 1:
            raise CubError("размер кадра должен быть положительным")
        self.scene = scene
        self.width = width
        self.height = height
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
            color = (85, 104, 101) if hit.side == 0 else (145, 157, 150)
            draw.line(
                (x, max(0, top), x, min(self.height - 1, top + height - 1)), fill=color
            )
        return image


def run(scene: Scene, width: int = 960, height: int = 600) -> None:
    renderer = Renderer(scene, width, height)
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise CubError(f"не удалось открыть окно: {exc}") from exc
    running = True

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
        root.bind("<Escape>", stop)
        last_title = perf_counter()
        frames = 0
        while running:
            frame_start = perf_counter()
            root.update()
            if not running:
                break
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
