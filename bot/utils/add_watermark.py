# bot/utils/add_watermark.py
from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFont, ImageStat


# Кандидаты путей к шрифту: сначала пробуем локальный из проекта, потом системные
FONT_CANDIDATES = [
    Path(__file__).resolve().parent / "fonts" / "arialbd.ttf",          # твой бандл в репо
    Path("/Library/Fonts/Arial Bold.ttf"),                              # macOS
    Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),          # macOS доп путь
    Path("C:/Windows/Fonts/arialbd.ttf"),                               # Windows
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),       # Linux
]


@lru_cache(maxsize=32)
def _load_font(font_size: int) -> ImageFont.ImageFont:
    """Пытаемся найти нормальный жирный шрифт под текущую систему."""
    for p in FONT_CANDIDATES:
        try_path = Path(p)
        if try_path.exists():
            try:
                return ImageFont.truetype(str(try_path), font_size)
            except Exception:
                continue

    # крайний вариант — дефолтный шрифт
    return ImageFont.load_default()


def _measure_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> Tuple[int, int]:
    """Аккуратно меряем размер текста, работая и с новыми, и со старыми версиями Pillow."""
    try:
        bbox = font.getbbox(text)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]
    except Exception:
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            return bbox[2] - bbox[0], bbox[3] - bbox[1]
        except Exception:
            s = getattr(font, "size", 16)
            return max(1, len(text) * s // 2), s


def _is_dark_background(im: Image.Image) -> bool:
    """Оцениваем среднюю яркость, чтобы подобрать цвет надписи."""
    try:
        stat = ImageStat.Stat(im.convert("L"))
        mean_brightness = stat.mean[0]
        return mean_brightness < 128
    except Exception:
        return False


def _apply_watermark(
    image_bytes: bytes,
    text: str = "FLP STONE",
    *,
    angle: float = -30.0,
    opacity: int = 110,      # прозрачность текста
    shadow: int = 80,        # прозрачность тени
    scale: float = 0.09,     # относительный размер шрифта
    min_font: int = 20,
    max_font: int = 120,
    quality: int = 95,
    tile: bool = False,
    tile_step: float = 0.35,
) -> bytes:
    """Накладывает мягкий watermark и возвращает JPEG (bytes)."""
    if not image_bytes or not text.strip():
        return image_bytes

    try:
        im = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    except Exception:
        return image_bytes

    W, H = im.size
    base = min(W, H)

    # подбираем размер шрифта от размеров картинки
    font_px = max(
        min_font,
        min(int(base * max(0.04, min(scale, 0.5))), max_font),
    )
    font = _load_font(font_px)

    # автоцвет под фон (светлый/тёмный)
    dark_bg = _is_dark_background(im)
    text_alpha = max(0, min(opacity, 255))
    shadow_alpha = max(0, min(shadow, 255))

    if dark_bg:
        text_color = (255, 255, 255, text_alpha)
        shadow_color = (0, 0, 0, shadow_alpha)
    else:
        text_color = (0, 0, 0, text_alpha)
        shadow_color = (255, 255, 255, shadow_alpha)

    layer = Image.new("RGBA", im.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(layer)
    tw, th = _measure_text(draw, text, font)

    def draw_mark(x: float, y: float) -> None:
        # тень
        draw.text((x + 1, y + 1), text, font=font, fill=shadow_color)
        # основной текст
        draw.text((x, y), text, font=font, fill=text_color)

    if tile:
        # “заплитка” по всей картинке
        step_x = max(10, int(tw * tile_step))
        step_y = max(10, int(th * tile_step))
        off_x = step_x // 2
        off_y = step_y // 2

        for y in range(-th, H + th, step_y):
            row_shift = off_x if ((y // step_y) % 2) else 0
            for x in range(-tw, W + tw, step_x):
                draw_mark(x + row_shift, y)
    else:
        # одиночный watermark по центру
        cx = (W - tw) / 2
        cy = (H - th) / 2
        draw_mark(cx, cy)

    rotated = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    combined = Image.alpha_composite(im, rotated)

    out = io.BytesIO()
    combined.convert("RGB").save(
        out,
        format="JPEG",
        quality=max(1, min(100, quality)),
        optimize=True,
    )
    return out.getvalue()


def add_watermark(image_bytes: bytes, text: str = "FLP STONE") -> io.BytesIO:
    """
    Внешний интерфейс для бота.
    Остаётся тем же, что и раньше: принимает bytes, отдаёт io.BytesIO.
    """
    result_bytes = _apply_watermark(image_bytes, text=text)
    buf = io.BytesIO(result_bytes)
    buf.seek(0)
    return buf