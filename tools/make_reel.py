#!/usr/bin/env python3
"""Reel chữ chuyển động 1080x1920, 30 fps, phong cách CVTL.
Dùng: make_reel.py scenes.json out.mp4
scenes.json: [{"label": "...", "title": "...", "body": "...", "seconds": 4}, ...]
"""
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if cur and d.textlength(trial, font=f) > max_w:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        lines.append(cur)
    return lines


def background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / (H - 1)
        d.line([0, y, W, y], fill=(6 + int(2 * k), 18 + int(34 * k), 40 + int(54 * k)))
    for x in range(0, W, 80):
        d.line([x, 0, x, H], fill=(22, 40, 70))
    for y in range(0, H, 80):
        d.line([0, y, W, y], fill=(22, 40, 70))
    d.arc([76, 150, 126, 200], 40, 320, fill=(34, 211, 238), width=9)
    d.ellipse([120, 146, 136, 162], fill=(217, 255, 102))
    d.text((148, 152), "CVTL / 2026", font=font(BOLD, 44), fill=(255, 255, 255))
    return img


def text_layer(scene):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(BOLD, 30)
    label = scene["label"].upper()
    d.rounded_rectangle([76, 330, 76 + d.textlength(label, font=f) + 48, 390], radius=30, fill=(37, 99, 235))
    d.text((100, 343), label, font=f, fill=(255, 255, 255))
    y = 460
    ft = font(BOLD, 76)
    for line in wrap(d, scene["title"], ft, W - 180):
        d.text((76, y), line, font=ft, fill=(247, 250, 255))
        y += 92
    if scene.get("body"):
        fb = font(REG, 46)
        lines = wrap(d, scene["body"], fb, W - 232)
        top = y + 50
        bottom = top + 80 + 66 * len(lines)
        if bottom > 1560:  # chừa vùng nút và mô tả của Reel
            sys.exit(f"Chữ quá dài ở cảnh: {scene['title']}")
        d.rounded_rectangle([76, top, W - 76, bottom], radius=36, fill=(18, 66, 112), outline=(40, 150, 210), width=3)
        for i, line in enumerate(lines):
            d.text((116, top + 40 + 66 * i), line, font=fb, fill=(225, 238, 252))
    return layer


def main(spec, out):
    scenes = json.load(open(spec, encoding="utf-8"))
    base = background()
    total = sum(s["seconds"] for s in scenes)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-t", str(total),
           "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    done = 0
    for scene in scenes:
        layer = text_layer(scene)
        alpha = layer.getchannel("A")
        for i in range(int(scene["seconds"] * FPS)):
            k = min(1.0, i / 10)
            frame = base.copy()
            frame.paste(layer, (0, int((1 - k) * 60)), alpha.point(lambda a: int(a * k)))
            done += 1
            ImageDraw.Draw(frame).rectangle([0, 0, int(W * done / (total * FPS)), 10], fill=(217, 255, 102))
            proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg lỗi")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
