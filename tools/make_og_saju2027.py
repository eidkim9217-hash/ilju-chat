#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2027 정미년 신년운세 + 1:1 궁합 — 카톡/OG 공유 이미지 (1200x630), 한지·먹색 판."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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


PAPER = hx("f6f0e4")
PAPER2 = hx("efe8d9")
INK = hx("201c17")
INK2 = hx("413a30")
MUTED = hx("8b7c67")
RULE = hx("b3a893")
SEAL = hx("a3352b")
EL = {"목": hx("476b53"), "화": hx("9c4136"), "토": hx("8a682f"), "금": hx("5a6371"), "수": hx("33506f")}

img = Image.new("RGBA", (W, H), PAPER + (255,))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def wash(center, radius, color, strength):
    cx, cy = center
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    arr = np.array(img).astype(np.float32)
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - a) + color[i] * a
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"))


wash((600, -160), 760, (255, 255, 255), 0.55)
wash((1150, 660), 420, SEAL, 0.05)

# 한지 결
grain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(grain)
for py in range(0, H, 6):
    gd.line((0, py, W, py), fill=(32, 28, 23, 8), width=1)
for px in range(0, W, 9):
    gd.line((px, 0, px, H), fill=(32, 28, 23, 5), width=1)
img.alpha_composite(grain)
draw = ImageDraw.Draw(img)

# 이중 테
draw.rectangle((30, 30, W - 30, H - 30), outline=INK + (205,), width=3)
draw.rectangle((42, 42, W - 42, H - 42), outline=RULE + (150,), width=1)

# 낙관
seal = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
sd = ImageDraw.Draw(seal)
sd.rectangle((4, 4, 92, 92), fill=SEAL + (255,))
sd.rectangle((12, 12, 84, 84), outline=(248, 240, 224, 200), width=2)
f_seal = font(F_SERIF, 26)
sd.text((48, 32), "丁", font=f_seal, fill=(248, 240, 224, 255), anchor="mm")
sd.text((48, 68), "未", font=f_seal, fill=(248, 240, 224, 255), anchor="mm")
seal = seal.rotate(-4, resample=Image.BICUBIC, expand=False)
img.alpha_composite(seal, (86, 56))
draw = ImageDraw.Draw(img)


def faux_bold(x, y, text, f, fill, anchor="ls", weight=1):
    """명조는 굵은 자리가 없으니 살짝 겹쳐 그려 무게를 준다."""
    for dx in range(weight):
        for dy in range(weight):
            draw.text((x + dx * 0.8, y + dy * 0.8), text, font=f, fill=fill, anchor=anchor)


# 표제
draw.text((196, 104), "2027 丁未年 · 四柱", font=font(F_BOLD, 18), fill=MUTED, anchor="lm")

f_title = font(F_SERIF, 54)
faux_bold(88, 212, "2027 정미년", f_title, INK)
faux_bold(88, 274, "신년운세", f_title, SEAL)
tw = draw.textlength("신년운세", font=f_title)
faux_bold(88 + tw + 20, 274, "· 1:1 궁합", font(F_SERIF, 36), INK2)

draw.text((90, 324), "당신의 여덟 글자를 읽습니다.", font=font(F_MED, 23), fill=INK2, anchor="ls")
draw.text((90, 356), "원국표 · 오행의 균형 · 열두 달의 흐름 · 속마음 궁합", font=font(F_MED, 18), fill=MUTED, anchor="ls")

# 한 줄 목록
lines = ["元局  사주 원국표", "五行  다섯 기운의 균형", "歲運  2027년 열두 달"]
fy = 398
for ln in lines:
    head, rest = ln.split("  ")
    draw.text((92, fy), head, font=font(F_SERIF, 16), fill=SEAL, anchor="ls")
    draw.text((158, fy), rest, font=font(F_MED, 16), fill=INK2, anchor="ls")
    fy += 28

# 결제 한 줄
draw.text((90, 508), "990원 전체 풀이 — 시제품 기간에는 결제 없이 열립니다", font=font(F_MED, 16), fill=MUTED, anchor="ls")

# ── 오른쪽: 원국 ──
CX, CY, CW, CH = 716, 132, 402, 344
draw.rectangle((CX, CY, CX + CW, CY + CH), outline=RULE + (170,), width=1)
draw.text((CX + CW / 2, CY + 36), "일주 임신(壬申) · 일간 임수(壬)", font=font(F_MED, 19), fill=INK, anchor="mm")
draw.text((CX + CW / 2, CY + 62), "1993.02.20 사시 · 닭띠(계유년)", font=font(F_MED, 14), fill=MUTED, anchor="mm")

pillars = [("년주", "계", "유", "수"), ("월주", "갑", "인", "목"), ("일주", "임", "신", "수"), ("시주", "을", "사", "목")]
bw, gap = 82, 10
sx = CX + (CW - (bw * 4 + gap * 3)) / 2
sy = CY + 88
f_gk = font(F_SERIF, 40)
f_gk2 = font(F_SERIF, 32)
f_lab = font(F_MED, 12)
draw.line((sx, sy, sx + bw * 4 + gap * 3, sy), fill=INK + (150,), width=2)
for i, (lab, st, br, el) in enumerate(pillars):
    x = sx + i * (bw + gap)
    if i:
        draw.line((x - gap / 2, sy, x - gap / 2, sy + 156), fill=RULE + (110,), width=1)
    draw.text((x + bw / 2, sy + 20), lab, font=f_lab, fill=MUTED, anchor="mm")
    draw.text((x + bw / 2, sy + 72), st, font=f_gk, fill=EL[el], anchor="mm")
    draw.text((x + bw / 2, sy + 126), br, font=f_gk2, fill=INK, anchor="mm")
draw.line((sx, sy + 156, sx + bw * 4 + gap * 3, sy + 156), fill=INK + (120,), width=1)

# 총평 한 줄
quote = "丁 정재와 未 정관이 함께 들어와, 돈과 책임을 한꺼번에 다루어야 하는 해입니다."
draw.line((CX + 26, CY + 268, CX + CW - 26, CY + 268), fill=RULE + (150,), width=1)
fq = font(F_SERIF, 17)
words = quote.split(" ")
rows, cur = [], ""
for wd in words:
    test = (cur + " " + wd).strip()
    if draw.textlength(test, font=fq) > CW - 56 and cur:
        rows.append(cur); cur = wd
    else:
        cur = test
rows.append(cur)
qy = CY + 296
for r in rows[:3]:
    draw.text((CX + CW / 2, qy), r, font=fq, fill=INK2, anchor="mm")
    qy += 26

# 고지
draw.text((W / 2, H - 80), "재미·참고용 · 생년월일시는 서버로 보내지 않습니다 · 정훈님의 AI 오피스",
          font=font(F_MED, 14), fill=MUTED, anchor="mm")
draw.text((W / 2, H - 56), "eidkim9217-hash.github.io/ilju-chat/saju-2027/", font=font(F_MED, 14), fill=INK2, anchor="mm")

img = img.convert("RGB")
img.save(OUT, "PNG", optimize=True)
print("saved", os.path.abspath(OUT), img.size)
