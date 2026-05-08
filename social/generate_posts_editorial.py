#!/usr/bin/env python3
"""Instagram лента 1080×1350: редакторское оформление (градиент, блики, Charter)."""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
OUT = Path(__file__).resolve().parent / "posts-editorial"

# Палитра osteo_vibe
ACCENT = (47, 92, 78)
ACCENT_2 = (77, 140, 119)
TEXT = (20, 28, 25)
TEXT_MUTED = (40, 54, 48)
BG_TOP = (252, 253, 252)
BG_MID = (244, 248, 245)
BG_BOT = (232, 238, 234)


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


def font_serif(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    idx = 1 if bold else 0
    return try_font(
        (
            "/System/Library/Fonts/Supplemental/Charter.ttc",
            "/Library/Fonts/Charter.ttc",
        ),
        size,
        index=idx,
    )


def font_sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    paths = (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ) if bold else (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
    )
    return try_font(paths, size, index=0)


def wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_w: int,
) -> list[str]:
    words = text.replace("\u2019", "'").split()
    if not words:
        return []
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def gradient_base() -> Image.Image:
    im = Image.new("RGB", (W, H), BG_MID)
    px = im.load()
    for y in range(H):
        t = y / max(1, H - 1)
        top = lerp_rgb(BG_TOP, BG_MID, clamp(y / (H * 0.45), 0, 1))
        if t > 0.45:
            tt = (t - 0.45) / 0.55
            c = lerp_rgb(BG_MID, BG_BOT, tt**0.85)
        else:
            c = top
        for x in range(W):
            px[x, y] = c
    return im


def soft_blobs(base_rgb: Image.Image) -> Image.Image:
    base = base_rgb.convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    spec = (
        (-120, -80, 480, 520, (*ACCENT_2, 22)),
        (620, 180, W + 140, 680, (*ACCENT, 18)),
        (80, 720, 520, H + 100, (*ACCENT_2, 14)),
        (W - 400, H - 420, W + 60, H + 40, (*ACCENT, 12)),
    )
    for x0, y0, x1, y1, fill in spec:
        d.ellipse((x0, y0, x1, y1), fill=fill)
    layer = layer.filter(ImageFilter.GaussianBlur(72))
    return Image.alpha_composite(base, layer)


def subtle_noise(im: Image.Image, amount: int = 2800) -> None:
    px = im.load()
    for _ in range(amount):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        r, g, b = px[x, y]
        n = random.randint(-5, 5)
        px[x, y] = (clamp(r + n, 0, 255), clamp(g + n, 0, 255), clamp(b + n, 0, 255))


def frame_rounded(draw: ImageDraw.ImageDraw, margin: int, radius: int, stroke: int = 1) -> None:
    draw.rounded_rectangle(
        (margin, margin, W - margin, H - margin),
        radius=radius,
        outline=(*ACCENT, 22),
        width=stroke,
    )


def rule_horizontal(draw: ImageDraw.ImageDraw, y: float, w: int, center_x: float) -> None:
    x0 = center_x - w / 2
    draw.line((x0, y, x0 + w, y), fill=(*ACCENT_2, 200), width=2)


def draw_centered_block(
    draw: ImageDraw.ImageDraw,
    lines: list[str],
    font: ImageFont.ImageFont,
    y_start: float,
    fill: tuple[int, int, int],
    line_gap: int,
) -> float:
    y = y_start
    for ln in lines:
        w = draw.textlength(ln, font=font)
        draw.text(((W - w) / 2, y), ln, font=font, fill=fill)
        bbox = draw.textbbox((0, 0), ln, font=font)
        y += bbox[3] - bbox[1] + line_gap
    return y


@dataclass
class EditorialCard:
    slug: str
    eyebrow: str
    kind: str  # quote | pillars | hero | band | bullets | cta | compare | statement
    lines: tuple[str, ...]
    extra: tuple[str, ...] = ()


def draw_card(card: EditorialCard) -> None:
    base = gradient_base()
    subtle_noise(base, 3200)
    base = soft_blobs(base)
    im = base.convert("RGBA")
    draw = ImageDraw.Draw(im)
    m = 72
    frame_rounded(draw, m, 28, 1)

    inner_w = W - m * 2 - 80
    cx = W / 2

    # eyebrow
    fe = font_sans(22, bold=True)
    eb = card.eyebrow.upper()
    tracking = draw.textlength(eb, font=fe)
    draw.text(((W - tracking) / 2, m + 36), eb, font=fe, fill=(*ACCENT_2,))
    rule_y = m + 36 + 28
    rule_horizontal(draw, rule_y + 8, min(tracking + 48, 420), cx)

    y0 = rule_y + 48

    if card.kind == "quote":
        fq = font_serif(46, bold=False)
        qlines = wrap_lines(draw, card.lines[0], fq, inner_w)
        y = y0 + 40
        for ln in qlines:
            wln = draw.textlength(ln, font=fq)
            draw.text(((W - wln) / 2, y), ln, font=fq, fill=TEXT)
            bb = draw.textbbox((0, 0), ln, font=fq)
            y += bb[3] - bb[1] + 14
        if card.extra:
            fs = font_sans(26, bold=False)
            for ex in card.extra:
                wln = draw.textlength(ex, font=fs)
                draw.text(((W - wln) / 2, y + 36), ex, font=fs, fill=TEXT_MUTED)
                y += 40

    elif card.kind == "pillars":
        ft = font_serif(52, bold=True)
        title_lines = wrap_lines(draw, card.lines[0], ft, inner_w)
        y = y0 + 20
        for ln in title_lines:
            wln = draw.textlength(ln, font=ft)
            draw.text(((W - wln) / 2, y), ln, font=ft, fill=ACCENT)
            bb = draw.textbbox((0, 0), ln, font=ft)
            y += bb[3] - bb[1] + 8
        y += 48
        fnum = font_sans(24, bold=True)
        fbody = font_sans(30, bold=False)
        left = m + 56
        for i, block in enumerate(card.extra, start=1):
            num = f"{i:02d}"
            draw.text((left, y), num, font=fnum, fill=ACCENT_2)
            blines = wrap_lines(draw, block, fbody, inner_w - 80)
            yy = y
            for j, ln in enumerate(blines):
                draw.text((left + 72, yy), ln, font=fbody, fill=TEXT if j == 0 else TEXT_MUTED)
                bb = draw.textbbox((0, 0), ln, font=fbody)
                yy += bb[3] - bb[1] + 6
            y = yy + 40
            if i < len(card.extra):
                draw.line((left + 64, y - 16, W - m - 56, y - 16), fill=(*ACCENT, 35), width=1)

    elif card.kind == "hero":
        fh = font_serif(64, bold=True)
        hlines = wrap_lines(draw, card.lines[0], fh, inner_w)
        y = y0 + 60
        y = draw_centered_block(draw, hlines, fh, y, ACCENT, 4)
        for i, para in enumerate(card.extra):
            if i == 0 and len(para) < 36:
                fs = font_serif(48, bold=True)
                gap = 28
                fill = ACCENT
            else:
                fs = font_sans(31, bold=False)
                gap = 36 if i == 0 else 32
                fill = TEXT_MUTED if i > 0 else TEXT
            plines = wrap_lines(draw, para, fs, inner_w)
            y += gap
            y = draw_centered_block(draw, plines, fs, y, fill, 10)

    elif card.kind == "band":
        band_w = 10
        xb = m + 44
        draw.rounded_rectangle((xb, y0 + 20, xb + band_w, H - m - 120), radius=5, fill=ACCENT_2)
        left = xb + band_w + 48
        ft = font_serif(44, bold=True)
        tlines = wrap_lines(draw, card.lines[0], ft, inner_w - 60)
        y = y0 + 24
        for ln in tlines:
            draw.text((left, y), ln, font=ft, fill=ACCENT)
            bb = draw.textbbox((0, 0), ln, font=ft)
            y += bb[3] - bb[1] + 6
        fs = font_sans(30, bold=False)
        for para in card.extra:
            plines = wrap_lines(draw, para, fs, inner_w - 60)
            y += 32
            for ln in plines:
                draw.text((left, y), ln, font=fs, fill=TEXT_MUTED)
                bb = draw.textbbox((0, 0), ln, font=fs)
                y += bb[3] - bb[1] + 8

    elif card.kind == "bullets":
        ft = font_serif(48, bold=True)
        tlines = wrap_lines(draw, card.lines[0], ft, inner_w)
        y = y0 + 30
        for ln in tlines:
            wln = draw.textlength(ln, font=ft)
            draw.text(((W - wln) / 2, y), ln, font=ft, fill=ACCENT)
            bb = draw.textbbox((0, 0), ln, font=ft)
            y += bb[3] - bb[1] + 6
        y += 40
        fb = font_sans(29, bold=False)
        left = m + 88
        for item in card.extra:
            cy = y + 12
            r = 7
            draw.ellipse((left - 40, cy, left - 40 + 2 * r, cy + 2 * r), fill=ACCENT_2)
            bl = wrap_lines(draw, item, fb, inner_w - 40)
            yy = y
            for ln in bl:
                draw.text((left, yy), ln, font=fb, fill=TEXT)
                bb = draw.textbbox((0, 0), ln, font=fb)
                yy += bb[3] - bb[1] + 8
            y = yy + 28

    elif card.kind == "cta":
        ft = font_serif(50, bold=True)
        tlines = wrap_lines(draw, card.lines[0], ft, inner_w)
        y = y0 + 80
        y = draw_centered_block(draw, tlines, ft, y, ACCENT, 6)
        fs = font_sans(31, bold=False)
        for para in card.extra:
            plines = wrap_lines(draw, para, fs, inner_w)
            y += 40
            y = draw_centered_block(draw, plines, fs, y, TEXT, 12)

    elif card.kind == "compare":
        fs = font_sans(26, bold=True)
        draw.text((m + 56, y0 + 30), "МИФ", font=fs, fill=ACCENT_2)
        fm = font_sans(30, bold=False)
        mlines = wrap_lines(draw, card.lines[0], fm, inner_w)
        y = y0 + 70
        for ln in mlines:
            draw.text((m + 56, y), ln, font=fm, fill=TEXT_MUTED)
            bb = draw.textbbox((0, 0), ln, font=fm)
            y += bb[3] - bb[1] + 8
        y += 36
        draw.text((m + 56, y), "КАК ЕСТЬ", font=fs, fill=ACCENT_2)
        y += 44
        tlines = wrap_lines(draw, card.extra[0], font_sans(32, bold=False), inner_w)
        fk = font_sans(32, bold=False)
        for ln in tlines:
            draw.text((m + 56, y), ln, font=fk, fill=TEXT)
            bb = draw.textbbox((0, 0), ln, font=fk)
            y += bb[3] - bb[1] + 10

    elif card.kind == "statement":
        fs = font_serif(52, bold=False)
        slines = wrap_lines(draw, card.lines[0], fs, inner_w)
        y = y0 + 100
        y = draw_centered_block(draw, slines, fs, y, TEXT, 16)
        if card.extra:
            fb = font_sans(28, bold=False)
            for ex in card.extra:
                el = wrap_lines(draw, ex, fb, inner_w)
                y += 48
                y = draw_centered_block(draw, el, fb, y, TEXT_MUTED, 10)

    # footer
    fk = font_sans(22, bold=False)
    foot = "osteo_vibe · Москва"
    fw = draw.textlength(foot, font=fk)
    draw.text(((W - fw) / 2, H - m - 52), foot, font=fk, fill=(*ACCENT, 200))

    out = OUT / f"{card.slug}.png"
    im.convert("RGB").save(out, format="PNG", optimize=True)
    print("wrote", out)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cards = [
        EditorialCard(
            "ed01-signal",
            "osteo_vibe",
            "quote",
            (
                "«Боль — это сигнал. Задача не задушить его таблеткой на автопилоте, а услышать язык тела.»",
            ),
            ("Мягкая остеопатия без рывков и давления.",),
        ),
        EditorialCard(
            "ed02-pillars",
            "приём",
            "pillars",
            ("Три опоры сеанса",),
            (
                "Диалог: история, привычки, что важно именно вам.",
                "Оценка: мягко, без спешки и «диагноза за минуту».",
                "Работа: в комфортном темпе, с уважением к порогу тела.",
            ),
        ),
        EditorialCard(
            "ed03-softness",
            "подход",
            "hero",
            ("Мягкость — не слабость,",),
            (
                "это точность.",
                "Нервная система учится отпускать напряжение там, где чувствует безопасность — не там, где её форсируют.",
            ),
        ),
        EditorialCard(
            "ed04-safety",
            "нервная система",
            "band",
            ("Сначала безопасность — потом изменение",),
            (
                "Когда тело в тревоге, оно сжимается. Бережный ритм сеанса даёт возможность выдохнуть глубже — без морали про «расслабься просто».",
            ),
        ),
        EditorialCard(
            "ed05-first",
            "первый визит",
            "bullets",
            ("Можно прийти без идеального запроса",),
            (
                "Напишите одним предложением, что беспокоит и как давно.",
                "На месте разберём картину и подстроим формат под ваш день.",
                "Резких техник и «щелчков ради щелчка» не будет — только мягкая работа.",
            ),
        ),
        EditorialCard(
            "ed06-cta",
            "запись",
            "cta",
            ("Один шаг без перфекционизма",),
            (
                "Сообщение в директ или кнопка на сайте — достаточно, чтобы начать.",
                "Я подберу окно и коротко расскажу, как пройдёт первый приём.",
            ),
        ),
        EditorialCard(
            "ed07-myth",
            "миф и правда",
            "compare",
            ("«Надо потерпеть — все через это проходят».",),
            extra=(
                "Терпение к себе — да. Игнор сигнала годами — дороже компенсациями, сном и настроением.",
            ),
        ),
        EditorialCard(
            "ed08-memory",
            "тело",
            "statement",
            (
                "Тело помнит то, что сознание давно отпустило: старую травму, привычную позу, фон стресса.",
            ),
            ("Остеопатия помогает разобрать это бережно — не «ломая», а поддерживая ритм тканей.",),
        ),
        EditorialCard(
            "ed09-screen",
            "офис",
            "quote",
            (
                "«Экран не один виноват — но шея и плечи платят за часы неподвижности. Замечать это — уже забота.»",
            ),
            ("Мягкая работа с шеей и осанкой возвращает ощущение лёгкости — без геройства.",),
        ),
        EditorialCard(
            "ed10-massage",
            "глубже симптома",
            "hero",
            ("Массаж снимает следствие.",),
            (
                "Остеопатия ищет логику перегруза.",
                "Это не «что лучше» — это разные слои помощи. Если хотите бережности без давления, вам сюда.",
            ),
        ),
    ]
    for c in cards:
        draw_card(c)


if __name__ == "__main__":
    main()
