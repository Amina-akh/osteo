#!/usr/bin/env python3
"""Instagram Reels 1080×1920: премиальные макеты (агентский уровень), не «текст по центру».

2 × 5 кадров = 10 штук. Сетка GRID px, асимметрия, стекло + органика, hero с ручными переносами,
подзаголовок в отдельном блоке, акценты *красный* и мягкие «плашки».
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent / "reels-agency"
GRID = 48

ACCENT_RED = (118, 32, 42)
ACCENT_RED_SOFT = (118, 32, 42, 34)
ACCENT_RED_SOFT_2 = (118, 32, 42, 18)
TEXT_GRAPHITE = (52, 48, 45)
TEXT_SOFT = (88, 82, 78)
BG_TOP = (253, 250, 246)
BG_MID = (246, 239, 230)
BG_BOT = (232, 223, 210)
WARM_SHIFT = (249, 238, 232)
LIGHT_BLOOM = (255, 252, 248, 72)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def snap_g(x: float) -> int:
    return int(round(x / GRID) * GRID)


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


def font_hero(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    idx = 1 if bold else 0
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Charter.ttc",
            "/Library/Fonts/Charter.ttc",
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        ),
        size,
        index=idx,
    )


def font_sub(size: int) -> ImageFont.ImageFont:
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Avenir Next.ttc",
            "/System/Library/Fonts/Supplemental/Helvetica.ttc",
        ),
        size,
        index=0,
    )


def font_micro(size: int) -> ImageFont.ImageFont:
    return font_sub(size)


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


def segments_from(s: str) -> list[tuple[str, bool]]:
    return parse_marked(s.replace("\u2019", "'"))


def gradient_base() -> Image.Image:
    """Вертикаль + лёгкий тёплый сдвиг справа + мягкое «солнечное пятно» сверху."""
    im = Image.new("RGB", (W, H), BG_MID)
    px = im.load()
    cx, cy = int(W * 0.32), int(H * 0.11)
    for y in range(H):
        tv = y / max(1, H - 1)
        if tv < 0.52:
            row_c = lerp_rgb(BG_TOP, BG_MID, (tv / 0.52) ** 0.85)
        else:
            row_c = lerp_rgb(BG_MID, BG_BOT, ((tv - 0.52) / 0.48) ** 1.03)
        for x in range(W):
            wx = x / max(1, W - 1)
            c = lerp_rgb(row_c, WARM_SHIFT, 0.09 * (wx**1.15))
            d = math.hypot(x - cx, y - cy) / max(W, H)
            lift = (1 - clamp(d * 1.15, 0, 1)) ** 2 * 0.055
            c = lerp_rgb(c, (255, 253, 250), lift)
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
    layer = layer.filter(ImageFilter.GaussianBlur(82))
    im = Image.alpha_composite(im, layer)
    # Второй слой — крупный «дыхание» формы
    layer2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(layer2)
    d2.ellipse((-80, H // 3, 520, H + 180), fill=(255, 252, 248, 16))
    d2.ellipse((W - 400, -60, W + 120, H // 2 + 200), fill=(238, 220, 210, 14))
    im = Image.alpha_composite(im, layer2.filter(ImageFilter.GaussianBlur(100)))
    return im


def atmosphere_bloom(im: Image.Image) -> Image.Image:
    """Диффузный световой вал по верхней трети."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((W // 2 - 520, -200, W // 2 + 540, 420), fill=LIGHT_BLOOM)
    d.ellipse((-200, H // 4, 320, H // 2 + 240), fill=(255, 252, 248, 24))
    return Image.alpha_composite(im.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(68)))


def subtle_noise(im: Image.Image, amount: int = 2200) -> None:
    px = im.load()
    for _ in range(amount):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        pix = px[x, y]
        r, g, b = pix[0], pix[1], pix[2]
        a = pix[3] if len(pix) == 4 else 255
        n = random.randint(-5, 5)
        px[x, y] = (int(clamp(r + n, 0, 255)), int(clamp(g + n, 0, 255)), int(clamp(b + n, 0, 255)), a)


def apply_glass(im: Image.Image, rect: tuple[int, int, int, int], radius: int) -> Image.Image:
    x0, y0, x1, y1 = rect
    blur_r = 26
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
        fill=(255, 253, 250, 72),
        outline=(255, 255, 255, 185),
        width=2,
    )
    out = Image.alpha_composite(frosted, gloss)
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rr = max(6, radius - 2)
    ImageDraw.Draw(rim).rounded_rectangle(
        (x0 + 2, y0 + 2, x1 - 2, y1 - 2),
        radius=rr,
        outline=(255, 255, 255, 72),
        width=1,
    )
    return Image.alpha_composite(out, rim)


_VIGETTE: Image.Image | None = None


def vignette() -> Image.Image:
    global _VIGETTE
    if _VIGETTE is None:
        s = 256
        m = Image.new("L", (s, s), 0)
        px = m.load()
        c = (s - 1) / 2
        r_max = math.hypot(c, c)
        for yy in range(s):
            for xx in range(s):
                d = math.hypot(xx - c, yy - c) / r_max
                t = clamp((d - 0.32) / 0.68, 0, 1)
                px[xx, yy] = int(40 * t**1.85)
        _VIGETTE = m.resize((W, H), Image.Resampling.BILINEAR)
    return _VIGETTE


def apply_vignette(im: Image.Image) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (22, 20, 18, 0))
    ov.putalpha(vignette())
    return Image.alpha_composite(im.convert("RGBA"), ov)


def draw_grid_dots(draw: ImageDraw.ImageDraw, x0: int, y0: int, cols: int, rows: int) -> None:
    for j in range(rows):
        for i in range(cols):
            xi = x0 + i * GRID
            yi = y0 + j * GRID
            c = (*ACCENT_RED, 20) if (i + j) % 4 == 0 else (255, 253, 250, 32)
            draw.ellipse((xi - 1, yi - 1, xi + 1, yi + 1), fill=c)


def draw_rich_line_left(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    segments: list[tuple[str, bool]],
    font: ImageFont.ImageFont,
    base_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    pill: bool,
) -> float:
    sp_w = draw.textbbox((0, 0), " ", font=font)[2] - draw.textbbox((0, 0), " ", font=font)[0]
    cx = x
    max_h = 0.0
    for seg, acc in segments:
        bbox = draw.textbbox((cx, y), seg, font=font)
        if pill and acc:
            pad_x, pad_y = 8, 5
            draw.rounded_rectangle(
                (
                    bbox[0] - pad_x - 3,
                    bbox[1] - pad_y - 2,
                    bbox[2] + pad_x + 3,
                    bbox[3] + pad_y + 2,
                ),
                radius=12,
                fill=ACCENT_RED_SOFT_2,
            )
            draw.rounded_rectangle(
                (bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y),
                radius=10,
                fill=ACCENT_RED_SOFT,
                outline=(*ACCENT_RED, 48),
                width=1,
            )
        fill = accent_rgb if acc else base_rgb
        draw.text((cx, y), seg, font=font, fill=fill)
        max_h = max(max_h, float(bbox[3] - bbox[1]))
        cx = bbox[2] + sp_w
    return max_h


def draw_rich_block_left(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    lines: tuple[str, ...],
    font: ImageFont.ImageFont,
    lh: float,
    base_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    pill: bool,
) -> float:
    cy = y
    for line in lines:
        h = draw_rich_line_left(draw, x, cy, segments_from(line), font, base_rgb, accent_rgb, pill)
        cy += h + lh
    return cy - lh


def draw_rich_line_right(
    draw: ImageDraw.ImageDraw,
    x_right: float,
    y: float,
    segments: list[tuple[str, bool]],
    font: ImageFont.ImageFont,
    base_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    pill: bool,
) -> float:
    sp_w = draw.textbbox((0, 0), " ", font=font)[2] - draw.textbbox((0, 0), " ", font=font)[0]
    parts_w: list[float] = []
    for seg, _ in segments:
        bb = draw.textbbox((0, 0), seg, font=font)
        parts_w.append(float(bb[2] - bb[0]))
    total = sum(parts_w) + sp_w * max(0, len(segments) - 1)
    cx = x_right - total
    max_h = 0.0
    for i, (seg, acc) in enumerate(segments):
        bbox = draw.textbbox((cx, y), seg, font=font)
        if pill and acc:
            pad_x, pad_y = 8, 5
            draw.rounded_rectangle(
                (
                    bbox[0] - pad_x - 3,
                    bbox[1] - pad_y - 2,
                    bbox[2] + pad_x + 3,
                    bbox[3] + pad_y + 2,
                ),
                radius=12,
                fill=ACCENT_RED_SOFT_2,
            )
            draw.rounded_rectangle(
                (bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y),
                radius=10,
                fill=ACCENT_RED_SOFT,
                outline=(*ACCENT_RED, 48),
                width=1,
            )
        fill = accent_rgb if acc else base_rgb
        draw.text((cx, y), seg, font=font, fill=fill)
        max_h = max(max_h, float(bbox[3] - bbox[1]))
        cx += parts_w[i] + (sp_w if i < len(segments) - 1 else 0)
    return max_h


def draw_rich_block_right(
    draw: ImageDraw.ImageDraw,
    x_right: float,
    y: float,
    lines: tuple[str, ...],
    font: ImageFont.ImageFont,
    lh: float,
    base_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    pill: bool,
) -> float:
    cy = y
    for line in lines:
        h = draw_rich_line_right(draw, x_right, cy, segments_from(line), font, base_rgb, accent_rgb, pill)
        cy += h + lh
    return cy - lh


def step_label(draw: ImageDraw.ImageDraw, text: str, x: float, y: float) -> None:
    f = font_micro(18)
    draw.text((x, y), text.upper(), font=f, fill=(*TEXT_SOFT, 160))


def footer_brand(draw: ImageDraw.ImageDraw, align_right: bool = False) -> None:
    f = font_micro(19)
    s = "osteo_vibe · Москва"
    bb = draw.textbbox((0, 0), s, font=f)
    tw = bb[2] - bb[0]
    x = (W - tw - 64) if align_right else (64)
    y0 = H - 92
    draw.line((x, y0 - 20, x + tw, y0 - 20), fill=(255, 253, 250, 70), width=1)
    draw.text((x, y0), s, font=f, fill=(*TEXT_SOFT, 185))


@dataclass(frozen=True)
class AgencyFrame:
    reel: int
    index: int
    step: str
    hero: tuple[str, ...]
    sub: tuple[str, ...]
    layout: int


def blob_variant(seed: int) -> tuple[tuple[int, int, int, int, tuple[int, int, int, int]], ...]:
    random.seed(seed)
    specs = [
        (-200 + random.randint(-40, 40), -100, 520, 660, (255, 253, 250, 44)),
        (520, -20, W + 200, 720, (244, 230, 222, 38)),
        (40, H - 560, 500, H + 120, (228, 212, 202, 26)),
        (W - 480, H - 520, W + 100, H + 80, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.06), 24)),
    ]
    return tuple(specs)


def render(f: AgencyFrame, base_rgb: Image.Image) -> None:
    random.seed(f.reel * 100 + f.index + f.layout * 17)
    im = organic_blobs(base_rgb, blob_variant(f.reel * 10 + f.index))
    im = im.convert("RGBA")
    im = atmosphere_bloom(im)
    subtle_noise(im, 2100)

    M = 72
    draw = ImageDraw.Draw(im)
    # Дискретная сетка в углу — якорь композиции, не «уборка».
    draw_grid_dots(draw, M, M + GRID * 2, cols=5, rows=4)

    lf = f.layout % 6
    hero_size = 56 if f.index == 1 else (54 if lf != 3 else 52)
    sub_size = 27

    if lf == 0:
        im = apply_glass(im, (snap_g(540), snap_g(320), W - M + 8, H - M - 120), 40)
        im = apply_glass(im, (M, H - 380, snap_g(420), H - M - 100), 32)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size)
        fs = font_sub(sub_size)
        step_label(draw, f.step, M, M + 8)
        draw_rich_block_left(draw, M, M + GRID * 2.5, f.hero, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        cy = M + GRID * 11
        draw_rich_block_left(draw, M, cy, f.sub, fs, 9, TEXT_SOFT, ACCENT_RED, False)
        footer_brand(draw, align_right=True)
    elif lf == 1:
        im = apply_glass(im, (M, M + GRID, W - 380, snap_g(420)), 44)
        im = apply_glass(im, (W - 520, H // 2 - 40, W - M, H - M - 100), 42)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size - 2)
        fs = font_sub(sub_size)
        step_label(draw, f.step, W - 220, M + 8)
        draw_rich_block_right(draw, W - M, M + GRID * 3.2, f.hero, fh, 5, TEXT_GRAPHITE, ACCENT_RED, True)
        draw_rich_block_left(draw, M + 16, M + GRID * 3, f.sub, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        footer_brand(draw, align_right=False)
    elif lf == 2:
        im = apply_glass(im, (M, H - 720, W - M, H - M - 88), 48)
        im = apply_glass(im, (W - 400, M + 40, W - M, M + GRID * 6), 34)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size + 2)
        fs = font_sub(sub_size)
        step_label(draw, f.step, M, H - 760)
        draw_rich_block_left(draw, M + 12, H - 660, f.hero, fh, 4, TEXT_GRAPHITE, ACCENT_RED, True)
        draw_rich_block_right(draw, W - M - 16, M + GRID * 2, f.sub, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        footer_brand(draw, align_right=True)
    elif lf == 3:
        im = apply_glass(im, (snap_g(320), M + GRID * 3, W - M, snap_g(520)), 38)
        im = apply_glass(im, (M, H // 2 + 40, snap_g(W * 0.58), H - M - 96), 46)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size)
        fs = font_sub(sub_size)
        step_label(draw, f.step, M, H // 2 + 8)
        draw_rich_block_left(draw, M + 8, H // 2 + GRID * 2, f.hero, fh, 5, TEXT_GRAPHITE, ACCENT_RED, True)
        draw_rich_block_left(draw, snap_g(356), M + GRID * 4, f.sub, fs, 7, TEXT_SOFT, ACCENT_RED, False)
        draw.line((M, H // 2 - 12, W - M, H // 2 - 12), fill=(*ACCENT_RED, 45), width=1)
        footer_brand(draw, align_right=False)
    elif lf == 4:
        im = apply_glass(im, (M, M + GRID * 5, snap_g(300), H - 520), 36)
        im = apply_glass(im, (snap_g(360), snap_g(420), W - M, H // 2 + 80), 44)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size)
        fs = font_sub(sub_size)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for cx, cy, rr in [(840, 220, 88), (920, 400, 64), (780, H - 340, 102)]:
            ld.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(118, 32, 42, 14))
            ld.ellipse((cx - rr // 2, cy - rr // 2, cx + rr // 2, cy + rr // 2), fill=(255, 252, 248, 40))
        im = Image.alpha_composite(im, layer.filter(ImageFilter.GaussianBlur(36)))
        draw = ImageDraw.Draw(im)
        step_label(draw, f.step, M, M + 10)
        draw_rich_block_left(draw, snap_g(380), snap_g(440), f.hero, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        draw_rich_block_left(draw, M + 20, M + GRID * 6.2, f.sub, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        footer_brand(draw, align_right=True)
    else:
        im = apply_glass(im, (M, M + 40, W - 120, snap_g(440)), 46)
        im = apply_glass(im, (120, snap_g(H * 0.48), W - M, H - M - GRID * 2), 42)
        draw = ImageDraw.Draw(im)
        fh = font_hero(hero_size)
        fs = font_sub(sub_size)
        step_label(draw, f.step, W - 200, H - 280)
        draw_rich_block_left(draw, M + GRID, M + GRID * 3, f.sub, fs, 7, TEXT_SOFT, ACCENT_RED, False)
        draw_rich_block_left(draw, 140, snap_g(H * 0.52) + 36, f.hero, fh, 5, TEXT_GRAPHITE, ACCENT_RED, True)
        guide = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(guide)
        gd.line((snap_g(W * 0.38), M + GRID, snap_g(W * 0.38), H - M), fill=(255, 253, 250, 35), width=1)
        im.alpha_composite(guide)
        draw = ImageDraw.Draw(im)
        footer_brand(draw, align_right=False)

    idx = f"{f.index}/5"
    ff = font_micro(17)
    bb = draw.textbbox((0, 0), idx, font=ff)
    draw.text((W - (bb[2] - bb[0]) - M, M + 6), idx, font=ff, fill=(*TEXT_SOFT, 150))

    im = apply_vignette(im)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"agency-r{f.reel}-f{f.index}.png"
    im.convert("RGB").save(path, format="PNG", optimize=True)
    print("wrote", path)


def main() -> None:
    base = gradient_base()
    frames: tuple[AgencyFrame, ...] = (
        # Reel 1 — шея / миф / компенсация / польза / CTA
        AgencyFrame(
            1,
            1,
            "hook",
            (
                "Болит шея —",
                "но проблема",
                "*НЕ В НЕЙ*",
            ),
            (
                "Симптом часто *не совпадает*",
                "с единственным «узлом» темы.",
            ),
            0,
        ),
        AgencyFrame(
            1,
            2,
            "myth",
            ("Миф:", "«всё в *дисках*»", "шеи"),
            (
                "Диск — часть картины,",
                "не всегда *дирижёр* боли.",
            ),
            1,
        ),
        AgencyFrame(
            1,
            3,
            "truth",
            (
                "*90%* боли",
                "— это *компенсация*",
                "цепочки",
            ),
            (
                "Смотрим *траекторию* нагрузки,",
                "а не только точку симптома.",
            ),
            2,
        ),
        AgencyFrame(
            1,
            4,
            "insight",
            (
                "Ищем *источник* —",
                "поэтому эффект",
                "*держится* дольше",
            ),
            (
                "Меньше «заглушек» —",
                "больше *устойчивости* дня.",
            ),
            3,
        ),
        AgencyFrame(
            1,
            5,
            "cta",
            (
                "Мягкий шаг",
                "*без давления*",
            ),
            (
                "Напишите в директ —",
                "одним предложением, что *беспокоит*.",
            ),
            4,
        ),
        # Reel 2 — тело «не отпускает»
        AgencyFrame(
            2,
            1,
            "hook",
            (
                "Тело *не отпускает* —",
                "даже когда",
                "*событие* прошло",
            ),
            (
                "Охранный тонус не читает",
                "календарь так же, как ум.",
            ),
            5,
        ),
        AgencyFrame(
            2,
            2,
            "myth",
            (
                "«Просто *усталость*»",
                "закрывает разговор",
                "с *телом*",
            ),
            (
                "Сигнал не мешает — он *информирует*",
                "если не бежать от него.",
            ),
            0,
        ),
        AgencyFrame(
            2,
            3,
            "truth",
            (
                "Нервная система",
                "держит *опору*, пока",
                "не ясно: *безопасно ли*",
            ),
            (
                "Бережность — это скорость,",
                "когда нет *насилия* над порогом.",
            ),
            2,
        ),
        AgencyFrame(
            2,
            4,
            "insight",
            (
                "Работа *переписывает тон*,",
                "не «ломает»",
                "*защиту*",
            ),
            (
                "Тогда отдых перестаёт",
                "конкурировать с *бронёй* дня.",
            ),
            3,
        ),
        AgencyFrame(
            2,
            5,
            "cta",
            (
                "Можно начать",
                "*с одного сообщения*",
            ),
            (
                "Без идеального запроса —",
                "просто *честная строка* о теле.",
            ),
            1,
        ),
    )

    for fr in frames:
        render(fr, base)


if __name__ == "__main__":
    main()
