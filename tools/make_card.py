#!/usr/bin/env python3
"""Thẻ ảnh 1080x1350 theo phong cách Page "Chạm Vào Tương Lai" (CVTL / 2026).
Dùng: make_card.py "TIÊU ĐỀ" "ý chính/phụ đề" "NHÃN CHUYÊN MỤC" out.png [--light] [--swipe] [--num N]
"""
import argparse
import math
import random
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

DARK = dict(top=(6, 18, 40), bot=(8, 52, 94), grid=(70, 95, 140, 70), arc=(40, 135, 205),
            dot=(34, 211, 238), title=(247, 250, 255), logo=(34, 211, 238), logo_dot=(217, 255, 102),
            logo_text=(255, 255, 255), box=(18, 66, 112), box_line=(40, 150, 210),
            box_text=(215, 232, 250), foot=(150, 190, 225), pill=(37, 99, 235), pill_text=(255, 255, 255))
LIGHT = dict(top=(248, 251, 255), bot=(232, 244, 253), grid=(150, 180, 215, 70), arc=(170, 205, 235),
             dot=(37, 99, 235), title=(15, 31, 61), logo=(37, 99, 235), logo_dot=(37, 99, 235),
             logo_text=(15, 31, 61), box=(219, 236, 252), box_line=(160, 195, 225),
             box_text=(20, 40, 70), foot=(80, 110, 150), pill=(37, 99, 235), pill_text=(255, 255, 255))
LIME = (217, 255, 102)


def wrap(d, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build(title, sub, pillar, out, light=False, swipe=False, num=None):
    c = LIGHT if light else DARK
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        k = y / (H - 1)
        col = tuple(int(c["top"][i] + (c["bot"][i] - c["top"][i]) * k) for i in range(3))
        for x in range(W):
            px[x, y] = col
    img = img.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    for gx in range(0, W, 80):  # lưới
        o.line([gx, 0, gx, H], fill=c["grid"], width=1)
    for gy in range(0, H, 80):
        o.line([0, gy, W, gy], fill=c["grid"], width=1)
    for r in (150, 225, 300):  # cung tròn đồng tâm góc phải trên
        o.arc([940 - r, 400 - r, 940 + r, 400 + r], 180, 360, fill=c["arc"], width=3)
    rnd = random.Random(7)
    for _ in range(26):  # chấm rải
        x, y = rnd.randint(10, W - 10), rnd.randint(150, H - 200)
        s = rnd.choice((3, 4, 5, 7))
        o.ellipse([x, y, x + s, y + s], fill=c["dot"])
    img = Image.alpha_composite(img, ov).convert("RGB")
    d = ImageDraw.Draw(img)

    # logo: vòng cung C + chấm + chữ
    d.arc([76, 70, 126, 120], 40, 320, fill=c["logo"], width=9)
    d.ellipse([120, 66, 136, 82], fill=c["logo_dot"])
    d.text((148, 72), "CVTL / 2026", font=ImageFont.truetype(BOLD, 44), fill=c["logo_text"])

    # nhãn chuyên mục
    ft = ImageFont.truetype(BOLD, 26)
    label = pillar.upper()
    tw = d.textlength(label, font=ft)
    d.rounded_rectangle([76, 216, 76 + tw + 44, 268], radius=26, fill=c["pill"])
    d.text((98, 227), label, font=ft, fill=c["pill_text"])

    # tiêu đề in hoa, tự giảm cỡ
    max_w = W - 152
    for size in (86, 78, 70, 62, 56):
        f = ImageFont.truetype(BOLD, size)
        lines = wrap(d, title.upper(), f, max_w)
        if len(lines) <= 5:
            break
    y = 350
    for ln in lines:
        d.text((76, y), ln, font=f, fill=c["title"])
        y += int(size * 1.15)

    # khung ý chính
    if sub:
        fs = ImageFont.truetype(REG, 38)
        slines = wrap(d, sub, fs, max_w - 80)[:4]
        top = max(y + 40, 780)
        h = 70 + 54 * len(slines)
        d.rounded_rectangle([76, top, W - 76, top + h], radius=36, fill=c["box"], outline=c["box_line"], width=3)
        yy = top + 36
        for ln in slines:
            d.text((116, yy), ln, font=fs, fill=c["box_text"])
            yy += 54

    # nút vuốt + chân thẻ
    if swipe:
        fb = ImageFont.truetype(BOLD, 28)
        t = "VUỐT ĐỂ XEM  >>"
        tw = d.textlength(t, font=fb)
        d.rounded_rectangle([76, 1160, 76 + tw + 44, 1214], radius=27, fill=LIME)
        d.text((98, 1172), t, font=fb, fill=(10, 20, 40))
    d.line([76, 1235, W - 76, 1235], fill=c["box_line"], width=2)
    d.text((76, 1256), "CHẠM VÀO TƯƠNG LAI 2026", font=ImageFont.truetype(BOLD, 24), fill=c["foot"])
    if num:
        d.text((W - 100, 1252), str(num), font=ImageFont.truetype(BOLD, 28), fill=c["dot"])
    img.save(out, "PNG", optimize=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("title"); p.add_argument("sub"); p.add_argument("pillar"); p.add_argument("out")
    p.add_argument("--light", action="store_true"); p.add_argument("--swipe", action="store_true")
    p.add_argument("--num", type=int)
    a = p.parse_args()
    build(a.title, a.sub, a.pillar, a.out, a.light, a.swipe, a.num)
