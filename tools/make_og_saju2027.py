#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2027 정미년 신년운세 + 1:1 궁합 — 카톡/OG 공유 이미지 (1200x630)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1200, 630
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "saju-2027", "og-image.png")

FONT_DIR = "/workspace/downloads/kmong-product-2/assets/fonts"
F_BLACK = os.path.join(FONT_DIR, "NotoSansKR-900.ttf")
F_BOLD = os.path.join(FONT_DIR, "NotoSansKR-700.ttf")
F_MED = os.path.join(FONT_DIR, "NotoSansKR-500.ttf")
F_SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def hx(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


BG = hx("0d0b08")
PANEL = hx("191510")
PANEL2 = hx("211b14")
INK = hx("f0e6d2")
INK2 = hx("cfc1a6")
MUTED = hx("9c8d74")
GOLD = hx("d4af37")
GOLD2 = hx("f0d27a")
SEAL = hx("b83a2a")
EL = {"목": hx("7fc79b"), "화": hx("e87762"), "토": hx("d8b46a"), "금": hx("d5dbe6"), "수": hx("7fa6dc")}

img = Image.new("RGBA", (W, H), BG + (255,))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def glow(center, radius, color, strength):
    cx, cy = center
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    arr = np.array(img).astype(np.float32)
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - a) + color[i] * a
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"))


glow((1080, -60), 620, GOLD, 0.30)
glow((20, 700), 520, SEAL, 0.20)

# 점 패턴
dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(dots)
for py in range(0, H, 24):
    for px in range(0, W, 24):
        dd.ellipse((px, py, px + 2, py + 2), fill=(212, 175, 55, 26))
img.alpha_composite(dots)
draw = ImageDraw.Draw(img)

# 테두리
draw.rounded_rectangle((24, 24, W - 24, H - 24), radius=30, outline=GOLD + (230,), width=3)
draw.rounded_rectangle((38, 38, W - 38, H - 38), radius=22, outline=(212, 175, 55, 90), width=1)

# 붉은 낙관
seal = Image.new("RGBA", (116, 116), (0, 0, 0, 0))
sd = ImageDraw.Draw(seal)
sd.rounded_rectangle((8, 8, 108, 108), radius=14, fill=SEAL + (255,))
sd.rounded_rectangle((16, 16, 100, 100), radius=7, outline=(248, 237, 215, 190), width=2)
f_seal = font(F_SERIF, 31)
sd.text((58, 39), "丁", font=f_seal, fill=(248, 237, 215, 255), anchor="mm")
sd.text((58, 79), "未", font=f_seal, fill=(248, 237, 215, 255), anchor="mm")
seal = seal.rotate(-7, resample=Image.BICUBIC, expand=False)
img.alpha_composite(seal, (80, 54))
draw = ImageDraw.Draw(img)

# eyebrow
f_eye = font(F_BOLD, 20)
draw.text((214, 112), "2027 丁未年 · 四柱八字", font=f_eye, fill=GOLD, anchor="lm")

# 제목
f_title = font(F_BLACK, 64)
draw.text((80, 214), "2027 정미년", font=f_title, fill=INK, anchor="ls")
draw.text((80, 290), "신년운세", font=f_title, fill=GOLD2, anchor="ls")
tw = draw.textlength("신년운세", font=f_title)
draw.text((80 + tw + 24, 290), "+ 1:1 궁합", font=f_title, fill=INK, anchor="ls")

f_sub = font(F_MED, 25)
draw.text((82, 356), "겉치레는 뺐습니다. 오직 당신의 원국만 봅니다.", font=f_sub, fill=INK2, anchor="ls")
f_sub2 = font(F_MED, 21)
draw.text((82, 396), "원국표 · 오행 밸런스 · 12개월 월운 · 속마음 궁합 — 로그인 없이 3초", font=f_sub2, fill=MUTED, anchor="ls")

# 기능 칩
def chip(x, y, text, f):
    w = draw.textlength(text, font=f) + 30
    draw.rounded_rectangle((x, y, x + w, y + 38), radius=19, fill=PANEL2 + (255,), outline=(212, 175, 55, 110), width=1)
    draw.text((x + 15, y + 19), text, font=f, fill=INK2, anchor="lm")
    return w


f_chip = font(F_BOLD, 18)
cw = chip(82, 428, "무료 원국표·총평", f_chip)
cw2 = chip(82 + cw + 10, 428, "부적 카드 PNG", f_chip)
chip(82 + cw + cw2 + 20, 428, "990원 풀 리포트", f_chip)

# 하단 CTA
f_cta = font(F_BLACK, 22)
cta = "eidkim9217-hash.github.io/ilju-chat/saju-2027/"
cwd = draw.textlength(cta, font=f_cta)
draw.rounded_rectangle((82, 500, 82 + cwd + 48, 558), radius=29, fill=(36, 28, 22, 255), outline=GOLD + (160,), width=1)
draw.text((82 + 24, 529), cta, font=f_cta, fill=GOLD2, anchor="lm")

# ── 오른쪽: 원국 카드 ──
CX, CY, CW, CH = 724, 104, 412, 430
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd2 = ImageDraw.Draw(sh)
sd2.rounded_rectangle((CX + 4, CY + 14, CX + CW + 4, CY + CH + 14), radius=26, fill=(0, 0, 0, 130))
sh = sh.filter(ImageFilter.GaussianBlur(18))
img.alpha_composite(sh)
draw = ImageDraw.Draw(img)
draw.rounded_rectangle((CX, CY, CX + CW, CY + CH), radius=26, fill=PANEL + (255,), outline=(212, 175, 55, 120), width=2)

f_cd = font(F_BOLD, 17)
draw.text((CX + CW / 2, CY + 32), "丁未年 · 임신(壬申)일주", font=f_cd, fill=GOLD, anchor="mm")
draw.text((CX + CW / 2, CY + 62), "1993.02.20 사시 · 닭띠(계유년)", font=font(F_MED, 15), fill=MUTED, anchor="mm")

pillars = [("년주", "계", "유", "목" if False else "수"), ("월주", "갑", "인", "목"), ("일주", "임", "신", "수"), ("시주", "을", "사", "목")]
bw, gap = 84, 12
sx = CX + (CW - (bw * 4 + gap * 3)) / 2
sy = CY + 82
f_gk = font(F_SERIF, 46)
f_gk2 = font(F_SERIF, 38)
f_lab = font(F_BOLD, 13)
for i, (lab, st, br, el) in enumerate(pillars):
    x = sx + i * (bw + gap)
    draw.rounded_rectangle((x, sy, x + bw, sy + 176), radius=12, fill=PANEL2 + (255,), outline=(212, 175, 55, 70), width=1)
    draw.text((x + bw / 2, sy + 20), lab, font=f_lab, fill=MUTED, anchor="mm")
    draw.text((x + bw / 2, sy + 78), st, font=f_gk, fill=INK, anchor="mm")
    draw.text((x + bw / 2, sy + 140), br, font=f_gk2, fill=INK2, anchor="mm")

# 미니 바 차트
base_y = CY + 366
draw.text((CX + 28, CY + 292), "2027 월운 리듬 (1~12월)", font=font(F_BOLD, 14), fill=MUTED, anchor="ls")
heights = [42, 30, 34, 66, 72, 58, 52, 36, 44, 34, 26, 38]
bwidth = 22
bgap = 9
startx = CX + 28
for i, h in enumerate(heights):
    x = startx + i * (bwidth + bgap)
    color = GOLD if i not in (4, 10) else (GOLD2 if i == 4 else SEAL)
    draw.rounded_rectangle((x, base_y - h, x + bwidth, base_y), radius=5, fill=color + (255,))
    draw.text((x + bwidth / 2, base_y + 16), str(i + 1), font=font(F_MED, 12), fill=MUTED, anchor="mm")

# 하단 고지
draw.text((W / 2, H - 52), "재미·참고용 · 생년월일시는 서버로 전송되지 않습니다 · 정훈님의 AI 오피스", font=font(F_MED, 17), fill=(140, 126, 104, 255), anchor="mm")

img = img.convert("RGB")
img.save(OUT, "PNG", optimize=True)
print("saved", os.path.abspath(OUT), img.size)
