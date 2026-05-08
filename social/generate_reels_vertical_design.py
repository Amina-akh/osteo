#!/usr/bin/env python3
"""10 уникальных Reels-карточек 1080×1920: чистая графика, glassmorphism, без фото-фона.

Каждый кадр: триггер (2–4 строки с ручными переносами) + блок пользы + микро-элемент (*акцент* → красный).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent / "reels-vertical-design"

ACCENT_RED = (118, 32, 42)
TEXT_GRAPHITE = (52, 48, 45)
TEXT_SOFT = (88, 82, 78)
BG_TOP = (252, 249, 244)
BG_MID = (245, 238, 229)
BG_BOT = (234, 226, 216)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def lerp_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp(t, 0, 1)
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def try_font(paths: tuple[str, ...], size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    for p in paths:
        path = Path(p)
        if not path.exists():
            continue
        try:
            return ImageFont.truetype(str(path), size, index=index)
        except OSError:
            continue
    return ImageFont.load_default()


def font_head(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    idx = 1 if bold else 0
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Charter.ttc",
            "/Library/Fonts/Charter.ttc",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
        ),
        size,
        index=idx,
    )


def font_sub(size: int) -> ImageFont.FreeTypeFont:
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Avenir Next.ttc",
            "/System/Library/Fonts/Supplemental/Helvetica.ttc",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ),
        size,
        index=0,
    )


def font_footer(size: int) -> ImageFont.FreeTypeFont:
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Avenir Next.ttc",
            "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        ),
        size,
        index=0,
    )


def parse_marked(s: str) -> list[tuple[str, bool]]:
    parts: list[tuple[str, bool]] = []
    cur = ""
    accent = False
    for ch in s:
        if ch == "*":
            if cur:
                parts.append((cur, accent))
                cur = ""
            accent = not accent
            continue
        cur += ch
    if cur:
        parts.append((cur, accent))
    return [(p, a) for p, a in parts if p]


def segments_from_marked(s: str) -> list[tuple[str, bool]]:
    return parse_marked(s.replace("\u2019", "'"))


def gradient_base() -> Image.Image:
    im = Image.new("RGB", (W, H), BG_MID)
    px = im.load()
    for y in range(H):
        t = y / max(1, H - 1)
        if t < 0.5:
            c = lerp_rgb(BG_TOP, BG_MID, (t / 0.5) ** 0.9)
        else:
            c = lerp_rgb(BG_MID, BG_BOT, ((t - 0.5) / 0.5) ** 1.05)
        for x in range(W):
            px[x, y] = c
    return im


def organic_blobs(
    base: Image.Image,
    spec: tuple[tuple[int, int, int, int, tuple[int, int, int, int]], ...],
) -> Image.Image:
    im = base.convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x0, y0, x1, y1, fill in spec:
        d.ellipse((x0, y0, x1, y1), fill=fill)
    layer = layer.filter(ImageFilter.GaussianBlur(80))
    return Image.alpha_composite(im, layer)


def subtle_noise(im: Image.Image, amount: int = 2200) -> None:
    px = im.load()
    for _ in range(amount):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        pix = px[x, y]
        r, g, b = pix[0], pix[1], pix[2]
        a = pix[3] if len(pix) == 4 else 255
        n = random.randint(-4, 4)
        px[x, y] = (int(clamp(r + n, 0, 255)), int(clamp(g + n, 0, 255)), int(clamp(b + n, 0, 255)), a)


def apply_glass_panel(im: Image.Image, rect: tuple[int, int, int, int], radius: int) -> Image.Image:
    x0, y0, x1, y1 = rect
    blur_r = 28
    pad = blur_r * 2
    cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
    cx1, cy1 = min(W, x1 + pad), min(H, y1 + pad)
    base = im.convert("RGBA")
    blurred = base.crop((cx0, cy0, cx1, cy1)).filter(ImageFilter.GaussianBlur(blur_r))
    blur_full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    blur_full.paste(blurred, (cx0, cy0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=255)
    frosted = Image.composite(blur_full, base, mask)
    gloss = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).rounded_rectangle(
        (x0, y0, x1, y1),
        radius=radius,
        fill=(255, 253, 250, 102),
        outline=(255, 255, 255, 215),
        width=2,
    )
    return Image.alpha_composite(frosted, gloss)


def vignette_mask_fullsize() -> Image.Image:
    s = 256
    m = Image.new("L", (s, s), 0)
    px = m.load()
    c = (s - 1) / 2
    r_max = math.hypot(c, c)
    for yy in range(s):
        for xx in range(s):
            d = math.hypot(xx - c, yy - c) / r_max
            t = clamp((d - 0.32) / 0.68, 0, 1)
            px[xx, yy] = int(52 * t**1.85)
    return m.resize((W, H), Image.Resampling.BILINEAR)


_VIGNETTE_MASK: Image.Image | None = None


def get_vignette_mask() -> Image.Image:
    global _VIGNETTE_MASK
    if _VIGNETTE_MASK is None:
        _VIGNETTE_MASK = vignette_mask_fullsize()
    return _VIGNETTE_MASK


def apply_vignette(im: Image.Image, mask: Image.Image) -> Image.Image:
    overlay = Image.new("RGBA", (W, H), (24, 22, 20, 0))
    overlay.putalpha(mask)
    return Image.alpha_composite(im.convert("RGBA"), overlay)


def draw_segments_line(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    segments: list[tuple[str, bool]],
    font: ImageFont.ImageFont,
    fill_base: tuple[int, int, int],
    fill_accent: tuple[int, int, int],
) -> tuple[float, float]:
    """Возвращает (ширину строки, высоту с учётом descender)."""
    sp_w = draw.textbbox((0, 0), " ", font=font)[2] - draw.textbbox((0, 0), " ", font=font)[0]
    cx = x
    line_h = 0.0
    for seg, acc in segments:
        bbox = draw.textbbox((cx, y), seg, font=font)
        fill = fill_accent if acc else fill_base
        draw.text((cx, y), seg, font=font, fill=fill)
        cx = bbox[2] + sp_w
        line_h = max(line_h, float(bbox[3] - bbox[1]))
    return float(cx - x - sp_w), line_h


def draw_micro_block(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    lines: tuple[str, ...],
    font: ImageFont.ImageFont,
    lh_gap: float,
) -> float:
    """Микрокопирайт: 1–2 короткие строки с *акцентом*."""
    cy = y
    for ln in lines:
        _, h = draw_segments_line(draw, x, cy, segments_from_marked(ln), font, TEXT_SOFT, ACCENT_RED)
        cy += h + lh_gap
    return cy


def draw_left_rich_lines(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    lines: tuple[str, ...],
    font: ImageFont.ImageFont,
    lh_gap: float,
    fill_base: tuple[int, int, int],
    fill_accent: tuple[int, int, int],
) -> float:
    cy = y
    for line in lines:
        segs = segments_from_marked(line)
        _, h = draw_segments_line(draw, x, cy, segs, font, fill_base, fill_accent)
        cy += h + lh_gap
    return cy - lh_gap


def draw_mini_grid(draw: ImageDraw.ImageDraw, x0: float, y0: float, cols: int, rows: int, step: int) -> None:
    col_dot = (*ACCENT_RED, 42)
    for j in range(rows):
        for i in range(cols):
            xi = x0 + i * step
            yi = y0 + j * step
            draw.ellipse((xi - 1, yi - 1, xi + 1, yi + 1), fill=col_dot)


def draw_rule_segmented(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y: float,
    half: float,
    color: tuple[int, int, int, int],
) -> None:
    gap = 14.0
    draw.line((cx - half, y, cx - gap, y), fill=color, width=1)
    draw.line((cx + gap, y, cx + half, y), fill=color, width=1)


@dataclass(frozen=True)
class PostCopy:
    hook_lines: tuple[str, ...]
    explain_lines: tuple[str, ...]
    micro_lines: tuple[str, ...]


def brand_footer(draw: ImageDraw.Draw, im_e: Image.Image) -> None:
    foot_y = H - 88
    ff = font_footer(20)
    foot = "osteo_vibe · Москва"
    fw = draw.textbbox((0, 0), foot, font=ff)[2] - draw.textbbox((0, 0), foot, font=ff)[0]
    draw.text(((W - fw) / 2, foot_y), foot, font=ff, fill=(*TEXT_SOFT, 200))

    thin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(thin)
    td.rounded_rectangle((38, 38, W - 38, H - 38), radius=44, outline=(255, 253, 250, 120), width=1)
    im_e.alpha_composite(thin)


# —— Композиции (разные паттерны: не один шаблон) ——


def layout_01_left_hook_right_glass(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = base.copy().convert("RGBA")
    subtle_noise(im, 2100)
    im = organic_blobs(
        im.convert("RGB"),
        (
            (-200, -100, 480, 640, (255, 252, 248, 40)),
            (520, -40, W + 180, 700, (242, 228, 220, 34)),
            (60, H - 600, 520, H + 140, (220, 200, 194, 24)),
            (W - 500, H - 480, W + 120, H + 100, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.05), 20)),
        ),
    )
    px0, py0 = 52, 120
    px1, py1 = W - px0, H - 220
    im = apply_glass_panel(im, (560, py0 + 220, px1 - 8, py1 - 8), radius=42)
    draw = ImageDraw.Draw(im)
    fh = font_head(58, bold=True)
    draw_left_rich_lines(draw, px0 + 6, py0, copy.hook_lines, fh, 10, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(29)
    ex_y = py0 + 220 + 54
    draw_left_rich_lines(draw, 588, ex_y, copy.explain_lines, fs, 9, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(21)
    mx, my = 588, py1 - 154
    draw_micro_block(draw, mx, my, copy.micro_lines, fm, 6)
    draw_mini_grid(draw, px0 + 4, py0 + 420, cols=8, rows=5, step=34)
    draw_rule_segmented(draw, W / 2, py0 + 180, half=168, color=(255, 253, 250, 120))
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_02_tall_sidebar(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = base.convert("RGBA")
    subtle_noise(im, 2000)
    bar = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    bd.rectangle((W - 296, 0, W, H), fill=(*ACCENT_RED, 8))
    im = Image.alpha_composite(im, bar.filter(ImageFilter.GaussianBlur(18)))
    im = apply_glass_panel(im, (44, 100, W - 320, H - 100), radius=52)
    im = apply_glass_panel(im, (720, H - 360, W - 48, H - 120), radius=34)
    draw = ImageDraw.Draw(im)
    fh = font_head(52)
    fs = font_sub(27)
    draw_left_rich_lines(draw, 92, 150, copy.hook_lines, fh, 12, TEXT_GRAPHITE, ACCENT_RED)
    draw_left_rich_lines(draw, 92, 520, copy.explain_lines, fs, 10, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(20)
    draw_micro_block(draw, 92, H - 220, copy.micro_lines, fm, 5)
    for i in range(7):
        y = 120 + i * 240
        draw.line((690, y, W - 300, y + 140), fill=(118, 32, 42, 16), width=1)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_03_stacked_cards_offset(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
        (
            (-160, 80, 520, 720, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.06), 24)),
            (480, -120, W + 100, 520, (255, 252, 248, 36)),
            (80, H - 420, 460, H + 160, (220, 200, 194, 20)),
            (W - 520, H - 700, W + 140, H - 40, (242, 228, 220, 26)),
        ),
    )
    im = apply_glass_panel(im, (72, 88, W - 72, 420), radius=46)
    im = apply_glass_panel(im, (110, 500, W - 78, H - 200), radius=44)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2100)
    fh = font_head(50)
    draw_left_rich_lines(draw, 132, 128, copy.hook_lines, fh, 10, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(28)
    draw_left_rich_lines(draw, 154, 540, copy.explain_lines, fs, 10, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(21)
    draw_micro_block(draw, 154, H - 300, copy.micro_lines, fm, 6)
    lg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg_draw = ImageDraw.Draw(lg)
    lg_draw.rounded_rectangle((98, 96, W - 84, 404), outline=(118, 32, 42, 50), width=1)
    im.alpha_composite(lg)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_04_wide_lower_band(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
        (
            (300, -100, W + 200, 480, (255, 252, 248, 38)),
            (-200, H - 800, 400, H + 100, (*ACCENT_RED, 10)),
            (W - 400, 200, W + 60, 900, (220, 200, 194, 18)),
        ),
    )
    im = apply_glass_panel(im, (48, H - 640, W - 48, H - 88), radius=54)
    im = apply_glass_panel(im, (W - 420, 64, W - 44, 360), radius=36)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fh = font_head(62)
    draw_left_rich_lines(draw, 76, 100, copy.hook_lines, fh, 8, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(30)
    draw_left_rich_lines(draw, 116, H - 560, copy.explain_lines, fs, 10, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(22)
    draw_micro_block(draw, 116, H - 210, copy.micro_lines, fm, 6)
    draw.line((64, H - 650, W - 64, H - 650), fill=(118, 32, 42, 40), width=2)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_05_split_hyphen_grid(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
        (
            (40, -80, W - 40, 320, (*lerp_rgb(BG_BOT, BG_TOP, 0.35), 30)),
            (-120, H - 500, W + 140, H + 200, (*ACCENT_RED, 14)),
            (620, 400, W + 100, H - 200, (242, 228, 220, 22)),
        ),
    )
    im = apply_glass_panel(im, (56, H // 2 - 40, W - 56, H - 120), radius=46)
    im = apply_glass_panel(im, (300, 60, W - 56, 420), radius=40)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fh = font_head(52)
    draw_left_rich_lines(draw, 96, H // 2 + 62, copy.hook_lines, fh, 9, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(27)
    draw_left_rich_lines(draw, 356, 100, copy.explain_lines, fs, 9, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(21)
    draw_micro_block(draw, 96, H // 2 - 118, copy.micro_lines, fm, 5)
    gx, gy = 72, H // 2 - 24
    for i in range(18):
        x = gx + (i % 6) * 44
        y = gy + (i // 6) * 44
        draw.line((x, y - 18, x + 18, y + 18), fill=(118, 32, 42, 16), width=1)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_06_angle_bracket_title(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
            (
                (W // 2 - 200, -160, W + 200, H // 3, (255, 252, 248, 40)),
                (-140, H // 5, 360, H // 5 + 640, (*ACCENT_RED, 18)),
                (W - 380, H - 600, W + 100, H - 120, (220, 200, 194, 20)),
            ),
    )
    im = apply_glass_panel(im, (48, H - 360, W - 48, H - 96), radius=42)
    im = apply_glass_panel(im, (48, 72, W - 100, H - 400), radius=48)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fh = font_head(54)
    draw_left_rich_lines(draw, 132, H - 300, copy.hook_lines, fh, 9, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(28)
    draw_left_rich_lines(draw, 100, 120, copy.explain_lines, fs, 9, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(20)
    draw_micro_block(draw, 132, H - 142, copy.micro_lines, fm, 5)
    bx0, bx1 = 64, W - 64
    bd = ImageDraw.Draw(im)
    bd.line((bx0 + 54, H - 400, bx0 + 120, H - 400), fill=(118, 32, 42, 80), width=2)
    bd.line((bx0 + 54, H - 400, bx0 + 54, H - 400 + 64), fill=(118, 32, 42, 80), width=2)
    bd.line((bx1 - 54, 140, bx1 - 140, 140), fill=(255, 253, 250, 160), width=2)
    bd.line((bx1 - 54, 140, bx1 - 54, 140 + 72), fill=(255, 253, 250, 160), width=2)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_07_orb_cluster_right(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
            (
                (W - 300, -40, W + 120, 400, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.08), 34)),
                (W - 500, H // 3, W + 140, H // 3 + 500, (255, 252, 248, 32)),
                (-80, H - 400, 360, H + 140, (220, 200, 194, 22)),
            ),
    )
    im = im.convert("RGBA")
    subtle_noise(im, 2000)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for cx, cy, rr in [(860, 200, 90), (960, 420, 72), (820, H - 360, 100)]:
        ld.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(242, 228, 220, 50))
        ld.ellipse((cx - rr // 2, cy - rr // 2, cx + rr // 2, cy + rr // 2), fill=(118, 32, 42, 12))
    im = Image.alpha_composite(im, layer.filter(ImageFilter.GaussianBlur(42)))
    im = apply_glass_panel(im, (44, H // 3 - 20, W - 120, H - 100), radius=54)
    draw = ImageDraw.Draw(im)
    fh = font_head(56)
    draw_left_rich_lines(draw, 72, H // 3 + 36, copy.hook_lines, fh, 8, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(29)
    draw_left_rich_lines(draw, 88, 80, copy.explain_lines, fs, 9, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(21)
    draw_micro_block(draw, 88, H // 3 - 96, copy.micro_lines, fm, 6)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_08_narrow_strip_and_card(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
            (
                (40, -40, W + 220, H + 40, (*lerp_rgb(BG_BOT, BG_TOP, 0.5), 18)),
                (W - 400, -40, W + 140, H // 3 + 200, (*ACCENT_RED, 26)),
                (120, H - 520, W - 80, H + 100, (255, 252, 248, 34)),
            ),
    )
    im = apply_glass_panel(im, (48, H - 600, W - 56, H - 88), radius=50)
    im = apply_glass_panel(im, (54, 90, 242, H - 640), radius=34)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fs = font_sub(26)
    draw_left_rich_lines(draw, 84, 128, copy.explain_lines, fs, 8, TEXT_SOFT, ACCENT_RED)
    fh = font_head(54)
    draw_left_rich_lines(draw, 96, H - 560, copy.hook_lines, fh, 7, TEXT_GRAPHITE, ACCENT_RED)
    fm = font_footer(20)
    draw_micro_block(draw, 96, H - 168, copy.micro_lines, fm, 5)
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.rectangle((256, H - 610, W - 72, H - 96), outline=(118, 32, 42, 28), width=1)
    im.alpha_composite(deco)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_09_top_heavy_cards(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
            (
                (-180, -80, 420, H // 2 + 120, (*ACCENT_RED, 26)),
                (540, -40, W + 180, H // 2 + 260, (255, 252, 248, 26)),
                (140, H - 520, W - 100, H + 120, (220, 200, 194, 20)),
            ),
    )
    im = apply_glass_panel(im, (58, H - 360, W - 58, H - 90), radius=44)
    im = apply_glass_panel(im, (58, 88, W - 58, 520), radius=48)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fh = font_head(53)
    draw_left_rich_lines(draw, 112, H - 300, copy.hook_lines, fh, 8, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(28)
    draw_left_rich_lines(draw, 110, 128, copy.explain_lines, fs, 8, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(20)
    draw_micro_block(draw, 112, H - 420, copy.micro_lines, fm, 5)
    draw.line((W - 260, H - 400, W - 60, H - 400), fill=(118, 32, 42, 50), width=2)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


def layout_10_liquid_ring(copy: PostCopy, base: Image.Image, path: Path) -> None:
    im = organic_blobs(
        base,
            (
                (160, -120, W - 140, H + 220, (*lerp_rgb(BG_BOT, BG_TOP, 0.4), 20)),
                (620, H - 800, W + 200, H + 100, (*ACCENT_RED, 18)),
                (-140, H // 4, H // 7 + 300, H - 140, (242, 228, 220, 30)),
            ),
    )
    im = apply_glass_panel(im, (70, H // 2 - 260, W - 70, H - 116), radius=54)
    im = apply_glass_panel(im, (440, H // 5, W - 48, H // 5 + 300), radius=36)
    draw = ImageDraw.Draw(im.convert("RGBA"))
    subtle_noise(im, 2000)
    fh = font_head(55)
    draw_left_rich_lines(draw, 134, H // 2 - 206, copy.hook_lines, fh, 7, TEXT_GRAPHITE, ACCENT_RED)
    fs = font_sub(27)
    draw_left_rich_lines(draw, 484, H // 5 + 48, copy.explain_lines, fs, 8, TEXT_SOFT, ACCENT_RED)
    fm = font_footer(21)
    draw_micro_block(draw, 484, H // 5 + 212, copy.micro_lines, fm, 5)
    rg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rg)
    rr = min(W, H) // 2 - 420
    rd.arc((W // 2 - rr, H // 2 - rr - 100, W // 2 + rr, H // 2 + rr - 100), start=210, end=330, fill=(118, 32, 42, 40), width=3)
    im = Image.alpha_composite(im, rg.filter(ImageFilter.GaussianBlur(2)))
    draw = ImageDraw.Draw(im)
    brand_footer(draw, im)
    im = apply_vignette(im, get_vignette_mask())
    im.convert("RGB").save(path, format="PNG", optimize=True)


LAYOUT_FUNCS: tuple[Callable[[PostCopy, Image.Image, Path], None], ...] = (
    layout_01_left_hook_right_glass,
    layout_02_tall_sidebar,
    layout_03_stacked_cards_offset,
    layout_04_wide_lower_band,
    layout_05_split_hyphen_grid,
    layout_06_angle_bracket_title,
    layout_07_orb_cluster_right,
    layout_08_narrow_strip_and_card,
    layout_09_top_heavy_cards,
    layout_10_liquid_ring,
)


POSTS: tuple[tuple[str, PostCopy], ...] = (
    (
        "vd01-shey",
        PostCopy(
            hook_lines=(
                "Шея *крикнет первой* — а причина",
                "может быть *выше или ниже*",
                "по траектории нагрузки",
            ),
            explain_lines=(
                "Затылок и верх трапеций часто *перехватывают* задачу,",
                "когда нарушены опора грудной клетки или стабильность основания черепа.",
            ),
            micro_lines=("поэтому «размять шею» без цепочки", "часто остаётся *временной заглушкой*"),
        ),
    ),
    (
        "vd02-golova",
        PostCopy(
            hook_lines=(
                "Головная боль без ясной причины",
                "нередко это *режим напряжения*,",
                "а не «простуда нервов» отдельно",
            ),
            explain_lines=(
                "Смысл не в том, чтобы стыдиться симптома, а в том, чтобы *увидеть питание боли*:",
                "шаблон экранного внимания, зубы, маленький выдох, ночное сжатие.",
            ),
            micro_lines=("дневной лог *времени и контекста*", "может находить связь быстрее случайного набора симптомов"),
        ),
    ),
    (
        "vd03-ustal",
        PostCopy(
            hook_lines=(
                "Усталость — это *не только сон*:",
                "тело может платить процентами",
                "за постоянную *броню* в теле",
            ),
            explain_lines=(
                "Когда мышечный тонус держится как охрана, метаболизм тканей переходит в режим экономии:",
                "*мало амплитуды*, много поддержания формы.",
            ),
            micro_lines=("без *лёгкой безопасной подвижности*", "старую «броню» отдых не всегда снимает"),
        ),
    ),
    (
        "vd04-zazhim",
        PostCopy(
            hook_lines=(
                "Зажим — не «характер»,",
                "это язык безопасности,",
                "когда *входящий опыт не разложен* по телу",
            ),
            explain_lines=(
                "Нервная система фиксирует паттерн, пока восприятие угрозы не становится понятнее —",
                "мягкая работа смыслово важнее, чем давление на симптом.",
            ),
            micro_lines=("молчаливое *«не обращать внимания»*", "держит охранный тонус дольше, чем ты думаешь"),
        ),
    ),
    (
        "vd05-stress",
        PostCopy(
            hook_lines=(
                "Стресс *не упакован* в один орган:",
                "он живёт в дыхании, в челюсти",
                "и в *микрозадержках* между фазами",
            ),
            explain_lines=(
                "Пока восприятие среды *не становится понятнее*, охранная система экономит режим месяцами —",
                "это *кортикальный ритм*, а не ваш «плохой характер».",
            ),
            micro_lines=("«Расслабься по команде» редко *переписывает* охранную механику", "нужнее ясность среды для нервной системы"),
        ),
    ),
    (
        "vd06-massaj",
        PostCopy(
            hook_lines=(
                "Массаж снимает *следствие напряжения*,",
                "но не переучивает логику,",
                "*почему нагрузка снова* приходит туда же",
            ),
            explain_lines=(
                "Временное облегчение логично, если паттерн дня, опора и паттерны движения остаются прежними:",
                "*симптом снова* собирается в знакомые слои.",
            ),
            micro_lines=(
                "эффект уходит там, где тело *возвращает старые опоры*;",
                "это про разные слои помощи."
            ),
        ),
    ),
    (
        "vd07-ne-mesto",
        PostCopy(
            hook_lines=(
                "Точка боли почти всегда *не единственный узел темы*:",
                "это *часть цепочки*,",
                "куда переливается задача",
            ),
            explain_lines=(
                "Компенсация «перекидывает вал» сегмент за сегментом —",
                "поэтому карта становится топографией ошибки дорожной сети.",
            ),
            micro_lines=("давить только *место симптома*", "редко бывает финальной формулой задачи"),
        ),
    ),
    (
        "vd08-osanka",
        PostCopy(
            hook_lines=(
                "«Исправь осанку силой»",
                "*добавляет броню* — которая",
                "со временем становится *новым нормальным давлением*",
            ),
            explain_lines=(
                "Уверенность безопасной опоры распределяется через стопы, таз и грудную клетку —",
                "не только через торс лопаткой в стенку.",
            ),
            micro_lines=("малые уголы между *рёбрами и тазом*", "иногда заметнее упражений «только в спину»"),
        ),
    ),
    (
        "vd09-soma",
        PostCopy(
            hook_lines=(
                "То, что ты *держишь между людьми*,",
                "тело нередко читает",
                "как *постоянный тонический слой работы без отпускания*.",
            ),
            explain_lines=(
                "Психосоматика тут как механика: то, что осталось *без проживания в теле,*",
                "конвертируется в напряжение — без морализаторства про «сила воли».",
            ),
            micro_lines=("ясный разговор с собой не *лекарство-таблетка*", "но смещает нервную экономику тона"),
        ),
    ),
    (
        "vd10-recovery",
        PostCopy(
            hook_lines=(
                "Когда событие *закончилось для ума,*",
                "тело *может тормозить с опозданием*:",
                "память паттернов остаётся",
            ),
            explain_lines=(
                "Восстановление — это не «откат»: устойчивость нуждается в *частых маленьких безопасных повторениях*,",
                "иначе экономия возвращает старый маршрут.",
            ),
            micro_lines=(
                "*Редкие интенсивные сеанцы* почти всегда",
                "конкурируют с тем, *как тело живёт между ними каждый день*",
            ),
        ),
    ),
)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    random.seed(7)
    base = gradient_base()
    assert len(LAYOUT_FUNCS) == len(POSTS), "композиции и темы должны совпасть один-к-одному"
    for (slug, pc), rend in zip(POSTS, LAYOUT_FUNCS):
        path = OUT / f"{slug}.png"
        rend(pc, base, path)
        print("wrote", path)


if __name__ == "__main__":
    main()
