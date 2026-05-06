#!/usr/bin/env python3
"""PNG-карточки для Instagram, соотношение сторон 6:19 (ширина × высота)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


W, H = 612, 1938  # 6×102 / 19×102 — точное 6:19
OUT = Path(__file__).resolve().parent / "posts-619"


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def interpolate(a, b, t):
    return tuple(int(ai + (bi - ai) * t) for ai, bi in zip(a, b))


def load_font(px, bold=True):
    bold_paths = (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
    )
    reg_paths = (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
    )
    for path in (bold_paths if bold else reg_paths):
        p = Path(path)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), px)
            except OSError:
                pass
    return ImageFont.load_default()


def wrap_to_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int) -> list[str]:
    tokens = text.replace("\u2019", "'").split()
    if not tokens:
        return []
    lines: list[str] = []
    line = ""
    for tok in tokens:
        trial = (line + " " + tok).strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        w = bbox[2] - bbox[0]
        if w <= max_w:
            line = trial
            continue
        if line:
            lines.append(line)
        single = tok
        bbox_one = draw.textbbox((0, 0), single, font=font)
        if bbox_one[2] - bbox_one[0] > max_w and len(single) > 12:
            # редкий случай очень длинного слова
            chunks = []
            while single:
                take = len(single)
                while take > 1:
                    bb = draw.textbbox((0, 0), single[:take], font=font)
                    if bb[2] - bb[0] <= max_w:
                        break
                    take -= 1
                chunks.append(single[:take])
                single = single[take:]
            lines.extend(chunks)
            line = ""
        else:
            line = single
    if line:
        lines.append(line)
    return lines


def fit_title(draw: ImageDraw.ImageDraw, text: str, max_w: int) -> tuple[list[str], ImageFont.ImageFont]:
    gap = 12
    for px in range(52, 28, -2):
        font = load_font(px, bold=True)
        lines = wrap_to_width(draw, text, font, max_w)
        if not lines:
            continue
        heights = []
        for ln in lines:
            bbox = draw.textbbox((0, 0), ln, font=font)
            heights.append(bbox[3] - bbox[1])
        block = sum(heights) + gap * max(0, len(lines) - 1)
        if block <= H * 0.5:
            return lines, font
    font = load_font(28, bold=True)
    return wrap_to_width(draw, text, font, max_w), font


def draw_card(bg_top, bg_bottom, title: str, filename: Path):
    im = Image.new("RGB", (W, H), bg_top)
    px = im.load()

    top = tuple(bg_top)
    bot = tuple(bg_bottom)

    def color_at_row(y):
        if y < H * 0.55:
            t = y / max(1.0, H * 0.55)
            return interpolate(top, tuple(int(ci * 0.82 + ti * 0.18) for ci, ti in zip(bot, top)), t**1.05)
        t = clamp((y - H * 0.55) / max(1.0, H * 0.45), 0, 1)
        return interpolate(
            tuple(int(ti * 0.55 + bi * 0.45) for ti, bi in zip(top, bot)), bot, t**0.9
        )

    for y in range(H):
        c = color_at_row(y)
        for x in range(W):
            px[x, y] = c

    draw = ImageDraw.Draw(im, "RGBA")
    max_w = W - 48
    lines, font_title = fit_title(draw, title, max_w)
    row_gap = 12
    heights = [
        draw.textbbox((0, 0), ln, font=font_title)[3] - draw.textbbox((0, 0), ln, font=font_title)[1]
        for ln in lines
    ]
    block_h = sum(heights) + row_gap * max(0, len(lines) - 1)
    y0 = H * 0.39 - block_h / 2
    y_cursor = y0

    for ln, th in zip(lines, heights):
        bbox = draw.textbbox((0, 0), ln, font=font_title)
        tw = bbox[2] - bbox[0]
        tx = (W - tw) / 2
        ty = y_cursor
        for ox, oy in ((-2, -1), (-1, -2), (1, 2), (2, 1), (-1, 2), (2, -1)):
            draw.text((tx + ox, ty + oy), ln, fill=(0, 0, 0, 45), font=font_title)
        draw.text((tx, ty), ln, fill=(255, 255, 255, 255), font=font_title)
        y_cursor += th + row_gap

    font_k = load_font(21, bold=False)
    kicker = "osteo_vibe · Москва"
    kb = draw.textbbox((0, 0), kicker, font=font_k)
    kw = kb[2] - kb[0]
    ky = int(H - 138)
    draw.text(((W - kw) / 2, ky), kicker, fill=(255, 255, 255, 188), font=font_k)

    im.save(filename, format="PNG", optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = [
        ("Не лень. Перегруз.", (240, 244, 241), (47, 92, 78), "tp01-burnout.png"),
        ("Вечером спина каменная? Это сигнал.", (247, 250, 248), (40, 70, 60), "tp02-spine.png"),
        (
            "Голова ноет с понедельника до пятницы — это не норма.",
            (230, 240, 234),
            (45, 88, 72),
            "tp03-head.png",
        ),
        (
            "Держишь всё сама — платит не характер, а тело.",
            (242, 248, 244),
            (53, 95, 80),
            "tp04-hold-all.png",
        ),
        (
            "Массаж на день-два. Напряжение снова. Ищи причину.",
            (235, 242, 236),
            (47, 85, 70),
            "tp05-massage.png",
        ),
    ]

    for title, c1, c2, fn in cards:
        path = OUT / fn
        draw_card(c1, c2, title, path)
        print("wrote", path)


if __name__ == "__main__":
    main()
