#!/usr/bin/env python3
"""Instagram Reels 1080×1920: liquid glass + organic healing, триггер + польза.

Разметка текста: фрагменты в *звёздочках* — глубокий красный акцент, остальное — графит.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent / "reels-glass"

# Палитра: молочный wellness + глубокий красный
ACCENT_RED = (118, 32, 42)
TEXT_GRAPHITE = (52, 48, 45)
TEXT_SOFT = (88, 82, 78)
BG_TOP = (252, 249, 244)
BG_MID = (245, 238, 229)
BG_BOT = (234, 226, 216)
BLOB_A = (255, 252, 248, 38)
BLOB_B = (242, 228, 220, 32)
BLOB_C = (220, 200, 194, 22)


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
    """*акцент* → красный; остальное — основной цвет."""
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


def marked_words(marked: str) -> list[tuple[str, bool]]:
    """Разбивает строку с *акцентами* на слова с флагом акцента."""
    out: list[tuple[str, bool]] = []
    for text, acc in parse_marked(marked):
        for w in text.split():
            if w:
                out.append((w.replace("\u2019", "'"), acc))
    return out


def wrap_word_lines(
    draw: ImageDraw.ImageDraw,
    marked: str,
    font: ImageFont.ImageFont,
    max_w: int,
) -> list[list[tuple[str, bool]]]:
    words = marked_words(marked)
    if not words:
        return []
    sp_w = draw.textbbox((0, 0), " ", font=font)[2] - draw.textbbox((0, 0), " ", font=font)[0]
    lines: list[list[tuple[str, bool]]] = []
    cur: list[tuple[str, bool]] = []
    cur_w = 0.0
    for w, acc in words:
        bb = draw.textbbox((0, 0), w, font=font)
        w_w = float(bb[2] - bb[0])
        add = w_w if not cur else float(sp_w) + w_w
        if cur_w + add <= max_w:
            cur.append((w, acc))
            cur_w += add
        else:
            if cur:
                lines.append(cur)
            cur = [(w, acc)]
            cur_w = w_w
    if cur:
        lines.append(cur)
    return lines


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


def organic_blobs(base: Image.Image) -> Image.Image:
    im = base.convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    spec = (
        (-180, -120, 520, 620, BLOB_A),
        (560, 80, W + 200, 720, BLOB_B),
        (40, 780, 480, H + 140, BLOB_C),
        (W - 460, H - 520, W + 80, H + 60, BLOB_A),
        (200, 320, 780, 980, (*lerp_rgb(BG_TOP, ACCENT_RED, 0.06), 18)),
    )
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
    """Матирование фона внутри скруглённой карты + лёгкий «стеклянный» слой."""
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
    """L-маска: центр 0, к краям плавное усиление (после resize на полный кадр)."""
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
    """Лёгкое затемнение по краям."""
    overlay = Image.new("RGBA", (W, H), (24, 22, 20, 0))
    overlay.putalpha(mask)
    return Image.alpha_composite(im.convert("RGBA"), overlay)


def liquid_accent_orbs(im: Image.Image) -> Image.Image:
    """Мелкие «капли» у краёв — органика без перегруза."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    specs = (
        (52, 240, 118, (*ACCENT_RED, 28)),
        (W - 160, 320, 76, (255, 252, 248, 55)),
        (80, H - 380, 96, (242, 228, 220, 45)),
        (W - 96, H - 260, 64, (*ACCENT_RED, 22)),
        (W // 2 + 180, 140, 52, (255, 255, 255, 35)),
    )
    for cx, cy, r, fill in specs:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    layer = layer.filter(ImageFilter.GaussianBlur(28))
    return Image.alpha_composite(im.convert("RGBA"), layer)


def draw_brand_frame(im: Image.Image) -> None:
    """Внешняя двойная рамка + угловые скобки (мутирует RGBA)."""
    margin = 46
    inner_inset = 9
    radius = 48
    r2 = max(18, radius - inner_inset)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (margin, margin, W - margin, H - margin),
        radius=radius,
        outline=(255, 253, 250, 168),
        width=1,
    )
    d.rounded_rectangle(
        (margin + inner_inset, margin + inner_inset, W - margin - inner_inset, H - margin - inner_inset),
        radius=r2,
        outline=(*ACCENT_RED, 72),
        width=1,
    )
    im.alpha_composite(layer)
    br = ImageDraw.Draw(im)
    m = 72
    arm = 42
    col = (255, 253, 250, 175)
    wln = 2
    # ⌜
    br.line((m, m, m, m + arm), fill=col, width=wln)
    br.line((m, m, m + arm, m), fill=col, width=wln)
    # ⌝
    br.line((W - m, m, W - m, m + arm), fill=col, width=wln)
    br.line((W - m, m, W - m - arm, m), fill=col, width=wln)
    # ⌞
    br.line((m, H - m, m, H - m - arm), fill=col, width=wln)
    br.line((m, H - m, m + arm, H - m), fill=col, width=wln)
    # ⌟
    br.line((W - m, H - m, W - m, H - m - arm), fill=col, width=wln)
    br.line((W - m, H - m, W - m - arm, H - m), fill=col, width=wln)


def draw_top_flourish(draw: ImageDraw.ImageDraw, panel_top_y: int) -> None:
    """Тонкая линия с «каплей» над стеклом."""
    cy = max(118, panel_top_y - 56)
    cx = W / 2
    half = 118
    col_line = (255, 253, 250, 150)
    draw.line((cx - half, cy, cx - 36, cy), fill=col_line, width=1)
    draw.line((cx + 36, cy, cx + half, cy), fill=col_line, width=1)
    r = 4
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*ACCENT_RED, 160))


def draw_head_sub_rule(draw: ImageDraw.ImageDraw, y: float, width_px: int) -> None:
    """Разделитель между блоком заголовка и подзаголовком."""
    cx = W / 2
    w2 = width_px / 2
    draw.line((cx - w2, y, cx + w2, y), fill=(*ACCENT_RED, 100), width=1)


def draw_rich_centered_line(
    draw: ImageDraw.ImageDraw,
    y: float,
    segments: list[tuple[str, bool]],
    font: ImageFont.ImageFont,
    fill_base: tuple[int, int, int],
    fill_accent: tuple[int, int, int],
) -> float:
    sp_w = draw.textbbox((0, 0), " ", font=font)[2] - draw.textbbox((0, 0), " ", font=font)[0]
    widths: list[float] = []
    for seg, _ in segments:
        bbox = draw.textbbox((0, 0), seg, font=font)
        widths.append(float(bbox[2] - bbox[0]))
    total = sum(widths) + sp_w * max(0, len(segments) - 1)
    x = (W - total) / 2
    max_h = 0.0
    for i, (seg, acc) in enumerate(segments):
        fill = fill_accent if acc else fill_base
        draw.text((x, y), seg, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), seg, font=font)
        max_h = max(max_h, float(bbox[3] - bbox[1]))
        x += widths[i]
        if i < len(segments) - 1:
            x += sp_w
    return max_h


def fit_head_sub(
    draw: ImageDraw.ImageDraw,
    head_marked: str,
    sub_marked: str,
    inner_w: int,
    max_block_h: int,
    px_head_hi: int,
    px_head_lo: int,
    px_sub_hi: int,
    px_sub_lo: int,
) -> tuple[ImageFont.ImageFont, list[list[tuple[str, bool]]], ImageFont.ImageFont, list[list[tuple[str, bool]]], int, int]:
    row_gap_head = 12
    row_gap_sub = 10
    gap_block = 36
    for px in range(px_head_hi, px_head_lo - 1, -2):
        fh = font_head(px, bold=True)
        head_lines = wrap_word_lines(draw, head_marked, fh, inner_w)
        if not head_lines:
            continue
        h_acc = 0
        for segs in head_lines:
            dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            line_h = 0
            for seg, acc in segs:
                bb = dummy.textbbox((0, 0), seg, font=fh)
                line_h = max(line_h, bb[3] - bb[1])
            h_acc += line_h + row_gap_head
        h_acc -= row_gap_head

        for ps in range(px_sub_hi, px_sub_lo - 1, -1):
            fs = font_sub(ps)
            sub_lines = wrap_word_lines(draw, sub_marked, fs, inner_w)
            if not sub_lines:
                continue
            s_acc = 0
            for segs in sub_lines:
                line_h = 0
                for seg, acc in segs:
                    bb = dummy.textbbox((0, 0), seg, font=fs)
                    line_h = max(line_h, bb[3] - bb[1])
                s_acc += line_h + row_gap_sub
            s_acc -= row_gap_sub
            if h_acc + gap_block + s_acc <= max_block_h:
                return fh, head_lines, fs, sub_lines, row_gap_head, row_gap_sub
    fh = font_head(px_head_lo, bold=True)
    fs = font_sub(px_sub_lo)
    return fh, wrap_word_lines(draw, head_marked, fh, inner_w), fs, wrap_word_lines(draw, sub_marked, fs, inner_w), row_gap_head, row_gap_sub


@dataclass
class Frame:
    headline: str
    subtitle: str


@dataclass
class Reel:
    slug: str
    frames: tuple[Frame, ...]


def draw_frame(
    base: Image.Image,
    headline: str,
    subtitle: str,
    out_path: Path,
) -> None:
    im = base.copy().convert("RGBA")
    subtle_noise(im, 2000)
    im = liquid_accent_orbs(im)

    panel_m = 56
    px = 72
    py = 168
    glass_rect = (px, py, W - px, H - py - 168)
    im = apply_glass_panel(im, glass_rect, radius=36)

    draw = ImageDraw.Draw(im)
    draw_top_flourish(draw, py)

    inner_w = W - (px + panel_m) * 2
    cx0 = px + panel_m
    cy0 = py + panel_m + 8
    cx1 = W - px - panel_m
    cy1 = H - py - panel_m - 88
    max_inner_h = cy1 - cy0

    dummy = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    fh, head_lines, fs, sub_lines, gh, gs = fit_head_sub(
        dummy,
        headline,
        subtitle,
        inner_w,
        max_inner_h,
        px_head_hi=56,
        px_head_lo=34,
        px_sub_hi=31,
        px_sub_lo=23,
    )

    total_h = 0
    line_heights_h: list[float] = []
    for segs in head_lines:
        line_h = 0.0
        for seg, acc in segs:
            bb = draw.textbbox((0, 0), seg, font=fh)
            line_h = max(line_h, float(bb[3] - bb[1]))
        line_heights_h.append(line_h)
        total_h += line_h + gh
    total_h -= gh if head_lines else 0
    total_h += 36
    line_heights_s: list[float] = []
    for segs in sub_lines:
        line_h = 0.0
        for seg, acc in segs:
            bb = draw.textbbox((0, 0), seg, font=fs)
            line_h = max(line_h, float(bb[3] - bb[1]))
        line_heights_s.append(line_h)
        total_h += line_h + gs
    total_h -= gs if sub_lines else 0

    y_start = cy0 + (max_inner_h - total_h) / 2
    y = y_start
    for segs, lh in zip(head_lines, line_heights_h):
        draw_rich_centered_line(draw, y, segs, fh, TEXT_GRAPHITE, ACCENT_RED)
        y += lh + gh
    if head_lines and sub_lines:
        gap_mid = float(36 - gh)
        draw_head_sub_rule(draw, y + gap_mid / 2, min(inner_w, 400))
        y += gap_mid
    elif head_lines:
        y += 36 - gh
    for segs, lh in zip(sub_lines, line_heights_s):
        draw_rich_centered_line(draw, y, segs, fs, TEXT_SOFT, ACCENT_RED)
        y += lh + gs

    foot_y = H - 108
    draw.line((W / 2 - 140, foot_y - 28, W / 2 + 140, foot_y - 28), fill=(255, 253, 250, 100), width=1)

    ff = font_footer(22)
    foot = "osteo_vibe · Москва"
    fw = draw.textbbox((0, 0), foot, font=ff)[2] - draw.textbbox((0, 0), foot, font=ff)[0]
    draw.text(((W - fw) / 2, foot_y), foot, font=ff, fill=(*TEXT_SOFT, 200))

    draw_brand_frame(im)
    im = apply_vignette(im, get_vignette_mask())

    im.convert("RGB").save(out_path, format="PNG", optimize=True)
    print("wrote", out_path)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    random.seed(42)
    base = organic_blobs(gradient_base())

    reels: tuple[Reel, ...] = (
        Reel(
            "lg-neck",
            (
                Frame(
                    "У вас *болит шея* — причина глубже",
                    "Тело смещает нагрузку — боль «переезжает»",
                ),
                Frame(
                    "*Девять из десяти* болей — компенсация",
                    "Снимаем перегруз, а не только симптом",
                ),
                Frame(
                    "Остеопатия ищет *источник*",
                    "Работа с цепочкой, не с «точкой боли»",
                ),
                Frame(
                    "Поэтому *эффект* устойчивее",
                    "Меньше временных заглушек — больше ясности",
                ),
            ),
        ),
        Reel(
            "lg-shoulders",
            (
                Frame(
                    "Плечи *к ушам* — это не характер",
                    "Это усталость цепи шея – плечи – рёбра",
                ),
                Frame(
                    "Дыхание *мельчает* незаметно",
                    "Вернём объём без насилия над телом",
                ),
                Frame(
                    "Пауза без стыда — *уже терапия*",
                    "Нервной системе нужна безопасность",
                ),
            ),
        ),
        Reel(
            "lg-screen",
            (
                Frame(
                    "После экранов *тяжёлая голова*",
                    "Шея держит внимание часами подряд",
                ),
                Frame(
                    "«Просто размяться» *не хватает*",
                    "Нужна логика перегруза и бережный сброс",
                ),
                Frame(
                    "Мягко — значит *точно*",
                    "Без рывков и героизма ради кадра",
                ),
            ),
        ),
        Reel(
            "lg-pelvis",
            (
                Frame(
                    "Таз *залип* — это не возраст",
                    "Восстанавливаем баланс и свободу шага",
                ),
                Frame(
                    "Боль «ниоткуда» *часто* логична",
                    "Тело помнит роды, спорт, привычную стойку",
                ),
                Frame(
                    "Комфортный темп — *сильный* формат",
                    "Уважение к порогу снижает защиту",
                ),
            ),
        ),
        Reel(
            "lg-pain-habit",
            (
                Frame(
                    "«Уже привыкла» *к боли*",
                    "Привыкание — не план на годы",
                ),
                Frame(
                    "Терпение к себе *да*",
                    "Игнор сигнала дороже компенсациями",
                ),
                Frame(
                    "Один шаг *без перфекционизма*",
                    "Короткое сообщение — достаточно для старта",
                ),
            ),
        ),
        Reel(
            "lg-massage",
            (
                Frame(
                    "Массаж снимает *следствие*",
                    "Остеопатия ищет механику перегруза",
                ),
                Frame(
                    "Не «что лучше» — *разные слои*",
                    "Иногда нужны оба подхода по очереди",
                ),
                Frame(
                    "Бережность *без давления*",
                    "Точность через мягкость, не через силу",
                ),
            ),
        ),
        Reel(
            "lg-jaw",
            (
                Frame(
                    "Ночью сжата *челюсть*",
                    "Сон не восстанавливает при охране тела",
                ),
                Frame(
                    "Сигнал *безопасности* важнее техники",
                    "Отпускание приходит без форсировки",
                ),
                Frame(
                    "Меньше тревоги — *легче отдых*",
                    "Мягкая работа поддерживает ритм тканей",
                ),
            ),
        ),
    )

    for reel in reels:
        for i, fr in enumerate(reel.frames, start=1):
            fn = f"{reel.slug}-f{i:02d}.png"
            draw_frame(base, fr.headline, fr.subtitle, OUT / fn)


if __name__ == "__main__":
    main()
