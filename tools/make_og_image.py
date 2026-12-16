#!/usr/bin/env python3
"""일주단톡방 카카오톡 공유용 OG 이미지 (1200x630) 생성 스크립트."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import os

W, H = 1200, 630
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "og-image.png")

FONT_DIR = "/workspace/downloads/kmong-product-2/assets/fonts"
F_BLACK = os.path.join(FONT_DIR, "NotoSansKR-900.ttf")
F_BOLD = os.path.join(FONT_DIR, "NotoSansKR-700.ttf")
F_MED = os.path.join(FONT_DIR, "NotoSansKR-500.ttf")
F_REG = os.path.join(FONT_DIR, "NotoSansKR-400.ttf")
F_SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def hex2rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

PAPER = hex2rgb("F7EEDB")
PAPER2 = hex2rgb("EFE1C4")
CARD = hex2rgb("FFFCF5")
CARD2 = hex2rgb("F7EFDD")
INK = hex2rgb("231A12")
INK_SOFT = hex2rgb("7A6853")
LINE = hex2rgb("E0CFAE")
GOLD = hex2rgb("B08124")
GOLD_DEEP = hex2rgb("8C6216")
GOLD_BRIGHT = hex2rgb("D9A93A")
SEAL = hex2rgb("C13E2B")
BAR = hex2rgb("241C16")
BAR_FG = hex2rgb("FAF3E3")
CHAT_A = hex2rgb("F6E7C3")
BUBBLE = hex2rgb("FFFDF8")

img = Image.new("RGBA", (W, H), PAPER + (255,))

# ---- 부드러운 금빛/붉은빛 배경 글로우 ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def add_glow(center, radius, color, strength):
    cx, cy = center
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    arr = np.array(img).astype(np.float32)
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - a) + color[i] * a
    img.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"))

add_glow((1010, -40), 560, hex2rgb("E2B545"), 0.24)
add_glow((40, 660), 470, SEAL, 0.10)

draw = ImageDraw.Draw(img)

# ---- 은은한 종이 점 패턴 ----
dot_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(dot_layer)
for py in range(0, H, 22):
    for px in range(0, W, 22):
        dd.ellipse((px, py, px + 2, py + 2), fill=(120, 85, 30, 14))
img.alpha_composite(dot_layer)
draw = ImageDraw.Draw(img)

# ---- 이중 부적 테두리 ----
draw.rounded_rectangle((22, 22, W - 22, H - 22), radius=34, outline=GOLD + (255,), width=3)
draw.rounded_rectangle((36, 36, W - 36, H - 36), radius=26, outline=(184, 137, 43, 90), width=2)

# ---- 왼쪽 텍스트 블록 ----
# eyebrow pill
f_eye = font(F_BLACK, 21)
eye = "사주 역할극 단톡방 · 무료 체험"
ew = draw.textlength(eye, font=f_eye)
pill_box = (70, 60, 70 + ew + 40, 102)
draw.rounded_rectangle(pill_box, radius=21, fill=(244, 227, 184, 255), outline=GOLD_BRIGHT + (255,), width=2)
draw.text((70 + 20, 60 + 21), eye, font=f_eye, fill=GOLD_DEEP, anchor="lm")

# 제목 "일주단톡방" + '단톡방' 금빛 하이라이트
f_title = font(F_BLACK, 112)
title = "일주단톡방"
tx, ty = 66, 238  # baseline
prefix_w = draw.textlength("일주", font=f_title)
full_w = draw.textlength(title, font=f_title)
hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(hl)
hd.rounded_rectangle((tx + prefix_w - 4, ty - 40, tx + full_w + 6, ty + 10), radius=10, fill=GOLD_BRIGHT + (110,))
img.alpha_composite(hl)
draw = ImageDraw.Draw(img)
draw.text((tx, ty), title, font=f_title, fill=INK, anchor="ls")

# 서브타이틀
f_sub = font(F_BOLD, 30)
draw.text((70, 288), "친구 생년월일만 넣으면, 우리 단톡방이", font=f_sub, fill=(74, 59, 43, 255), anchor="ls")
draw.text((70, 334), "어떤 방인지 10초 만에 역할극 카드로!", font=f_sub, fill=(74, 59, 43, 255), anchor="ls")

# 기능 칩
def chip(x, y, text, f):
    w = draw.textlength(text, font=f) + 34
    draw.rounded_rectangle((x, y, x + w, y + 40), radius=20, fill=CARD + (255,), outline=LINE + (255,), width=2)
    draw.text((x + 17, y + 20), text, font=f, fill=(91, 70, 48, 255), anchor="lm")
    return w

f_chip = font(F_BOLD, 19)
cw1 = chip(70, 372, "✓ 60갑자 일주 정밀 계산", f_chip)
cw2 = chip(70 + cw1 + 10, 372, "✓ 무료 역할극 카드", f_chip)
chip(70, 422, "✓ 카톡 링크로 친구 초대 · 방 이어쓰기", f_chip)

# 하단 CTA 말풍선
f_cta = font(F_BLACK, 23)
cta = "카톡방에 링크 던지고 같이 해보세요!"
cta_w = draw.textlength(cta, font=f_cta)
draw.rounded_rectangle((70, 520, 70 + cta_w + 52, 580), radius=30, fill=BAR + (255,))
draw.text((70 + 26, 550), cta, font=f_cta, fill=BAR_FG, anchor="lm")

# ---- 오른쪽: 단톡방 미리보기 카드 ----
CX, CY, CW, CH = 742, 80, 392, 478
# 카드 그림자
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.rounded_rectangle((CX + 2, CY + 12, CX + CW + 2, CY + CH + 12), radius=28, fill=(90, 60, 20, 90))
shadow = shadow.filter(ImageFilter.GaussianBlur(16))
img.alpha_composite(shadow)
draw = ImageDraw.Draw(img)

# 카드 본체
draw.rounded_rectangle((CX, CY, CX + CW, CY + CH), radius=28, fill=CARD + (255,), outline=LINE + (255,), width=2)

TOP_H = 64
# 상단 바 (위쪽 모서리만 둥글게)
draw.rounded_rectangle((CX, CY, CX + CW, CY + TOP_H), radius=26, fill=BAR + (255,), corners=(True, True, False, False))
f_top = font(F_BLACK, 19)
f_top_sub = font(F_MED, 12)
draw.text((CX + CW / 2, CY + 23), "정훈·태오·수빈 외 1명", font=f_top, fill=BAR_FG, anchor="mm")
draw.text((CX + CW / 2, CY + 45), "새싹 수다방 · 주말 여행", font=f_top_sub, fill=(216, 199, 172, 255), anchor="mm")

# 채팅 영역 + 점 패턴 (아래 모서리만 둥글게)
BODY_TOP = CY + TOP_H
BODY_BOT = CY + CH - 46
chat_mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(chat_mask).rounded_rectangle((CX + 2, BODY_TOP, CX + CW - 2, BODY_BOT), radius=20, corners=(False, False, True, True), fill=255)
chat_layer = Image.new("RGBA", (W, H), CHAT_A + (255,))
cd = ImageDraw.Draw(chat_layer)
for py in range(BODY_TOP, BODY_BOT, 18):
    for px in range(CX + 6, CX + CW - 4, 18):
        cd.ellipse((px, py, px + 2, py + 2), fill=(120, 85, 30, 34))
img.paste(chat_layer, (0, 0), chat_mask)
draw = ImageDraw.Draw(img)

# 날짜 pill
f_day = font(F_BOLD, 13)
day = "오늘 오후 8:12"
dw = draw.textlength(day, font=f_day) + 26
draw.rounded_rectangle((CX + CW / 2 - dw / 2, BODY_TOP + 10, CX + CW / 2 + dw / 2, BODY_TOP + 34), radius=12, fill=(60, 40, 15, 22))
draw.text((CX + CW / 2, BODY_TOP + 22), day, font=f_day, fill=INK_SOFT, anchor="mm")

# 메시지 그리기
EL = {
    "목": (hex2rgb("DCEFE2"), hex2rgb("1C6A44"), hex2rgb("2E8B5B")),
    "화": (hex2rgb("FCE4DD"), hex2rgb("B23A26"), hex2rgb("D2482F")),
    "토": (hex2rgb("F7ECCC"), hex2rgb("86620F"), hex2rgb("C29422")),
    "금": (hex2rgb("ECEEF3"), hex2rgb("535A6B"), hex2rgb("7D8496")),
    "수": (hex2rgb("DFE7F6"), hex2rgb("26417C"), hex2rgb("3A62B0")),
}

f_name = font(F_BOLD, 15)
f_msg = font(F_MED, 16)

def wrap(text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines

def draw_message(y, avatar_char, name, text, el):
    bg, ink, deep = EL[el]
    ax, d = CX + 20, 40
    draw.ellipse((ax, y + 2, ax + d, y + 2 + d), fill=bg, outline=deep, width=2)
    f_av = font(F_BLACK, 20)
    draw.text((ax + d / 2, y + 2 + d / 2), avatar_char, font=f_av, fill=ink, anchor="mm")
    nx = ax + d + 10
    draw.text((nx, y + 12), name, font=f_name, fill=INK, anchor="ls")
    maxw = 236
    lines = wrap(text, f_msg, maxw)
    bw = max(draw.textlength(l, font=f_msg) for l in lines) + 26
    bh = len(lines) * 24 + 16
    by = y + 20
    draw.rounded_rectangle((nx, by, nx + bw, by + bh), radius=14, fill=BUBBLE + (255,), outline=LINE + (255,), width=1, corners=(False, True, True, True))
    for i, ln in enumerate(lines):
        draw.text((nx + 13, by + 10 + i * 24), ln, font=f_msg, fill=INK, anchor="la")
    return by + bh + 14

y = BODY_TOP + 46
y = draw_message(y, "壬", "정훈 · 임신(壬申)", "강릉 어때? 기차 타고 2시간이면 감", "수")
y = draw_message(y, "庚", "태오 · 경오(庚午)", "지금 안 잡으면 주말에 다 나감!!", "금")
y = draw_message(y, "乙", "수빈 · 을해(乙亥)", "ㅋㅋㅋ 총무는 역시 정훈 ㅋㅋ", "목")
y = draw_message(y, "丁", "유진 · 정묘(丁卯)", "토요일 아침 9시까지 역 앞!", "화")

# 카드 하단 푸터
draw.rounded_rectangle((CX, BODY_BOT, CX + CW, CY + CH), radius=26, fill=CARD + (255,), corners=(False, False, True, True))
f_foot = font(F_MED, 12)
draw.text((CX + CW / 2 - 34, BODY_BOT + 23), "일주단톡방 · 재미로 보는 사주 역할극", font=f_foot, fill=INK_SOFT, anchor="mm")
draw.rounded_rectangle((CX, CY, CX + CW, CY + CH), radius=28, outline=LINE + (255,), width=2)

# ---- 붉은 부적 도장 (一週) ----
seal = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
sdraw = ImageDraw.Draw(seal)
sdraw.rounded_rectangle((12, 12, 138, 138), radius=18, fill=SEAL + (255,))
sdraw.rounded_rectangle((22, 22, 128, 128), radius=10, outline=(250, 243, 227, 190), width=2)
f_seal = font(F_SERIF, 40)
sdraw.text((75, 52), "一", font=f_seal, fill=BAR_FG, anchor="mm")
sdraw.text((75, 100), "週", font=f_seal, fill=BAR_FG, anchor="mm")
seal = seal.rotate(-8, resample=Image.BICUBIC, expand=False)
img.alpha_composite(seal, (CX + CW - 112, CY + CH - 96))

# 저장
img = img.convert("RGB")
img.save(OUT, "PNG", optimize=True)
print("saved", os.path.abspath(OUT), img.size)
