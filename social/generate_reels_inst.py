#!/usr/bin/env python3
"""Обложки Instagram Reels 1080×1920: триггер (крупно) + польза (ниже)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent / "reels"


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


def fit_block(
    draw: ImageDraw.ImageDraw, text: str, max_w: int, max_block_h: int, bold: bool, px_hi: int, px_lo: int
) -> tuple[list[str], ImageFont.ImageFont, int]:
    row_gap = 14
    for px in range(px_hi, px_lo - 1, -2):
        font = load_font(px, bold=bold)
        lines = wrap_to_width(draw, text, font, max_w)
        if not lines:
            continue
        heights = [
            draw.textbbox((0, 0), ln, font=font)[3] - draw.textbbox((0, 0), ln, font=font)[1] for ln in lines
        ]
        block = sum(heights) + row_gap * max(0, len(lines) - 1)
        if block <= max_block_h:
            return lines, font, row_gap
    font = load_font(px_lo, bold=bold)
    return wrap_to_width(draw, text, font, max_w), font, row_gap


def draw_shadow_text(draw: ImageDraw.ImageDraw, tx: float, ty: float, ln: str, font, fill_rgba: tuple[int, int, int, int]):
    for ox, oy in ((-2, -1), (-1, -2), (1, 2), (2, 1), (-1, 2), (2, -1)):
        draw.text((tx + ox, ty + oy), ln, fill=(0, 0, 0, 48), font=font)
    draw.text((tx, ty), ln, fill=fill_rgba, font=font)


def draw_card(bg_top, bg_bottom, trigger: str, benefit: str, filename: Path):
    im = Image.new("RGB", (W, H), bg_top)
    px = im.load()
    top = tuple(bg_top)
    bot = tuple(bg_bottom)

    def color_at_row(y):
        if y < H * 0.55:
            t = y / max(1.0, H * 0.55)
            return interpolate(top, tuple(int(ci * 0.82 + ti * 0.18) for ci, ti in zip(bot, top)), t**1.05)
        t = clamp((y - H * 0.55) / max(1.0, H * 0.45), 0, 1)
        return interpolate(tuple(int(ti * 0.55 + bi * 0.45) for ti, bi in zip(top, bot)), bot, t**0.9)

    for y in range(H):
        c = color_at_row(y)
        for x in range(W):
            px[x, y] = c

    draw = ImageDraw.Draw(im, "RGBA")
    pad_x = 56
    max_w = W - pad_x * 2
    # триггер — выше центра; польза — под ним
    trigger_max_h = int(H * 0.38)
    benefit_max_h = int(H * 0.26)
    trig_lines, font_trig, tg = fit_block(draw, trigger, max_w, trigger_max_h, True, 56, 34)
    ben_lines, font_ben, bg = fit_block(draw, benefit, max_w, benefit_max_h, False, 32, 22)

    trig_heights = [
        draw.textbbox((0, 0), ln, font=font_trig)[3] - draw.textbbox((0, 0), ln, font=font_trig)[1]
        for ln in trig_lines
    ]
    ben_heights = [
        draw.textbbox((0, 0), ln, font=font_ben)[3] - draw.textbbox((0, 0), ln, font=font_ben)[1]
        for ln in ben_lines
    ]
    block_trig = sum(trig_heights) + tg * max(0, len(trig_lines) - 1)
    block_ben = sum(ben_heights) + bg * max(0, len(ben_lines) - 1)
    gap_between = 36
    total = block_trig + gap_between + block_ben
    y0 = H * 0.36 - total / 2
    y = y0
    for ln, th in zip(trig_lines, trig_heights):
        bbox = draw.textbbox((0, 0), ln, font=font_trig)
        tw = bbox[2] - bbox[0]
        tx = (W - tw) / 2
        draw_shadow_text(draw, tx, y, ln, font_trig, (255, 255, 255, 255))
        y += th + tg
    y += gap_between - tg
    for ln, bh in zip(ben_lines, ben_heights):
        bbox = draw.textbbox((0, 0), ln, font=font_ben)
        tw = bbox[2] - bbox[0]
        tx = (W - tw) / 2
        draw_shadow_text(draw, tx, y, ln, font_ben, (255, 255, 255, 220))
        y += bh + bg

    font_k = load_font(24, bold=False)
    kicker = "osteo_vibe · Москва"
    kb = draw.textbbox((0, 0), kicker, font=font_k)
    kw = kb[2] - kb[0]
    ky = int(H - 120)
    draw.text(((W - kw) / 2, ky), kicker, fill=(255, 255, 255, 175), font=font_k)

    im.save(filename, format="PNG", optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cards = [
        (
            "Тянет поясницу с утра — и ты уже привыкла.",
            "Мягко снимаем защитный спазм и возвращаем подвижность без рывков.",
            (240, 244, 241),
            (47, 92, 78),
            "r06-poyas.png",
        ),
        (
            "Челюсть сжата даже во сне — тело не отпускает контроль.",
            "Бережная работа даёт нервной системе сигнал: можно расслабиться.",
            (247, 250, 248),
            (40, 70, 60),
            "r07-chellyust.png",
        ),
        (
            "Плечи к ушам, в календаре нет «отдохнуть».",
            "Разгружаем шею и плечи — дышать легче, голова спокойнее.",
            (235, 242, 236),
            (47, 85, 70),
            "r08-plechi.png",
        ),
        (
            "Таз «залип» после родов или спорта — это не только «в голове».",
            "Баланс таза и крестца — в комфортном темпе, без давления.",
            (242, 248, 244),
            (53, 95, 80),
            "r09-taz.png",
        ),
        (
            "Бессонница + тяжесть между лопатками — знакомо?",
            "Когда тело выходит из сжатия, отдых и сон часто становятся проще.",
            (230, 240, 234),
            (45, 88, 72),
            "r10-son.png",
        ),
        (
            "Прикус правят, а шея всё равно ноет — смотрим цепочку.",
            "Череп · шея · плечи: часть перегруза можно снять мягко.",
            (236, 244, 240),
            (42, 78, 64),
            "r11-prikus.png",
        ),
        (
            "«Уже привыкла к боли» — это не план на годы.",
            "Разбираем причину напряжения, а не только маскируем симптом.",
            (245, 249, 246),
            (48, 88, 74),
            "r12-privykla.png",
        ),
        (
            "Живот в коме от стресса, а тебе говорят «всё пройдёт».",
            "Работа с висцеральным напряжением и фасциями — бережно и внятно.",
            (232, 241, 235),
            (44, 82, 68),
            "r13-zhivot.png",
        ),
        (
            "Спорт без восстановления — тело копит тихий перегруз.",
            "Восстанавливаем ритм тканей и снимаем хронические компенсации.",
            (248, 252, 250),
            (50, 92, 76),
            "r14-sport.png",
        ),
        (
            "Зум с утра до вечера — первой платит шея.",
            "Меньше «тяжёлой головы»: мягкая работа с шеей и осанкой.",
            (238, 244, 240),
            (46, 86, 71),
            "r15-zoom.png",
        ),
    ]

    for trig, ben, c1, c2, fn in cards:
        path = OUT / fn
        draw_card(c1, c2, trig, ben, path)
        print("wrote", path)


if __name__ == "__main__":
    main()
