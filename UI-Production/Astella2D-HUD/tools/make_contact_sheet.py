#!/usr/bin/env python3
"""Builds Preview-CharacterIcons-12Sheet.png for visual QA of all 12 icons x 3 styles + small sizes."""
import json
import os
from PIL import Image, ImageDraw, ImageFont

PROD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ICONS_DIR = os.path.join(PROD_DIR, "Icons")
PNG_DIR = os.path.join(ICONS_DIR, "PNG")
manifest = json.load(open(os.path.join(PROD_DIR, "manifest.json"), "r", encoding="utf-8"))

icons = manifest["icons"]
cols = 4
rows = 3
cell_w = 340
cell_h = 190
pad_x = 24
pad_y = 66
W = pad_x * 2 + cols * cell_w
H = pad_y + rows * cell_h + 24

canvas = Image.new("RGBA", (W, H), (14, 18, 30, 255))
draw = ImageDraw.Draw(canvas)

def get_font(sz):
    for fp in [
        r"C:\Windows\Fonts\malgunbd.ttf",
        r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, sz)
    return ImageFont.load_default()

f_title = get_font(22)
f_name = get_font(15)
f_sub = get_font(11)

draw.text((pad_x, 18), "ASTELLA 2D — 12 Character Emblem Icons QA Sheet (G2 Tile · Prism Crest · Pure Symbol · 48/24px)", fill=(238, 244, 255, 255), font=f_title)

for idx, ic in enumerate(icons):
    r = idx // cols
    c = idx % cols
    x0 = pad_x + c * cell_w
    y0 = pad_y + r * cell_h

    # Card background
    draw.rounded_rectangle([x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6], radius=10, fill=(22, 29, 48, 255), outline=(56, 70, 104, 255), width=1)
    # Header label
    draw.text((x0 + 18, y0 + 14), f"{ic['num']} {ic['ko']} ({ic['roleKo']})", fill=(244, 248, 255, 255), font=f_name)
    draw.text((x0 + 18, y0 + 35), ic["weaponKo"], fill=(154, 172, 206, 255), font=f_sub)

    slug = ic["slug"]
    im_g2 = Image.open(os.path.join(PNG_DIR, "128", f"{slug}.png")).convert("RGBA").resize((84, 84), Image.LANCZOS)
    im_pr = Image.open(os.path.join(PNG_DIR, "prism_128", f"{slug}.png")).convert("RGBA").resize((84, 84), Image.LANCZOS)
    im_sy = Image.open(os.path.join(PNG_DIR, "symbol_128", f"{slug}.png")).convert("RGBA").resize((72, 72), Image.LANCZOS)
    im_48 = Image.open(os.path.join(PNG_DIR, "48", f"{slug}.png")).convert("RGBA").resize((36, 36), Image.LANCZOS)
    im_24 = Image.open(os.path.join(PNG_DIR, "48", f"{slug}.png")).convert("RGBA").resize((22, 22), Image.LANCZOS)

    # Dark preview well
    draw.rounded_rectangle([x0 + 16, y0 + 56, x0 + cell_w - 16, y0 + 166], radius=8, fill=(11, 14, 24, 255), outline=(40, 50, 76, 255), width=1)

    canvas.alpha_composite(im_g2, (x0 + 24, y0 + 66))
    canvas.alpha_composite(im_pr, (x0 + 116, y0 + 66))
    canvas.alpha_composite(im_sy, (x0 + 208, y0 + 72))
    canvas.alpha_composite(im_48, (x0 + 286, y0 + 66))
    canvas.alpha_composite(im_24, (x0 + 293, y0 + 114))

    draw.text((x0 + 48, y0 + 151), "G2", fill=(154, 172, 206, 255), font=f_sub)
    draw.text((x0 + 140, y0 + 151), "Prism", fill=(154, 172, 206, 255), font=f_sub)
    draw.text((x0 + 226, y0 + 151), "Pure", fill=(154, 172, 206, 255), font=f_sub)
    draw.text((x0 + 288, y0 + 140), "22px", fill=(154, 172, 206, 255), font=f_sub)

out_path = os.path.join(ICONS_DIR, "Preview-CharacterIcons-12Sheet.png")
canvas.save(out_path, format="PNG", optimize=True)
print(f"Saved contact sheet: {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")
