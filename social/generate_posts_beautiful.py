#!/usr/bin/env python3
"""Instagram лента 1080×1350: премиальные «фото-посты» — макет, стекло, типографика, не шаблон.

Акценты через *звёздочки*. Выход: social/posts-beautiful/
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
OUT = Path(__file__).resolve().parent / "posts-beautiful"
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
LIGHT_BLOOM = (255, 252, 248, 70)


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
    im = Image.new("RGB", (W, H), BG_MID)
    px = im.load()
    cx, cy = int(W * 0.32), int(H * 0.14)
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
    layer = layer.filter(ImageFilter.GaussianBlur(76))
    im = Image.alpha_composite(im, layer)
    layer2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(layer2)
    d2.ellipse((-80, H // 3, 480, H + 120), fill=(255, 252, 248, 16))
    d2.ellipse((W - 380, -40, W + 100, H // 2 + 160), fill=(238, 220, 210, 14))
    im = Image.alpha_composite(im, layer2.filter(ImageFilter.GaussianBlur(96)))
    return im


def atmosphere_bloom(im: Image.Image) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((W // 2 - 480, -160, W // 2 + 500, min(360, int(H * 0.28))), fill=LIGHT_BLOOM)
    d.ellipse((-160, H // 5, 280, H // 2 + 180), fill=(255, 252, 248, 22))
    return Image.alpha_composite(im.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(62)))


def subtle_noise(im: Image.Image, amount: int = 1600) -> None:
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
    blur_r = 24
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
        fill=(255, 253, 250, 70),
        outline=(255, 255, 255, 175),
        width=2,
    )
    out = Image.alpha_composite(frosted, gloss)
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rr = max(6, radius - 2)
    ImageDraw.Draw(rim).rounded_rectangle(
        (x0 + 2, y0 + 2, x1 - 2, y1 - 2),
        radius=rr,
        outline=(255, 255, 255, 68),
        width=1,
    )
    return Image.alpha_composite(out, rim)


_VIG: Image.Image | None = None


def vignette_mask() -> Image.Image:
    global _VIG
    if _VIG is None:
        s = 256
        m = Image.new("L", (s, s), 0)
        px = m.load()
        c = (s - 1) / 2
        for yy in range(s):
            for xx in range(s):
                d = math.hypot(xx - c, yy - c) / math.hypot(c, c)
                t = clamp((d - 0.32) / 0.68, 0, 1)
                px[xx, yy] = int(38 * t**1.85)
        _VIG = m.resize((W, H), Image.Resampling.BILINEAR)
    return _VIG


def apply_vignette(im: Image.Image) -> Image.Image:
    ov = Image.new("RGBA", (W, H), (22, 20, 18, 0))
    ov.putalpha(vignette_mask())
    return Image.alpha_composite(im.convert("RGBA"), ov)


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
                radius=11,
                fill=ACCENT_RED_SOFT_2,
            )
            draw.rounded_rectangle(
                (bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y),
                radius=9,
                fill=ACCENT_RED_SOFT,
                outline=(*ACCENT_RED, 45),
                width=1,
            )
        fill = accent_rgb if acc else base_rgb
        draw.text((cx, y), seg, font=font, fill=fill)
        max_h = max(max_h, float(bbox[3] - bbox[1]))
        cx = bbox[2] + sp_w
    return max_h


def block_left(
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


def eyebrow(draw: ImageDraw.ImageDraw, text: str, x: float, y: float) -> None:
    f = font_micro(17)
    draw.text((x, y), text.upper(), font=f, fill=(*ACCENT_RED, 200))


def footer(draw: ImageDraw.ImageDraw, x: float = 64) -> None:
    f = font_micro(18)
    s = "osteo_vibe · Москва"
    bb = draw.textbbox((0, 0), s, font=f)
    draw.line((x, H - 108, x + (bb[2] - bb[0]), H - 108), fill=(255, 253, 250, 65), width=1)
    draw.text((x, H - 88), s, font=f, fill=(*TEXT_SOFT, 180))


def blob_seed(n: int) -> tuple[tuple[int, int, int, int, tuple[int, int, int, int]], ...]:
    random.seed(n)
    return (
        (-200 + random.randint(-30, 30), -80, 500, 560, (255, 253, 250, 42)),
        (480, -10, W + 180, 620, (244, 230, 222, 34)),
        (30, H - 480, 460, H + 100, (228, 212, 202, 24)),
        (W - 460, H - 420, W + 80, H + 60, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.06), 22)),
    )


@dataclass(frozen=True)
class Post:
    slug: str
    eyebrow: str
    hero: tuple[str, ...]
    body: tuple[str, ...]
    layout: str  # quote | split | wide_bottom | strip | stat | myth | cta | Editorial


def build_base(seed: int, grad: Image.Image) -> Image.Image:
    im = organic_blobs(grad, blob_seed(seed))
    im = im.convert("RGBA")
    im = atmosphere_bloom(im)
    subtle_noise(im, 1700)
    return im


def draw_grid_corner(draw: ImageDraw.ImageDraw) -> None:
    x0, y0 = 56, 72
    for j in range(3):
        for i in range(5):
            xi = x0 + i * GRID
            yi = y0 + j * GRID
            c = (*ACCENT_RED, 16) if (i + j) % 4 == 0 else (255, 253, 250, 28)
            draw.ellipse((xi - 1, yi - 1, xi + 1, yi + 1), fill=c)


def render_post(p: Post, path: Path, grad: Image.Image) -> None:
    seed = sum(ord(c) for c in p.slug) + 17
    im = build_base(seed, grad)
    M = 64
    draw = ImageDraw.Draw(im)

    if p.layout == "quote":
        im = apply_glass(im, (M, 180, W - M, H - M - 100), 40)
        draw = ImageDraw.Draw(im)
        draw_grid_corner(draw)
        eyebrow(draw, p.eyebrow, M, M + 4)
        fh = font_hero(44)
        fs = font_sub(26)
        block_left(draw, M + 8, 210, p.hero, fh, 8, TEXT_GRAPHITE, ACCENT_RED, True)
        yb = 210 + len(p.hero) * (52 + 8)
        block_left(draw, M + 8, yb + 36, p.body, fs, 9, TEXT_SOFT, ACCENT_RED, False)
        footer(draw, M)

    elif p.layout == "split":
        im = apply_glass(im, (snap_g(420), M + 40, W - M, snap_g(380)), 36)
        im = apply_glass(im, (M, H - 520, W - M, H - M - 88), 42)
        draw = ImageDraw.Draw(im)
        eyebrow(draw, p.eyebrow, M, M + 8)
        fh = font_hero(42)
        fs = font_sub(25)
        block_left(draw, snap_g(436), M + 100, p.body, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        block_left(draw, M + 12, H - 500, p.hero, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        draw.line((M, H // 2 - 20, W - M, H // 2 - 20), fill=(*ACCENT_RED, 40), width=1)
        footer(draw, W - 280)

    elif p.layout == "wide_bottom":
        im = apply_glass(im, (M, H - 420, W - M, H - M - 84), 44)
        im = apply_glass(im, (W - 340, M + 32, W - M, M + 200), 28)
        draw = ImageDraw.Draw(im)
        eyebrow(draw, p.eyebrow, M, M)
        fh = font_hero(48)
        fs = font_sub(26)
        block_left(draw, M, M + 52, p.hero, fh, 5, TEXT_GRAPHITE, ACCENT_RED, True)
        block_left(draw, M + 8, H - 400, p.body, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        footer(draw, M)

    elif p.layout == "strip":
        im = apply_glass(im, (M, M + 36, 268, H - M - 120), 32)
        im = apply_glass(im, (300, M + 120, W - M, H - 200), 40)
        draw = ImageDraw.Draw(im)
        fh = font_hero(40)
        fs = font_sub(25)
        block_left(draw, M + 20, M + 180, p.body, fs, 7, TEXT_SOFT, ACCENT_RED, False)
        block_left(draw, 328, M + 160, p.hero, fh, 7, TEXT_GRAPHITE, ACCENT_RED, True)
        eyebrow(draw, p.eyebrow, 328, M + 48)
        deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(deco).line((290, M + GRID, 290, H - M - GRID), fill=(255, 253, 250, 45), width=1)
        im.alpha_composite(deco)
        draw = ImageDraw.Draw(im)
        footer(draw, M)

    elif p.layout == "stat":
        im = apply_glass(im, (M, M + 80, W - M, 420), 38)
        im = apply_glass(im, (M, 480, W - M, H - M - 96), 36)
        draw = ImageDraw.Draw(im)
        eyebrow(draw, p.eyebrow, M + 12, M + 100)
        fnum = font_hero(120, bold=True)
        first_plain = p.hero[0].replace("*", "").strip() if p.hero else "—"
        draw.text((M + 20, M + 130), first_plain[:6], font=fnum, fill=ACCENT_RED)
        fh = font_hero(36)
        rest = p.hero[1:] if len(p.hero) > 1 else ()
        block_left(draw, M + 20, M + 280, rest, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        fs = font_sub(25)
        block_left(draw, M + 16, 520, p.body, fs, 8, TEXT_SOFT, ACCENT_RED, False)
        footer(draw, M)

    elif p.layout == "myth":
        im = apply_glass(im, (M, M + 100, W - M, H // 2 - 20), 40)
        im = apply_glass(im, (M, H // 2 + 40, W - M, H - M - 90), 40)
        draw = ImageDraw.Draw(im)
        fs = font_sub(24)
        draw.text((M + 16, M + 56), "МИФ", font=font_sub(20), fill=(*TEXT_SOFT, 140))
        block_left(draw, M + 16, M + 124, p.hero, fs, 7, TEXT_SOFT, ACCENT_RED, True)
        draw.text((M + 16, H // 2 + 8), "КАК ЕСТЬ", font=font_sub(20), fill=(*ACCENT_RED, 160))
        fh = font_hero(38)
        block_left(draw, M + 16, H // 2 + 64, p.body, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        eyebrow(draw, p.eyebrow, W - 220, M + 8)
        footer(draw, M)

    elif p.layout == "cta":
        im = apply_glass(im, (M, H - 340, W - M, H - M - 80), 42)
        draw = ImageDraw.Draw(im)
        eyebrow(draw, p.eyebrow, M, M + 8)
        fh = font_hero(46)
        fs = font_sub(27)
        block_left(draw, M, M + 56, p.hero, fh, 6, TEXT_GRAPHITE, ACCENT_RED, True)
        block_left(draw, M + 8, H - 300, p.body, fs, 9, TEXT_SOFT, ACCENT_RED, False)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for cx, cy, rr in [(780, 160, 70), (880, 300, 54)]:
            ld.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(118, 32, 42, 10))
        im = Image.alpha_composite(im, layer.filter(ImageFilter.GaussianBlur(28)))
        draw = ImageDraw.Draw(im)
        footer(draw, M)

    else:  # editorial
        im = apply_glass(im, (M, M + 60, W - M, 340), 42)
        im = apply_glass(im, (M, 420, W - M, H - M - 100), 38)
        draw = ImageDraw.Draw(im)
        eyebrow(draw, p.eyebrow, M + 8, M + 76)
        fh = font_hero(40)
        fs = font_sub(25)
        block_left(draw, M + 16, M + 112, p.hero, fh, 5, TEXT_GRAPHITE, ACCENT_RED, True)
        block_left(draw, M + 16, 460, p.body, fs, 10, TEXT_SOFT, ACCENT_RED, False)
        ImageDraw.Draw(im).rounded_rectangle((M, M, W - M, H - M), radius=36, outline=(255, 253, 250, 100), width=1)
        draw = ImageDraw.Draw(im)
        footer(draw, M)

    im = apply_vignette(im)
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, format="PNG", optimize=True)
    print("wrote", path)


def main() -> None:
    posts: tuple[Post, ...] = (
        Post(
            "pb01-signal",
            "внимание",
            (
                "Боль — это *язык*,",
                "который тело",
                "ещё помнит произнести",
            ),
            ("Не глушить автоматически — значит услышать, *где* система просит опору.",),
            "quote",
        ),
        Post(
            "pb02-chain",
            "анатомия быта",
            (
                "Точка симптома",
                "редко *единственный*",
                "узел истории",
            ),
            ("Компенсация перекладывает нагрузку — карта становится *цепочкой*, не точкой.",),
            "split",
        ),
        Post(
            "pb03-soft",
            "подход",
            (
                "Мягкость —",
                "*не слабость*,",
                "а точность контакта",
            ),
            ("Нервная система отпускает там, где чувствует безопасность — не там, где её форсируют.",),
            "wide_bottom",
        ),
        Post(
            "pb04-screen",
            "офис",
            (
                "Часы у экрана",
                "платят *шея*",
                "и грудной отдел",
            ),
            (
                "Замечать шаблон напряжения — уже забота.",
                "Дальше — мягкая работа *с опорой*, не геройство.",
            ),
            "strip",
        ),
        Post(
            "pb05-stat",
            "паттерн",
            ("*90*", "процента боли —", "*компенсация*"),
            ("Тело платит другой зоной за старый перегруз. Это логично — и разбираемо.",),
            "stat",
        ),
        Post(
            "pb06-myth",
            "миф",
            ("«*Надо потерпеть* — все через это»",),
            (
                "Терпение к себе — да.",
                "Игнор сигнала годами *дороже* компенсациями и сном.",
            ),
            "myth",
        ),
        Post(
            "pb07-first",
            "первый визит",
            (
                "Можно прийти",
                "*без идеального*",
                "формулировки запроса",
            ),
            ("Одной честной строки достаточно: что беспокоит и как давно. Остальное — на месте, в темпе.",),
            "cta",
        ),
        Post(
            "pb08-breath",
            "дыхание",
            (
                "Когда дыхание",
                "*мельчает*,",
                "тело экономит амплитуду",
            ),
            (
                "Вернуть объём — значит дать системе сигнал, что можно не держать «броню» на каждом вдохе.",
            ),
            "editorial",
        ),
        Post(
            "pb09-massage",
            "глубина",
            (
                "Массаж работает",
                "со *следствием*.",
                "Остеопатия — с логикой.",
            ),
            ("Это не конкуренция форматов — разные слои помощи. Выбирают по запросу и фазе.",),
            "wide_bottom",
        ),
        Post(
            "pb10-cta",
            "запись",
            (
                "Один шаг",
                "*без перфекционизма*",
            ),
            ("Сообщение в директ или кнопка на сайте — достаточно, чтобы начать спокойно.",),
            "cta",
        ),
    )

    grad = gradient_base()
    for p in posts:
        render_post(p, OUT / f"{p.slug}.png", grad)


if __name__ == "__main__":
    main()
