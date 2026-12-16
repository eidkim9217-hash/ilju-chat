#!/usr/bin/env python3
"""일주단톡방 음력표 생성기 — 한국천문연구원(KASI) 음양력 자료 → JS 배열.

`korean-lunar-calendar`(MIT, KASI 음양력 대조표 기반)의 연도별 비트필드를 읽어
1900~2050년 각 음력 연도의
  · 달별 대소월(29/30일),  · 윤달 번호,  · 윤달의 대소
를 한 개의 17비트 정수로 압축한 JS 배열을 만든다.

비트 배치
  bit 0..11  : 평달 1..12월 — 1이면 30일(큰달), 0이면 29일(작은달)
  bit 12     : 윤달의 크기 — 1이면 30일
  bit 13..16 : 윤달 번호 (0 = 그 해 윤달 없음)

사용:
  python3 tools/gen_lunar_data.py            # JS 배열만 출력
  python3 tools/gen_lunar_data.py --check    # index.html 안의 배열과 대조

기준: 음력 1900-01-01 = 양력 1900-01-31 (KASI).
같은 표를 tools/lunar_reference.py 가 테스트용 파이썬 참조 구현으로 함께 쓴다.

중국(lunar-python) 자료와는 62개 해에서 하루/윤달이 다르다. 표준시가
UTC+9(한국)와 UTC+8(중국)로 달라 합삭이 자정을 넘기는 해에 초하루가
하루 밀리고, 그 결과 윤달 자리까지 옮겨가기 때문이다(예: 2012년 한국 윤3월
· 중국 윤4월, 2017년 한국 윤5월 · 중국 윤6월). 이 앱은 한국 사용자용이므로
KASI 표를 쓴다.
"""
import argparse
import pathlib
import re
import sys

from korean_lunar_calendar import KoreanLunarCalendar as KLC

MIN_YEAR, MAX_YEAR = 1900, 2050
BASE_SOLAR = "1900-01-31"   # 음력 1900-01-01 의 양력 날짜
HTML = pathlib.Path(__file__).resolve().parent.parent / "index.html"


def year_value(year):
    v = KLC.KOREAN_LUNAR_DATA[year - KLC.KOREAN_LUNAR_BASE_YEAR]
    leap_month = (v >> 12) & 0xF
    months = [(v >> (12 - m)) & 1 for m in range(1, 13)]      # 1 = 30일
    leap_big = 1 if (v >> 16) & 1 else 0
    out = 0
    for idx, big in enumerate(months):
        if big:
            out |= 1 << idx
    out |= leap_big << 12
    out |= leap_month << 13
    return out


def build():
    return [year_value(y) for y in range(MIN_YEAR, MAX_YEAR + 1)]


def js_array(values, per_line=8):
    items = ["0x%05x" % v for v in values]
    lines = []
    for i in range(0, len(items), per_line):
        lines.append("  " + ", ".join(items[i:i + per_line]) + ",")
    return "\n".join(lines).rstrip(",")


def current_html_array():
    src = HTML.read_text(encoding="utf-8")
    m = re.search(r"const LUNAR_INFO = \[(.*?)\];", src, re.S)
    if not m:
        return None
    return [int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]+)", m.group(1))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="index.html 안의 배열과 대조")
    args = ap.parse_args()
    values = build()
    if args.check:
        have = current_html_array()
        if have is None:
            print("LUNAR_INFO 배열을 index.html 에서 찾지 못했습니다.")
            return 1
        if have != values:
            print(f"불일치: index.html {len(have)}개 / 기대 {len(values)}개")
            for i, (a, b) in enumerate(zip(have, values)):
                if a != b:
                    print(f"  첫 불일치 {MIN_YEAR + i}년: html 0x{a:05x} != 기대 0x{b:05x}")
                    break
            return 1
        print(f"OK — {len(values)}개 해({MIN_YEAR}~{MAX_YEAR}) 배열 일치")
        return 0
    print("const LUNAR_INFO = [   // %d~%d, 한국천문연구원(KASI) 음력" % (MIN_YEAR, MAX_YEAR))
    print(js_array(values))
    print("];")
    print("/* %d개 해, %.1f KB */" % (len(values), len(js_array(values)) / 1024))
    return 0


if __name__ == "__main__":
    sys.exit(main())
