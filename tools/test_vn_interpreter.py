#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""국제학교 한↔영 실시간 통역 웹앱 테스트 (V8 + 가벼운 DOM).

실제 페이지의 인라인 스크립트를 그대로 실행해 다음을 검증한다.
  A. 정적 검사   : 외부 리소스 0 · alert/confirm 미사용 · API 키 하드코딩 없음 · 허용된 fetch 대상만 · 한↔영 표기
  B. 데이터      : 용어집 138개 이상(한국어·English·약어) · 빠른 문구 16개 이상 · 상담 문장 31 · 톤 가이드
  C. 하이라이트  : 한국어·영어 숫자·날짜·금액·시간 강조 + 용어 자동 매칭 + HTML 이스케이프
  D. 화면 동작   : 언어 방향 전환(ko-en/en-ko) · 무료 번역(Google→MyMemory→미니앱 백엔드 폴백) · 실패/재시도
                   · 고정(pin) · 복사 · 삭제 · 빠른 문구 · 용어집 검색·범주·고유명사 추가/삭제
                   · 회의록 복사/다운로드/지우기 2단계 · 테마·글자 크기
                   · 고정밀 AI 모드(키 저장 동의·마스킹·비노출·gpt-4o-mini 호출·1줄 요약·키 삭제·오류)
                   · Web Speech API(지원 안 됨 안내 · 듣기 시작/결과/중지 · 방향 전환 재시작: ko-KR/en-US)
                   · 새로고침 유지 · 이전 한↔베 저장값 이어받기
"""
import base64
import json
import pathlib
import re
import sys

from py_mini_racer import MiniRacer

HERE = pathlib.Path(__file__).resolve().parent
DEPLOY_HTML = HERE.parent / "vn-interpreter" / "index.html"
MINI_HTML = HERE.parents[2] / "mini-apps" / "vn-interpreter" / "index.html"
MINI_APP_PY = HERE.parents[2] / "mini-apps" / "vn-interpreter" / "app.py"

sys.path.insert(0, str(HERE))
import test_saju_2027 as s2027  # noqa: E402  (V8 DOM SHIM 재사용)

SHIM = s2027.SHIM + r"""
/* ---------- 이 페이지용 확장 ---------- */
window.__fetchCalls = [];
window.__fetchPlan = [];
window.__copied = null;
window.__downloads = [];
window.__sr = null;

window.__setClipboard = function(){
  window.navigator.clipboard = { writeText: function(t){
    window.__copied = String(t);
    return __T('ok', true);
  }};
};
function __T(kind, v){
  function wrap(fn, arg){
    try { var r = fn(arg); return (r && typeof r.then === 'function') ? r : __T('ok', r); }
    catch(e){ return __T('err', e); }
  }
  return {
    then: function(onF){ if (kind === 'ok') return onF ? wrap(onF, v) : __T('ok', v); return __T('err', v); },
    'catch': function(onR){ if (kind === 'err') return onR ? wrap(onR, v) : __T('err', v); return __T('ok', v); }
  };
}
window.__resp = function(obj, ok, status){
  return { ok: ok === undefined ? true : ok, status: status || 200,
    json: function(){ return __T('ok', obj); },
    text: function(){ return __T('ok', typeof obj === 'string' ? obj : JSON.stringify(obj)); } };
};
window.__fetch = function(url, opts){
  window.__fetchCalls.push({url: String(url), method: (opts && opts.method) || 'GET',
    body: opts && opts.body ? String(opts.body) : '', headers: (opts && opts.headers) || {}});
  if (!window.__fetchPlan.length) return __T('err', new Error('no plan'));
  var n = window.__fetchPlan.shift();
  if (n && n.err) return __T('err', new Error(n.err));
  return __T('ok', window.__resp(n.body, n.ok, n.status));
};
window.__setFetch = function(plan){ window.__fetchPlan = plan.slice(); window.__fetchCalls = []; };
window.fetch = function(url, opts){ return window.__fetch(url, opts); };

window.Blob = function(parts){ this.parts = parts; this.size = String(parts.join('')).length; };
window.URL = window.URL || {};
window.URL.createObjectURL = function(b){ window.__lastBlobText = String(b.parts.join('')); return 'blob:test'; };
window.URL.revokeObjectURL = function(){};
El.prototype.click = function(){
  this._fire('click');
  if (this.tag === 'a') window.__downloads.push({download: this.getAttribute('download') || '', href: this.getAttribute('href') || ''});
};
Object.defineProperty(El.prototype, 'download', {
  get: function(){ return this.attrs['download'] || ''; },
  set: function(v){ this.attrs['download'] = String(v); }
});
Object.defineProperty(El.prototype, 'href', {
  get: function(){ return this.attrs['href'] || ''; },
  set: function(v){ this.attrs['href'] = String(v); }
});
window.__installSpeech = function(){
  window.__sr = null;
  window.SpeechRecognition = function(){
    this.lang = ''; this.continuous = false; this.interimResults = false; this.maxAlternatives = 1;
    window.__sr = this;
  };
  window.SpeechRecognition.prototype.start = function(){ if (this.onstart) this.onstart({}); };
  window.SpeechRecognition.prototype.stop = function(){ if (this.onend) this.onend({}); };
};
window.__srResult = function(text, isFinal, idx){
  var arr = [{ transcript: text }];
  arr.isFinal = !!isFinal;
  var results = [arr];
  window.__sr.onresult({ resultIndex: idx || 0, results: results });
};
window.__srError = function(code){ window.__sr.onerror({ error: code }); };
window.__srEnd = function(){ window.__sr.onend({}); };
window.__snap = function(){
  function T(id){ var e = document.getElementById(id); return e ? e.textContent : null; }
  function H(id){ var e = document.getElementById(id); return e ? e.hidden : null; }
  function C(sel){ return __queryAll(window.document._root, sel).length; }
  var __th = (document.getElementById('transcript') || {innerHTML: ''}).innerHTML || '';
  var __arts = __th.match(/<article class="card[^"]*"[^>]*>[\s\S]*?<\/article>/g) || [];
  var cards = __arts.map(function(a){
    function rx(re){ var x = a.match(re); return x ? x[1] : null; }
    var cls = rx(/<article class="([^"]*)"/) || '';
    return { cls: cls,
      time: rx(/class="time">([^<]*)</), lang: rx(/class="lang">([^<]*)</),
      src: rx(/<p class="src">([\s\S]*?)<\/p>/), dst: rx(/<p class="dst[^"]*">([\s\S]*?)<\/p>/),
      engine: rx(/class="engine">([^<]*)</), summary: rx(/class="summary"[^>]*>([^<]*)</),
      sumState: rx(/class="summary" data-sumstate="([^"]*)"/),
      pinned: /(^|\s)pinned(\s|$)/.test(cls) };
  });
  return {
    dir: document.body.getAttribute('data-dir'),
    tab: document.body.getAttribute('data-tab'),
    dirSrc: T('dirSrc'), dirDst: T('dirDst'), dirHint: T('dirHint'),
    placeholder: (document.getElementById('textInput') || {getAttribute: function(){ return null; }}).getAttribute('placeholder'),
    badge: T('modeBadge'),
    status: T('liveStatus'), statusKind: (document.getElementById('liveStatus') || {getAttribute: function(){ return null; }}).getAttribute('data-kind'),
    preview: T('livePreview'),
    micOn: (document.getElementById('micBtn') || {classList: {contains: function(){ return false; }}}).classList.contains('on'),
    cards: cards,
    cardCount: cards.length,
    emptyText: T('transcript'),
    pinHidden: H('pinBar'), pinSrc: (document.getElementById('pinSrc') || {innerHTML: null}).innerHTML,
    pinDst: (document.getElementById('pinDst') || {innerHTML: null}).innerHTML,
    toast: T('toast'), toastHidden: H('toast'),
    confirmHidden: H('confirmClear'),
    gItems: C('#gList .gitem'), gCatActive: __queryAll(window.document._root, '#gCats .gcat.active').map(function(e){ return e.getAttribute('data-cat'); }),
    gFirst: (function(){ var e = __queryAll(window.document._root, '#gList .gitem')[0]; return e ? e.innerHTML : null; })(),
    quickCount: C('#quickList .qbtn'), sentCount: C('#sentList .sitem'), toneCount: C('#toneList li'), numCount: C('#numGuide li'),
    keyState: T('keyState'), noteCount: T('noteCount'), noteTitle: (document.getElementById('noteTitle') || {}).value,
    notePreview: (document.getElementById('notePreview') || {}).value,
    modeAiActive: (document.getElementById('modeAi') || {classList:{contains:function(){return false;}}}).classList.contains('active'),
    fsActive: __queryAll(window.document._root, '.fsb.active').map(function(e){ return e.getAttribute('data-fs'); }),
    activePanel: __queryAll(window.document._root, '#side .panel.active').map(function(e){ return e.getAttribute('data-panel'); }),
    htmlDark: (function(){ var e = __queryAll(window.document._root, '#panel-settings .keybox')[0]; return !!e; })(),
    bodyHtml: document.body.innerHTML,
    store: window.localStorage._dump()
  };
};
"""


def load_ui(html_path, href=None, stored=None, pre_js=None):
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", source, re.S)
    assert len(scripts) == 1, f"expected 1 inline script in {html_path}, got {len(scripts)}"
    b0 = source.index("<body")
    body = source[source.index(">", b0) + 1: source.index("<script")]
    href = href or "https://eidkim9217-hash.github.io/ilju-chat/vn-interpreter/"
    ctx = MiniRacer()
    ctx.eval(SHIM)
    ctx.eval("__setClipboard();")
    if pre_js:
        ctx.eval(pre_js)
    ctx.eval("__boot2(%s, %s, %s);" % (json.dumps(body), json.dumps(href), json.dumps(stored or {}, ensure_ascii=False)))
    ctx.eval(scripts[0])
    return ctx


def snap(ctx):
    return json.loads(ctx.eval("JSON.stringify(__snap())"))


def js(ctx, expr):
    return ctx.eval(expr)


class Checks:
    def __init__(self, label):
        self.label = label
        self.passes = 0
        self.fails = []

    def ok(self, cond, msg):
        if cond:
            self.passes += 1
        else:
            self.fails.append(msg)

    def eq(self, got, want, msg):
        self.ok(got == want, f"{msg} — got {got!r}, want {want!r}")

    def contains(self, hay, needle, msg):
        self.ok(needle is not None and hay is not None and needle in hay, f"{msg} — '{needle}' not in {str(hay)[:160]!r}")


def strip_tags(html):
    return re.sub(r"<[^>]+>", "", html or "")


def P(x):
    """장식(span)이 들어간 HTML에서 화면에 보이는 글자만 꺼낸다."""
    return strip_tags(x)


VI_DIAC = re.compile(r"[ăâđêôơưàáảãạằắẳẵặầấẩẫậèéẻẽẹềếểễệìíỉĩịòóỏõọồốổỗộờớởỡợùúủũụừứửữựỳýỷỹỵ]", re.I)


# ---------------------------------------------------------------- A. 정적
def test_static(label, html_path, c):
    src = pathlib.Path(html_path).read_text(encoding="utf-8")
    c.ok('name="viewport"' in src and "viewport-fit=cover" in src, "모바일 viewport 메타")
    c.ok("data-wide" in src[:200], "html data-wide (넓은 화면 대응)")
    c.ok("env(safe-area-inset-bottom)" in src, "safe-area 패딩")
    c.ok(re.search(r"\b(alert|confirm|prompt)\s*\(", src) is None, "alert/confirm/prompt 미사용")
    ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', src)
    c.eq([u for u in ext if "eidkim9217-hash.github.io" not in u], [], "외부 스크립트·스타일·이미지 없음")
    c.eq(re.findall(r"sk-[A-Za-z0-9_\-]{20,}", src), [], "OpenAI API 키 하드코딩 없음")
    urls = sorted(set(re.findall(r"https?://[A-Za-z0-9._\-]+", src)))
    allowed_hosts = {"https://eidkim9217-hash.github.io"}
    # 메타/og 용 주소 1개 + 코드에서 허용한 3개 호스트만
    code_hosts = {u for u in urls if u not in allowed_hosts and not u.startswith("http://www.w3.org")
                  and u not in ("http://localhost", "http://127.0.0.1")}
    c.eq(sorted(code_hosts), ["https://api.mymemory.translated.net", "https://api.openai.com",
                              "https://translate.googleapis.com"], "fetch 대상 호스트는 무료 번역 2곳 + OpenAI 뿐")
    c.ok("api/translate" in src and "api/ai" in src and "api/whisper" in src, "미니앱 백엔드 폴백 경로 존재")
    c.ok(':root[data-theme="dark"]' in src and 'id="themeBtn"' in src, "라이트/다크 테마")
    c.ok('data-fs="xlarge"' in src or "xlarge" in src, "글자 크기 조절")
    c.ok(src.count("<script>") == 1, "인라인 스크립트 1개(외부 의존 없음)")
    c.ok('<meta property="og:url" content="https://eidkim9217-hash.github.io/ilju-chat/vn-interpreter/">' in src, "og:url")
    title = src[src.index("<title>"):src.index("</title>")]
    c.ok("국제학교 한↔영 실시간 통역" in title, "title에 국제학교 한↔영 실시간 통역")
    c.ok("Admission" in title and "Korean Liaison" in title, "title에 Admission & Korean Liaison")
    c.ok("word-break:keep-all" in src.replace(" ", "") or "word-break: keep-all" in src, "긴 한국어 줄바꿈 설정")
    c.ok("Admissions" in src and "Korean Liaison" in src, "직무(Admission & Korean Liaison) 명시")
    c.ok("전체 복사" in src and ".txt" in src and ".md" in src, "회의록 복사·txt·md 내보내기 버튼")
    c.ok("localStorage" in src or "window.localStorage" in src, "localStorage 사용")
    c.ok("sk-…\"" in src or "sk-…" in src, "키 마스킹 안내 문구")
    c.ok("Tiếng Việt" not in src and "vi-VN" not in src, "베트남어 UI 표기 제거")
    c.ok("🇺🇸 English" in src and "🇰🇷 한국어" in src, "언어 라벨 🇰🇷 한국어 / 🇺🇸 English")
    c.ok("ko-KR" in src and "en-US" in src, "Web Speech 인식 언어 ko-KR / en-US")
    c.ok("data-dir=\"ko-en\"" in src and "data-dir=\"en-ko\"" in src, "언어 방향 CSS ko-en / en-ko")


# ---------------------------------------------------------------- B. 데이터
def test_data(label, html_path, c):
    ctx = load_ui(html_path)
    g = json.loads(js(ctx, "JSON.stringify(VNI.GLOSSARY)"))
    c.ok(len(g) >= 138, f"용어집 138개 이상 (실제 {len(g)})")
    c.eq(len(g), len(set(x[0] for x in g)), "용어집 한국어 항목 중복 없음")
    bad = [x for x in g if len(x) != 5 or not x[0].strip() or not x[1].strip() or x[3] not in ("admission", "academic", "life", "admin")]
    c.eq(bad, [], "용어집 항목 형식 무결성")
    from collections import Counter
    cats = Counter(x[3] for x in g)
    for k in ("admission", "academic", "life", "admin"):
        c.ok(cats.get(k, 0) >= 20, f"분류 {k} 항목 20개 이상 ({cats.get(k)})")
    c.ok(all(not re.search(r"[가-힣]", x[1]) for x in g), "English 열에 한글 없음")
    c.ok(all(not re.search(r"[가-힣]", x[2]) for x in g), "약어 열에 한글 없음")
    blob = " || ".join(" | ".join(x) for x in g)
    c.ok(VI_DIAC.search(blob) is None, "용어집에 베트남어 성조 표기 없음(한↔영 전용)")
    need_en = ["TRC", "PTC", "WIDA", "MAP", "ECA", "ASA", "Tuition", "Offer Letter", "Campus Tour", "Placement Test",
               "Sibling Discount", "Refund Policy", "Deposit", "Allergy", "Field Trip", "School Bus", "Nurse's Office",
               "Enrollment Fee", "Transcript", "Waitlist", "Open House", "Orientation", "Homeroom Teacher",
               "Report Card", "Parent Portal", "Vaccination Record", "Admissions Office", "Korean Liaison"]
    for t in need_en:
        c.contains(blob, t, f"직무 특화 용어(영어) 포함: {t}")
    need_ko = ["원서 접수", "학교 투어", "입학 평가", "합격 통지", "등록금", "입학금", "보증금", "형제 할인", "환불 규정",
               "임시거주증", "예방접종 기록", "학부모-교사 면담", "스쿨버스 노선", "급식", "알레르기", "방과후 활동",
               "현장학습", "결석", "조퇴", "지각", "보건실", "민원", "병결 통보", "하교"]
    for t in need_ko:
        c.contains(blob, t, f"직무 특화 용어(한국어) 포함: {t}")
    gm = {x[0]: x for x in g}
    c.eq(gm["형제 할인"][1], "Sibling Discount", "영어 대응: 형제 할인")
    c.eq(gm["또래 괴롭힘"][1], "Bullying", "영어 대응: 또래 괴롭힘")
    c.eq(gm["입학 사정"][1], "Admission Review", "영어 대응: 입학 사정")
    c.eq(gm["분할 납부"][1], "Installment Payment", "영어 대응: 분할 납부")
    c.eq(gm["등록금 / 학비"][1], "Tuition Fee", "영어 대응: 등록금 / 학비")
    c.eq(gm["임시거주증"][2], "TRC", "약어: 임시거주증 = TRC")
    c.eq(gm["학부모-교사 면담"][2], "PTC", "약어: 학부모-교사 면담 = PTC")
    c.eq(gm["방과후 활동"][2], "ECA / ASA", "약어: 방과후 활동 = ECA / ASA")
    c.eq(gm["보건실 / 양호실"][1], "Nurse's Office", "영어 대응: 보건실 / 양호실")
    c.eq(gm["입학처"][1], "Admissions Office", "영어 대응: 입학처")
    quick = json.loads(js(ctx, "JSON.stringify(VNI.QUICK)"))
    c.ok(len(quick) >= 16, f"빠른 통역 표현 16개 이상 ({len(quick)})")
    c.ok(all(len(x) == 3 and x[0] and x[1] and x[2] for x in quick), "빠른 문구 형식")
    c.eq(quick[0][2], "Sorry, could you say that again, please?", "빠른 문구 #1 영어")
    c.ok(any("WIDA" in q[2] and "MAP" in q[2] for q in quick), "빠른 문구에 입학 평가(WIDA/MAP)")
    c.ok(all(not re.search(r"[가-힣]", q[2]) for q in quick), "빠른 문구 English 열에 한글 없음")
    c.ok(VI_DIAC.search(" ".join(q[1] + " " + q[2] for q in quick)) is None, "빠른 문구에 베트남어 없음")
    sents = json.loads(js(ctx, "JSON.stringify(VNI.SENTENCES)"))
    c.ok(len(sents) >= 30, f"상담·회의 빈출 문장 30개 이상 ({len(sents)})")
    c.ok(all(len(x) == 3 and x[0] and x[1] and x[2] for x in sents), "빈출 문장 형식")
    c.ok(all(not re.search(r"[가-힣]", x[2]) for x in sents), "상담 문장 English 열에 한글 없음")
    c.ok(VI_DIAC.search(" ".join(s[1] + " " + s[2] for s in sents)) is None, "상담 문장에 베트남어 없음")
    c.eq(js(ctx, "VNI.TONE.length"), 10, "통역사 톤 가이드 10줄")
    c.ok(js(ctx, "VNI.NUMGUIDE.length") >= 4, "숫자·날짜·금액 읽기 규칙")
    c.ok(VI_DIAC.search(js(ctx, "VNI.TONE.join(' ') + VNI.NUMGUIDE.join(' ')")) is None, "가이드에 베트남어 없음")
    c.eq(js(ctx, "VNI.CATS.length"), 6, "용어집 범주 칩 6개(전체+4범주+내 용어집)")


# ---------------------------------------------------------------- C. 하이라이트
def test_highlight(label, html_path, c):
    ctx = load_ui(html_path)
    cases = [
        "등록금 납부 기한은 12월 20일이고 금액은 2,500만 동입니다.",
        "The payment deadline is Dec 20, and the tuition is $1,500.",
        "Tuition is 25M VND for Grade 10; the test is in 3rd period at 10:30 AM.",
        "3교시 수업은 14:30에 시작하고 10% 할인, 2026-12-17까지입니다.",
        "IB 40점, 10학년, 2명, 3개월, 1주일.",
        "Please pay 25,000,000 VND by 12/20/2026 at 2 PM — 10% discount, 20th of December.",
        "This is plain text without numbers.",
    ]
    for t in cases:
        out = js(ctx, "VNI.decorate(%s)" % json.dumps(t))
        c.eq(strip_tags(out), t, f"강조 후 원문 보존: {t[:24]}")
    out1 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[0]))
    c.contains(out1, '<span class="hl">12월 20일</span>', "한국어 날짜 강조")
    c.contains(out1, '<span class="hl">2,500만 동</span>', "금액(2,500만 동) 강조")
    c.contains(out1, 'class="term"', "용어집 용어 자동 매칭")
    c.contains(out1, "등록금", "등록금 용어 매칭")
    out2 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[1]))
    c.contains(out2, '<span class="hl">Dec 20</span>', "영어 날짜(Dec 20) 강조")
    c.contains(out2, '<span class="hl">$1,500</span>', "달러 금액($1,500) 강조")
    c.contains(out2, 'class="term"', "영어 용어(tuition/deadline) 자동 매칭")
    out3 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[2]))
    c.contains(out3, '<span class="hl">25M VND</span>', "영어 큰 금액(25M VND) 통째로 강조")
    c.contains(out3, '<span class="hl">Grade 10</span>', "학년(Grade 10) 강조")
    c.contains(out3, '<span class="hl">3rd period</span>', "교시(3rd period) 강조")
    c.contains(out3, '<span class="hl">10:30 AM</span>', "시간(10:30 AM) 강조")
    outk = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[3]))
    c.contains(outk, '<span class="hl">3교시</span>', "한국어 교시 강조")
    c.contains(outk, '<span class="hl">14:30</span>', "시간 강조")
    c.contains(outk, '<span class="hl">10%</span>', "비율 강조")
    c.contains(outk, '<span class="hl">2026-12-17</span>', "ISO 날짜 강조")
    out4 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[4]))
    for tok in ("40점", "10학년", "2명", "3개월", "1주일"):
        c.contains(out4, '<span class="hl">%s</span>' % tok, f"수량 단위 강조: {tok}")
    out6 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[5]))
    for tok in ("25,000,000 VND", "12/20/2026", "2 PM", "10%", "20th of December"):
        c.contains(out6, '<span class="hl">%s</span>' % tok, f"영어 숫자 패턴 강조: {tok}")
    out5 = js(ctx, "VNI.decorate(%s)" % json.dumps(cases[6]))
    c.ok('<span class="hl">' not in out5, "숫자 없는 문장은 강조 없음")
    xss = js(ctx, "VNI.decorate(%s)" % json.dumps('<img src=x onerror="alert(1)"> Dec 20'))
    c.ok("<img" not in xss and "&lt;img" in xss, "HTML 이스케이프(XSS 방지)")
    c.contains(xss, '<span class="hl">Dec 20</span>', "이스케이프 후에도 영어 날짜 강조")
    eng = js(ctx, "VNI.decorate('The PTC meeting is about TRC and ECA/ASA.')")
    c.contains(eng, 'class="term"', "영문 약어(PTC/TRC/ECA/ASA) 자동 매칭")
    for tok in ("PTC", "TRC", "ECA", "ASA"):
        c.contains(eng, tok, f"영문 약어 매칭 내용: {tok}")
    noap = js(ctx, "VNI.decorate('This is a shape.')")
    c.ok('class="term"' not in noap, "영문 약어 단어 경계(AP가 shape 안에서 매칭되지 않음)")
    tcur = js(ctx, "VNI.decorate('Nurse\\u2019s Office visit record')")
    c.contains(tcur, 'class="term"', "아포스트로피 포함 영문 용어(Nurse’s Office) 매칭")


# ---------------------------------------------------------------- D. 화면 동작
def test_initial_ui(label, html_path, c):
    ctx = load_ui(html_path)
    s = snap(ctx)
    c.eq(s["dir"], "ko-en", "기본 방향: 한국어 → English")
    c.eq(s["dirSrc"], "🇰🇷 한국어", "기본 원문 라벨")
    c.eq(s["dirDst"], "🇺🇸 English", "기본 번역 라벨")
    c.contains(s["dirHint"], "영어로 번역", "기본 방향 안내")
    c.eq(s["badge"], "무료 모드", "기본 모드 배지: 무료 모드")
    c.contains(s["emptyText"], "대화가 시작되면", "빈 스크립트 안내")
    c.eq(s["cardCount"], 0, "처음에는 카드 0개")
    c.eq(s["pinHidden"], True, "고정 카드 초기 숨김")
    c.ok(s["gItems"] >= 138, f"용어집 목록 렌더({s['gItems']})")
    c.contains(s["gFirst"], "g-en", "용어집 항목에 English 표시")
    c.eq(s["gCatActive"], ["all"], "용어집 기본 범주: 전체")
    c.ok(s["quickCount"] >= 16, f"빠른 문구 16개 이상 렌더({s['quickCount']})")
    c.ok(s["sentCount"] >= 30, f"상담 문장 렌더({s['sentCount']})")
    c.eq(s["toneCount"], 10, "톤 가이드 10줄 렌더")
    c.ok(s["numCount"] >= 4, "숫자 읽기 규칙 렌더")
    c.contains(s["keyState"], "없습니다", "키 없음 안내")
    c.eq(s["activePanel"], ["glossary"], "데스크톱 기본 패널: 용어집")
    c.ok(bool(s["noteTitle"]) and s["noteTitle"].endswith("입학상담"), "회의 제목 기본값(날짜 + 입학상담)")
    # 방향 전환
    js(ctx, "__clickQ('#dirToggle')")
    s = snap(ctx)
    c.eq(s["dir"], "en-ko", "방향 토글 → English → 한국어")
    c.eq(s["dirSrc"], "🇺🇸 English", "방향 전환: 원문 쪽 라벨")
    c.eq(s["dirDst"], "🇰🇷 한국어", "방향 전환: 번역 쪽 라벨")
    c.contains(s["placeholder"], "Type in English", "방향 전환: 입력창 안내")
    c.eq(s["store"].get("vni_dir"), "en-ko", "방향 localStorage 저장")
    js(ctx, "__clickQ('#dirToggle')")
    c.eq(snap(ctx)["dir"], "ko-en", "방향 토글 되돌림")
    # 테마·글자 크기
    js(ctx, "__clickQ('#themeBtn')")
    c.eq(snap(ctx)["store"].get("vni_theme"), "dark", "다크 테마 저장")
    js(ctx, "__clickQ('#themeBtn')")
    c.eq(snap(ctx)["store"].get("vni_theme"), "light", "라이트 테마 복귀")
    js(ctx, "__clickAttr('.fsb', 'data-fs', 'xlarge')")
    s = snap(ctx)
    c.eq(s["store"].get("vni_font"), "xlarge", "글자 크기 저장")
    c.eq(s["fsActive"], ["xlarge"], "글자 크기 버튼 활성")
    # 탭 이동
    js(ctx, "__clickAttr('.bnav', 'data-tab', 'notes')")
    s = snap(ctx)
    c.eq(s["tab"], "notes", "하단 탭: 회의록")
    c.contains(s["activePanel"], "notes", "데스크톱 패널도 회의록으로")
    js(ctx, "__clickAttr('.bnav', 'data-tab', 'interp')")
    c.eq(snap(ctx)["tab"], "interp", "하단 탭: 통역으로 복귀")


def test_free_translation_flow(label, html_path, c):
    ctx = load_ui(html_path)
    js(ctx, "__setVal('#textInput', '이번 학기 등록금 납부 기한이 12월 20일까지 맞나요?')")
    js(ctx, "__setFetch([{body:[[['Is the tuition payment deadline for this semester December 20?', '이번 학기...', null, null, 10]], null, 'ko']}])")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(len(calls), 1, "무료 번역: Google 1회 호출")
    c.contains(calls[0]["url"], "translate.googleapis.com/translate_a/single", "Google gtx 엔드포인트")
    c.contains(calls[0]["url"], "sl=ko", "sl=ko")
    c.contains(calls[0]["url"], "tl=en", "tl=en")
    c.contains(calls[0]["url"], "%EB%93%B1%EB%A1%9D%EA%B8%88", "요청에 원문 인코딩 포함")
    c.eq(s["cardCount"], 1, "카드 1개 생성")
    card = s["cards"][0]
    c.contains(P(card["src"]), "등록금 납부 기한", "원문 표시")
    c.contains(P(card["dst"]), "Is the tuition payment deadline", "번역문 표시")
    c.contains(card["dst"], '<span class="hl">December 20</span>', "번역문 영어 날짜 강조")
    c.contains(card["src"], 'class="hl"', "원문 날짜 강조")
    c.eq(card["lang"], "🇰🇷 한국어", "카드 언어 라벨")
    c.eq(card["engine"], "Google 무료 번역", "번역 엔진 표기")
    c.eq(s["store"].get("vni_lines") is not None, True, "스크립트 localStorage 저장")
    c.eq(js(ctx, "document.getElementById('textInput').value"), "", "전송 후 입력창 비움")

    # MyMemory 폴백
    js(ctx, "__setVal('#textInput', '환불 규정을 알려 주세요')")
    js(ctx, "__setFetch([{err:'google down'}, {body:{responseData:{translatedText:'Please let me know the refund policy.'}}}] )")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(len(calls), 2, "Google 실패 → MyMemory 폴백 2회 호출")
    c.contains(calls[1]["url"], "api.mymemory.translated.net/get", "MyMemory 엔드포인트")
    c.contains(calls[1]["url"], "langpair=ko%7Cen", "MyMemory langpair ko|en")
    c.eq(P(s["cards"][0]["dst"]), "Please let me know the refund policy.", "MyMemory 번역 결과")
    c.eq(s["cards"][0]["engine"], "MyMemory 무료 번역", "MyMemory 엔진 표기")

    # 미니앱 백엔드 폴백
    js(ctx, "__setVal('#textInput', '학교 투어를 예약하고 싶습니다')")
    js(ctx, "__setFetch([{err:'x'}, {err:'y'}, {body:{translation:'I would like to book a campus tour.', engine:'google'}}])")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(len(calls), 3, "무료 2곳 실패 → 미니앱 백엔드 폴백")
    c.eq(calls[2]["url"], "api/translate", "상대 경로 api/translate")
    c.eq(s["cards"][0]["engine"], "미니앱 번역", "백엔드 번역 엔진 표기")
    c.eq(P(s["cards"][0]["dst"]), "I would like to book a campus tour.", "백엔드 번역 결과")
    body = json.loads(calls[2]["body"])
    c.eq(body.get("from"), "ko", "백엔드 요청 from=ko")
    c.eq(body.get("to"), "en", "백엔드 요청 to=en")

    # 모두 실패 → 오류 카드 + 다시 시도
    js(ctx, "__setVal('#textInput', '테스트 실패 문장')")
    js(ctx, "__setFetch([{err:'x'}, {err:'y'}, {err:'z'}])")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    c.contains(P(s["cards"][0]["dst"]), "기본 번역 서버에 연결하지 못했습니다", "모두 실패 시 안내 문구")
    c.contains(P(s["cards"][0]["dst"]), "다시 시도", "다시 시도 버튼")
    # 다시 시도 성공
    js(ctx, "__setFetch([{body:[[['Failed test sentence', '테스트 실패 문장', null, null, 10]], null, 'ko']}])")
    js(ctx, "__clickQ('#transcript .card .retrybtn')")
    s = snap(ctx)
    c.eq(P(s["cards"][0]["dst"]), "Failed test sentence", "다시 시도 성공")
    c.eq(s["cards"][0]["engine"], "Google 무료 번역", "다시 시도 엔진 표기")

    # 방향이 English→한국어일 때 sl/tl 반전
    js(ctx, "__clickQ('#dirToggle')")
    js(ctx, "__setVal('#textInput', 'How much is the tuition?')")
    js(ctx, "__setFetch([{body:[[['등록금은 얼마인가요?', 'How much...', null, null, 10]], null, 'en']}])")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.contains(calls[0]["url"], "sl=en", "en→ko 전환 시 sl=en")
    c.contains(calls[0]["url"], "tl=ko", "en→ko 전환 시 tl=ko")
    c.eq(s["cards"][0]["cls"].split()[1], "en", "영어 발화 카드 클래스")
    c.eq(s["cards"][0]["lang"], "🇺🇸 English", "영어 카드 언어 라벨")
    c.eq(P(s["cards"][0]["dst"]), "등록금은 얼마인가요?", "en→ko 번역문")


def test_card_actions(label, html_path, c):
    ctx = load_ui(html_path)
    js(ctx, "__setFetch([{body:[[['Good morning', '좋은 아침', null, null, 10]], null, 'ko']}, {body:[[['Thank you', '감사합니다', null, null, 10]], null, 'ko']}] )")
    js(ctx, "__setVal('#textInput', '좋은 아침')")
    js(ctx, "__clickQ('#sendBtn')")
    js(ctx, "__setVal('#textInput', '감사합니다')")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    c.eq(s["cardCount"], 2, "카드 2개")
    c.eq(P(s["cards"][0]["src"]), "감사합니다", "최신 카드가 맨 위")
    # 고정(pin)
    js(ctx, "__clickQ('#transcript .card .act-pin')")
    s = snap(ctx)
    c.eq(s["pinHidden"], False, "고정 카드 표시")
    c.eq(P(s["pinSrc"]), "감사합니다", "고정 카드 원문")
    c.eq(P(s["pinDst"]), "Thank you", "고정 카드 번역")
    c.eq(s["cards"][0]["pinned"], True, "고정된 카드 표시")
    c.eq(s["store"].get("vni_pinned"), s["store"].get("vni_lines") and json.loads(s["store"]["vni_lines"])[0]["id"], "고정 id 저장")
    js(ctx, "__clickQ('#pinClose')")
    c.eq(snap(ctx)["pinHidden"], True, "고정 해제")
    # 복사
    js(ctx, "__clickQ('#transcript .card .act-copy')")
    s = snap(ctx)
    c.eq(js(ctx, "__copied"), "감사합니다\nThank you", "문장 복사 내용")
    c.contains(s["toast"], "복사", "복사 토스트")
    # 삭제
    js(ctx, "__clickQ('#transcript .card .act-del')")
    s = snap(ctx)
    c.eq(s["cardCount"], 1, "카드 삭제")
    c.eq(P(s["cards"][0]["src"]), "좋은 아침", "남은 카드")
    # Enter 키 전송
    js(ctx, "__setFetch([{body:[[['See you', '또 봐요', null, null, 10]], null, 'ko']}] )")
    js(ctx, "__setVal('#textInput', '또 봐요')")
    js(ctx, "__queryAll(document._root, '#textInput')[0]._fire('keydown', {key:'Enter', keyCode:13})")
    s = snap(ctx)
    c.eq(s["cardCount"], 2, "Enter 키로 전송")
    c.eq(P(s["cards"][0]["src"]), "또 봐요", "Enter 전송 카드")


def test_quick_and_sentences(label, html_path, c):
    ctx = load_ui(html_path)
    js(ctx, "__clickQ('#quickList .qbtn')")
    s = snap(ctx)
    c.eq(s["cardCount"], 1, "빠른 문구 → 카드 추가")
    card = s["cards"][0]
    c.eq(P(card["src"]), "잠시만요, 다시 말씀해 주세요.", "빠른 문구 원문")
    c.eq(P(card["dst"]), "Sorry, could you say that again, please?", "빠른 문구 번역(미리 번역됨)")
    c.eq(card["engine"], "빠른 문구", "빠른 문구 엔진 표기")
    c.eq(len(json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))), 0, "빠른 문구는 네트워크 호출 없음")
    c.contains(s["notePreview"], "기록: 1개", "빠른 문구 추가 후 회의록 미리보기 갱신")
    # 방향 en→ko 이면 영어가 원문
    js(ctx, "__clickQ('#dirToggle')")
    js(ctx, "__clickAttr('#quickList .qbtn', 'data-qi', '5')")
    s = snap(ctx)
    c.eq(P(s["cards"][0]["src"]).replace("\u2019", "'"), "I'll walk you through the application process.", "en→ko: 영어가 원문")
    c.eq(P(s["cards"][0]["dst"]), "원서 접수 절차를 안내해 드리겠습니다.", "en→ko: 한국어가 번역")
    c.eq(s["cards"][0]["cls"].split()[1], "en", "en→ko 카드 클래스")
    # 상담 문장
    js(ctx, "__clickAttr('#sentList .sitem', 'data-si', '1')")
    s = snap(ctx)
    c.eq(s["cardCount"], 3, "상담 문장 → 카드 추가")
    # 상담 문장 검색
    js(ctx, "__setVal('#pSearch', '환불')")
    s = snap(ctx)
    c.ok(1 <= s["sentCount"] < 31, f"문장 검색 필터({s['sentCount']})")
    js(ctx, "__setVal('#pSearch', '')")
    c.eq(snap(ctx)["sentCount"], 31, "문장 검색 초기화")


def test_glossary(label, html_path, c):
    ctx = load_ui(html_path)
    n0 = snap(ctx)["gItems"]
    # 검색
    js(ctx, "__setVal('#gSearch', 'TRC')")
    s = snap(ctx)
    c.ok(s["gItems"] >= 1, "용어집 검색 TRC 결과")
    c.contains(s["gFirst"], "Temporary Residence Card", "TRC 검색 결과에 Temporary Residence Card")
    js(ctx, "__setVal('#gSearch', 'WIDA')")
    s = snap(ctx)
    c.ok(s["gItems"] >= 1 and "WIDA" in s["gFirst"], "WIDA 검색")
    js(ctx, "__setVal('#gSearch', 'tuition')")
    s = snap(ctx)
    c.ok(s["gItems"] >= 1 and "Tuition" in s["gFirst"], "영문 키워드(tuition) 검색")
    js(ctx, "__setVal('#gSearch', 'zzzz없는말')")
    c.eq(snap(ctx)["gItems"], 0, "없는 검색어 → 빈 결과")
    js(ctx, "__setVal('#gSearch', '')")
    # 범주 필터
    js(ctx, "__clickAttr('#gCats .gcat', 'data-cat', 'admission')")
    s = snap(ctx)
    c.ok(0 < s["gItems"] < n0, f"입학·학비 범주 필터({s['gItems']})")
    c.eq(s["gCatActive"], ["admission"], "범주 활성 표시")
    js(ctx, "__clickAttr('#gCats .gcat', 'data-cat', 'admin')")
    s = snap(ctx)
    c.ok(0 < s["gItems"] < n0, f"행정·비자 범주 필터({s['gItems']})")
    js(ctx, "__clickAttr('#gCats .gcat', 'data-cat', 'all')")
    c.eq(snap(ctx)["gItems"], n0, "전체 범주 복귀")
    # 고유명사 추가
    js(ctx, "__setVal('#cKo', '김민수 입학처장')")
    js(ctx, "__setVal('#cEn', 'Mr. Kim, Director of Admissions')")
    js(ctx, "__setVal('#cAbbr', 'Mr. Kim')")
    js(ctx, "__setVal('#cNote', '초등부 입학 승인권자')")
    js(ctx, "__clickQ('#addTermBtn')")
    s = snap(ctx)
    c.contains(s["toast"], "저장", "고유명사 저장 토스트")
    ids = json.loads(s["store"].get("vni_custom_ids", "[]"))
    c.eq(len(ids), 1, "내 용어집 id 목록 저장")
    c.ok(("vni_custom_" + ids[0]) in s["store"], "항목별 localStorage 키로 저장")
    c.eq(json.loads(s["store"]["vni_custom_" + ids[0]]), ["김민수 입학처장", "Mr. Kim, Director of Admissions", "Mr. Kim", "초등부 입학 승인권자"], "저장 형식 [ko, en, abbr, note]")
    js(ctx, "__clickAttr('#gCats .gcat', 'data-cat', 'custom')")
    s = snap(ctx)
    c.eq(s["gItems"], 1, "내 용어집 범주에 추가된 용어")
    c.contains(s["gFirst"], "김민수 입학처장", "추가한 용어 표시")
    c.contains(s["gFirst"], "Director of Admissions", "추가한 용어 English 표시")
    # 자동 매칭 강조
    out = js(ctx, "VNI.decorate('오늘 김민수 입학처장님께서 방문하십니다.')")
    c.contains(out, 'class="term"', "추가한 고유명사 자동 강조(한국어)")
    c.contains(out, "김민수 입학처장", "고유명사 강조 내용")
    out2 = js(ctx, "VNI.decorate('We invited Mr. Kim, Director of Admissions today.')")
    c.contains(out2, 'class="term"', "추가한 고유명사 자동 강조(English)")
    # 필수 입력 검증
    js(ctx, "__setVal('#cKo', '')")
    js(ctx, "__setVal('#cEn', '')")
    js(ctx, "__clickQ('#addTermBtn')")
    c.contains(snap(ctx)["toast"], "모두 입력", "빈 고유명사 저장 거부")
    # 새로고침 후 유지
    ctx2 = load_ui(html_path, stored=s["store"])
    s2 = snap(ctx2)
    c.contains(s2["store"].get("vni_custom_ids", ""), ids[0], "새로고침 후 고유명사 유지")
    js(ctx2, "__clickAttr('#gCats .gcat', 'data-cat', 'custom')")
    c.eq(snap(ctx2)["gItems"], 1, "새로고침 후 내 용어집 목록")
    # 삭제
    js(ctx2, "__clickQ('#gList .g-del')")
    s2 = snap(ctx2)
    c.eq(json.loads(s2["store"].get("vni_custom_ids", "[]")), [], "고유명사 삭제")
    c.eq(s2["gItems"], 0, "삭제 후 목록 비움")


def test_notes_export(label, html_path, c):
    ctx = load_ui(html_path)
    js(ctx, "__setFetch([{body:[[['The tuition payment deadline is December 20.', '등록금 납부 기한은 12월 20일입니다.', null, null, 10]], null, 'ko']}, {body:[[[\"Yes, that's right.\", '네, 맞습니다.', null, null, 10]], null, 'ko']}] )")
    js(ctx, "__setVal('#textInput', '등록금 납부 기한은 12월 20일입니다.')")
    js(ctx, "__clickQ('#sendBtn')")
    js(ctx, "__setVal('#textInput', '네, 맞습니다.')")
    js(ctx, "__clickQ('#sendBtn')")
    js(ctx, "__setVal('#noteTitle', '2026-12-17 입학상담_스미스 학부모님')")
    s = snap(ctx)
    c.eq(s["store"].get("vni_title"), "2026-12-17 입학상담_스미스 학부모님", "회의 제목 저장")
    c.contains(s["noteCount"], "2개", "기록 개수 표시")
    txt = js(ctx, "VNI.buildExport('txt')")
    md = js(ctx, "VNI.buildExport('md')")
    c.contains(txt, "[회의록] 2026-12-17 입학상담_스미스 학부모님", "txt 회의록 제목")
    c.contains(txt, "원문: 등록금 납부 기한은 12월 20일입니다.", "txt에 원문")
    c.contains(txt, "번역: The tuition payment deadline is December 20.", "txt에 번역")
    c.contains(txt, "한국어 → English", "txt에 언어 방향 표기")
    c.contains(s["notePreview"], "[회의록] 2026-12-17 입학상담_스미스 학부모님", "회의록 미리보기(직접 복사용) 갱신")
    c.contains(s["notePreview"], "번역: The tuition payment deadline", "미리보기에 번역 포함")
    c.ok(txt.index("등록금 납부 기한은") < txt.index("네, 맞습니다."), "txt는 시간순(오래된 것 먼저)")
    c.contains(md, "# 2026-12-17 입학상담_스미스 학부모님", "md 제목")
    c.contains(md, "### ", "md 줄 제목")
    c.contains(md, "**번역**: Yes, that's right.", "md 번역")
    # 전체 복사
    js(ctx, "__clickQ('#btnCopyAll')")
    s = snap(ctx)
    cp = js(ctx, "__copied")
    c.contains(cp, "[회의록] 2026-12-17", "전체 복사 내용")
    c.contains(s["toast"], "회의록", "복사 토스트")
    # .txt 다운로드
    js(ctx, "__clickQ('#btnTxt')")
    dls = json.loads(js(ctx, "JSON.stringify(__downloads)"))
    c.eq(len(dls), 1, ".txt 다운로드 1건")
    c.contains(dls[0]["download"], "_통역회의록.txt", ".txt 파일명")
    c.contains(js(ctx, "__lastBlobText"), "[회의록]", ".txt 파일 내용")
    js(ctx, "__clickQ('#btnMd')")
    dls = json.loads(js(ctx, "JSON.stringify(__downloads)"))
    c.eq(len(dls), 2, ".md 다운로드 추가")
    c.contains(dls[1]["download"], "_통역회의록.md", ".md 파일명")
    # 지우기 2단계
    js(ctx, "__clickQ('#btnClear')")
    s = snap(ctx)
    c.eq(s["confirmHidden"], False, "지우기 확인창 표시")
    c.eq(s["cardCount"], 2, "확인 전에는 기록 유지")
    js(ctx, "__clickQ('#btnClearNo')")
    s = snap(ctx)
    c.eq(s["confirmHidden"], True, "계속 작성 → 확인창 닫힘")
    c.eq(s["cardCount"], 2, "계속 작성 → 기록 유지")
    js(ctx, "__clickQ('#btnClear')")
    js(ctx, "__clickQ('#btnClearYes')")
    s = snap(ctx)
    c.eq(s["cardCount"], 0, "모두 지우기 → 기록 비움")
    c.eq(s["noteTitle"].endswith("입학상담"), True, "새 회의 제목 초기화")
    c.contains(s["emptyText"], "대화가 시작되면", "빈 상태 안내 복귀")


def test_ai_mode(label, html_path, c):
    ctx = load_ui(html_path)
    # 키 없이 AI 모드 시도 → 거부 + 설정으로
    js(ctx, "__clickQ('#modeAi')")
    s = snap(ctx)
    c.eq(s["store"].get("vni_mode") if "vni_mode" in s["store"] else "free", "free", "키 없으면 AI 모드 켜지지 않음")
    c.contains(s["toast"], "키", "키 안내 토스트")
    c.eq(s["tab"], "settings", "설정 탭으로 이동")
    # 동의 없이 저장 → 거부
    key = "sk-test-1234567890abcdefWXYZ"
    js(ctx, "__setVal('#apiKeyInput', %s)" % json.dumps(key))
    js(ctx, "__clickQ('#saveKeyBtn')")
    s = snap(ctx)
    c.ok("vni_api_key" not in s["store"], "동의 체크 전에는 키를 저장하지 않음")
    c.contains(s["toast"], "동의", "동의 안내 토스트")
    # 잘못된 접두사 → 거부
    js(ctx, "__setVal('#apiKeyInput', 'abc-123456')")
    js(ctx, "__setCheck('#keyConsent', true)")
    js(ctx, "__clickQ('#saveKeyBtn')")
    c.ok("vni_api_key" not in snap(ctx)["store"], "sk- 아닌 값은 저장 거부")
    # 정상 저장
    js(ctx, "__setVal('#apiKeyInput', %s)" % json.dumps(key))
    js(ctx, "__setCheck('#keyConsent', true)")
    js(ctx, "__clickQ('#saveKeyBtn')")
    s = snap(ctx)
    c.eq(s["store"].get("vni_api_key"), key, "키 저장(localStorage)")
    c.eq(s["store"].get("vni_mode"), "ai", "AI 모드 저장")
    c.contains(s["badge"], "AI 정밀 · gpt-4o-mini", "배지 표시")
    c.eq(s["modeAiActive"], True, "AI 모드 버튼 활성")
    c.contains(s["keyState"], "sk-…WXYZ", "마스킹 표시(끝 4자리)")
    c.ok(key not in s["keyState"], "마스킹 표시에 전체 키 없음")
    c.ok(key not in s["bodyHtml"], "화면 DOM에 전체 키 없음")
    c.eq(js(ctx, "document.getElementById('apiKeyInput').value"), "", "저장 후 입력창 비움")
    # AI 번역 호출
    ai_body = {"choices": [{"message": {"content": "Is the tuition payment deadline for this semester December 20?"}}]}
    js(ctx, "__setFetch([{body: %s}])" % json.dumps(ai_body))
    js(ctx, "__setVal('#textInput', '이번 학기 등록금 납부 기한이 12월 20일까지 맞나요?')")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(len(calls), 1, "AI 모드: OpenAI 1회 호출")
    c.eq(calls[0]["url"], "https://api.openai.com/v1/chat/completions", "OpenAI chat completions 주소")
    c.eq(calls[0]["headers"].get("Authorization"), "Bearer " + key, "Authorization 헤더에 사용자 키")
    body = json.loads(calls[0]["body"])
    c.eq(body["model"], "gpt-4o-mini", "기본 모델 gpt-4o-mini")
    sysmsg = body["messages"][0]["content"]
    c.contains(sysmsg, "[용어집 참고]", "시스템 프롬프트에 용어집 컨텍스트")
    c.contains(sysmsg, "등록금 / 학비 = Tuition Fee (Tuition)", "문맥 용어집: 등록금")
    c.contains(sysmsg, "한국어→English", "시스템 프롬프트: 한국어→English")
    c.contains(sysmsg, "Korean Liaison", "시스템 프롬프트에 Admission & Korean Liaison")
    c.contains(sysmsg, "Admissions", "시스템 프롬프트에 Admissions")
    c.eq(P(s["cards"][0]["dst"]), "Is the tuition payment deadline for this semester December 20?", "AI 번역문 표시")
    c.eq(s["cards"][0]["engine"], "OpenAI gpt-4o-mini", "AI 엔진 표기")
    # English→한국어 방향에서는 반대 지시
    js(ctx, "__clickQ('#dirToggle')")
    js(ctx, "__setFetch([{body: {'choices': [{'message': {'content': '이번 학기 등록금은 얼마인가요?'}}]}}])")
    js(ctx, "__setVal('#textInput', 'How much is the tuition this semester?')")
    js(ctx, "__clickQ('#sendBtn')")
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.contains(json.loads(calls[0]["body"])["messages"][0]["content"], "English→한국어", "시스템 프롬프트: English→한국어")
    js(ctx, "__clickQ('#dirToggle')")
    # 1줄 요약
    js(ctx, "__setFetch([{body: {'choices': [{'message': {'content': '등록금 납부 기한이 12월 20일인지 확인 요청'}}]}}])")
    js(ctx, "__clickQ('#transcript .card .act-sum')")
    s = snap(ctx)
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(len(calls), 1, "요약: OpenAI 호출")
    sb = json.loads(calls[0]["body"])
    c.contains(sb["messages"][0]["content"], "요약", "요약 시스템 프롬프트")
    c.contains(sb["messages"][1]["content"], "원문:", "요약 입력에 원문")
    c.eq(s["cards"][0]["summary"], "등록금 납부 기한이 12월 20일인지 확인 요청", "1줄 요약 표시")
    c.eq(s["cards"][0]["sumState"], "done", "요약 상태 done")
    # 회의록에 키가 절대 없음
    exp = js(ctx, "VNI.buildExport('txt')")
    c.ok(key not in exp, "회의록 내보내기에 키 없음")
    c.contains(exp, "고정밀 AI 모드 (gpt-4o-mini)", "회의록 모드 표기")
    # AI 오류(401) → api/ai 폴백도 실패 → 안내
    js(ctx, "__setVal('#textInput', '오류 테스트')")
    js(ctx, "__setFetch([{ok:false, status:401, body:{}}, {ok:false, status:502, body:{}}])")
    js(ctx, "__clickQ('#sendBtn')")
    s = snap(ctx)
    c.contains(P(s["cards"][0]["dst"]), "401", "AI 401 오류 안내")
    calls = json.loads(js(ctx, "JSON.stringify(__fetchCalls)"))
    c.eq(calls[1]["url"], "api/ai", "미니앱에서는 api/ai 프록시로 폴백")
    c.eq(json.loads(calls[1]["body"]).get("key"), key, "백엔드 프록시에 키 전달(저장 안 함)")
    # 모델 변경
    js(ctx, "__setVal('#modelSel', 'gpt-4o')")
    s = snap(ctx)
    c.eq(s["store"].get("vni_model"), "gpt-4o", "모델 gpt-4o 저장")
    c.contains(s["badge"], "gpt-4o", "배지 모델 반영")
    js(ctx, "__setVal('#modelSel', 'gpt-4o-mini')")
    # 키 삭제
    js(ctx, "__clickQ('#delKeyBtn')")
    s = snap(ctx)
    c.ok("vni_api_key" not in s["store"], "키 삭제")
    c.eq(s["badge"], "무료 모드", "키 삭제 후 무료 모드")
    c.eq(s["store"].get("vni_mode"), "free", "모드 free 저장")
    c.contains(s["keyState"], "없습니다", "키 없음 안내 복귀")
    # AI 모드 아닐 때 요약 버튼 → 안내
    js(ctx, "__clickQ('#transcript .card .act-sum')")
    s = snap(ctx)
    c.contains(s["cards"][0]["summary"], "고정밀 AI 모드", "무료 모드에서 요약 버튼 안내")
    c.eq(s["cards"][0]["sumState"], "info", "요약 안내 상태")


def test_speech(label, html_path, c):
    ctx = load_ui(html_path)
    # 음성 인식 미지원 브라우저
    js(ctx, "__clickQ('#micBtn')")
    s = snap(ctx)
    c.contains(s["status"], "지원하지 않습니다", "미지원 브라우저 안내")
    c.eq(s["micOn"], False, "미지원 시 마이크 꺼짐")
    # 지원 브라우저 시뮬레이션
    ctx = load_ui(html_path, pre_js="__installSpeech();")
    js(ctx, "__clickQ('#micBtn')")
    s = snap(ctx)
    c.eq(s["micOn"], True, "듣기 시작 → 마이크 켜짐")
    c.contains(s["status"], "듣는 중", "듣는 중 상태 문구")
    c.eq(js(ctx, "__sr.lang"), "ko-KR", "ko→en: 인식 언어 ko-KR")
    c.eq(js(ctx, "__sr.continuous"), True, "continuous=true")
    c.eq(js(ctx, "__sr.interimResults"), True, "interimResults=true")
    # 중간 결과
    js(ctx, "__srResult('이번 학기 등록금', false)")
    c.contains(snap(ctx)["preview"], "이번 학기 등록금", "중간 인식 미리보기")
    # 최종 결과 → 번역 호출
    js(ctx, "__setFetch([{body:[[['Tuition for this semester', '이번 학기 등록금', null, null, 10]], null, 'ko']}])")
    js(ctx, "__srResult('이번 학기 등록금 납부 기한이 12월 20일까지 맞나요?', true)")
    s = snap(ctx)
    c.eq(s["cardCount"], 1, "음성 결과 → 카드 생성")
    c.eq(P(s["cards"][0]["src"]), "이번 학기 등록금 납부 기한이 12월 20일까지 맞나요?", "음성 원문")
    c.eq(P(s["cards"][0]["dst"]), "Tuition for this semester", "음성 번역문")
    c.eq(s["preview"], "", "최종 결과 후 미리보기 비움")
    # 방향 전환 → 새 인식기(en-US)로 재시작
    js(ctx, "__clickQ('#dirToggle')")
    c.eq(js(ctx, "__sr.lang"), "en-US", "방향 전환 시 인식 언어 en-US")
    # 권한 거부 오류
    js(ctx, "__srError('not-allowed')")
    s = snap(ctx)
    c.contains(s["status"], "마이크 사용 권한", "권한 거부 안내")
    c.eq(s["statusKind"], "err", "오류 상태 표시")
    c.eq(s["micOn"], False, "권한 거부 후 마이크 꺼짐")
    c.eq(s["store"].get("vni_dir"), "en-ko", "방향 저장")
    # 다시 켜고 중지
    js(ctx, "__clickQ('#micBtn')")
    c.eq(snap(ctx)["micOn"], True, "다시 듣기 시작")
    js(ctx, "__clickQ('#micBtn')")
    s = snap(ctx)
    c.eq(s["micOn"], False, "다시 누르면 중지")
    c.contains(s["status"], "마이크 버튼을 누르고", "중지 후 기본 안내")
    # 자동 종료 후 재시작(onend)
    js(ctx, "__clickQ('#micBtn')")
    js(ctx, "__srEnd()")
    js(ctx, "__flush()")
    c.eq(snap(ctx)["micOn"], True, "onend 후 자동 재시작")


def test_persistence(label, html_path, c):
    ctx = load_ui(html_path)
    js(ctx, "__setFetch([{body:[[['Hello', '안녕하세요', null, null, 10]], null, 'ko']}] )")
    js(ctx, "__setVal('#textInput', '안녕하세요')")
    js(ctx, "__clickQ('#sendBtn')")
    js(ctx, "__clickQ('#transcript .card .act-pin')")
    stored = snap(ctx)["store"]
    ctx2 = load_ui(html_path, stored=stored)
    s2 = snap(ctx2)
    c.eq(s2["cardCount"], 1, "새로고침 후 카드 유지")
    c.eq(P(s2["cards"][0]["src"]), "안녕하세요", "새로고침 후 원문 유지")
    c.eq(P(s2["cards"][0]["dst"]), "Hello", "새로고침 후 번역 유지")
    c.eq(s2["pinHidden"], False, "새로고침 후 고정 카드 유지")
    c.eq(P(s2["pinDst"]), "Hello", "고정 카드 번역 유지")
    # 이전에 pending으로 남은 항목은 오류로 바꿔 '다시 시도' 가능
    broken = dict(stored)
    broken["vni_lines"] = json.dumps([{"id": "old1", "ts": 1, "from": "ko", "to": "en", "src": "번역 중이던 문장", "dst": "", "state": "pending", "engine": "", "summary": "", "sumState": ""}])
    broken["vni_pinned"] = "old1"
    ctx3 = load_ui(html_path, stored=broken)
    s3 = snap(ctx3)
    c.contains(P(s3["cards"][0]["dst"]), "다시 시도", "미완료 항목 → 다시 시도 버튼")
    c.contains(P(s3["cards"][0]["dst"]), "이전에 번역이 끝나지 않았습니다", "미완료 안내 문구")
    js(ctx3, "__setFetch([{body:[[['Stuck sentence', '번역 중이던 문장', null, null, 10]], null, 'ko']}] )")
    js(ctx3, "__clickQ('#transcript .card .retrybtn')")
    c.eq(P(snap(ctx3)["cards"][0]["dst"]), "Stuck sentence", "미완료 항목 재시도 성공")
    # 이전 한↔베 버전 저장값(from/to=vi, dir=vi-ko) 이어받기
    legacy = {"vni_dir": "vi-ko", "vni_lines": json.dumps([{"id": "v1", "ts": 1, "from": "vi", "to": "ko", "src": "Xin chào", "dst": "안녕하세요", "state": "done", "engine": "Google 무료 번역", "summary": "", "sumState": ""}])}
    ctx4 = load_ui(html_path, stored=legacy)
    s4 = snap(ctx4)
    c.eq(s4["dir"], "en-ko", "이전 vi-ko 방향을 en-ko로 이어받음")
    c.eq(s4["cards"][0]["cls"].split()[1], "en", "이전 vi 카드가 en 카드로 표시")


# ---------------------------------------------------------------- 미니앱 백엔드
def test_mini_backend(label, c):
    if not MINI_APP_PY.exists():
        c.ok(False, "mini-apps/vn-interpreter/app.py 없음")
        return
    import importlib.util
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("vni_app_py", str(MINI_APP_PY))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    client = mod.app.test_client()
    r = client.get("/api/load")
    c.eq(r.status_code, 200, "백엔드 /api/load 200")
    c.eq(r.get_json().get("ok"), True, "백엔드 /api/load ok")
    r = client.post("/api/translate", json={})
    c.eq(r.status_code, 400, "백엔드 /api/translate 빈 요청 거부")
    r = client.post("/api/ai", json={"key": "nope", "messages": []})
    c.eq(r.status_code, 400, "백엔드 /api/ai 잘못된 키 거부")

    class FakeResp:
        def __init__(self, payload, status=200):
            self._p = payload
            self.status_code = status
        def json(self):
            return self._p

    calls = []
    def fake_get(url, params=None, timeout=None):
        calls.append((url, dict(params or {})))
        if "translate.googleapis" in url:
            return FakeResp([[["Hello, nice to meet you.", "안녕하세요", None, None, 10]], None, "ko"])
        return FakeResp({"responseData": {"translatedText": "fallback"}})
    real_get, real_post = mod.requests.get, mod.requests.post
    try:
        mod.requests.get = fake_get
        r = client.post("/api/translate", json={"text": "안녕하세요, 만나서 반갑습니다."})
        j = r.get_json()
        c.eq(r.status_code, 200, "백엔드 /api/translate 기본 요청 200")
        c.eq(j.get("translation"), "Hello, nice to meet you.", "백엔드 /api/translate 한국어→English 결과")
        c.eq(calls[-1][1].get("sl"), "ko", "백엔드 기본 sl=ko")
        c.eq(calls[-1][1].get("tl"), "en", "백엔드 기본 tl=en")
        r = client.post("/api/translate", json={"text": "Hello", "from": "en", "to": "ko"})
        c.eq(calls[-1][1].get("sl"), "en", "백엔드 English→한국어 sl=en")
        c.eq(calls[-1][1].get("tl"), "ko", "백엔드 English→한국어 tl=ko")
        r = client.post("/api/translate", json={"text": "Hello", "from": "en", "to": "en"})
        c.eq(calls[-1][1].get("sl"), "en", "백엔드 같은 언어 요청 sl=en")
        c.eq(calls[-1][1].get("tl"), "ko", "백엔드 같은 언어 요청은 반대 방향으로")
        r = client.post("/api/translate", json={"text": "Xin chào", "from": "vi", "to": "vi"})
        c.eq(calls[-1][1].get("sl"), "ko", "백엔드 허용되지 않은 언어(vi)는 ko로")
        c.eq(calls[-1][1].get("tl"), "en", "백엔드 허용되지 않은 언어(vi)는 en으로")

        # OpenAI 프록시 (가짜 업스트림)
        ai_calls = []
        def fake_post(url, headers=None, data=None, files=None, json=None, timeout=None):
            ai_calls.append({"url": url, "json": json, "data": data})
            if "chat/completions" in url:
                return FakeResp({"choices": [{"message": {"content": "안녕하세요"}}]})
            return FakeResp({"text": "hello"})
        mod.requests.post = fake_post
        r = client.post("/api/ai", json={"key": "sk-x", "model": "../evil", "messages": [{"role": "user", "content": "hi"}]})
        c.eq(r.status_code, 200, "백엔드 /api/ai 잘못된 모델은 기본값으로 제한")
        c.eq(ai_calls[-1]["json"]["model"], "gpt-4o-mini", "백엔드 /api/ai 기본 모델 gpt-4o-mini")
        c.eq(r.get_json().get("text"), "안녕하세요", "백엔드 /api/ai 응답 텍스트")
        r = client.post("/api/whisper", json={"key": "sk-x", "data": base64.b64encode(b"fake-audio").decode(), "lang": "en"})
        c.eq(r.status_code, 200, "백엔드 /api/whisper 200")
        c.eq(ai_calls[-1]["data"]["language"], "en", "백엔드 /api/whisper language=en 허용")
        r = client.post("/api/whisper", json={"key": "sk-x", "data": base64.b64encode(b"fake-audio").decode(), "lang": "vi"})
        c.eq(ai_calls[-1]["data"]["language"], "ko", "백엔드 /api/whisper 허용되지 않은 언어는 ko")
    finally:
        mod.requests.get = real_get
        mod.requests.post = real_post


def main():
    targets = []
    if DEPLOY_HTML.exists():
        targets.append(("deploy", DEPLOY_HTML))
    if MINI_HTML.exists():
        targets.append(("mini", MINI_HTML))
    if not targets:
        print("no page found")
        return 1
    # 배포본과 미니앱본이 같은 파일인지
    if DEPLOY_HTML.exists() and MINI_HTML.exists():
        c0 = Checks("sync")
        c0.eq(DEPLOY_HTML.read_bytes(), MINI_HTML.read_bytes(), "배포본과 미니앱본 index.html 바이트 동일")
        print(f"[sync] {c0.passes} passed, {len(c0.fails)} failed")
        for f in c0.fails:
            print("   FAIL:", f)
        if c0.fails:
            return 1
    total_fail = 0
    for label, path in targets:
        print(f"\n=== {label}: {path}")
        c = Checks(label)
        for fn in (test_static, test_data, test_highlight, test_initial_ui, test_free_translation_flow,
                   test_card_actions, test_quick_and_sentences, test_glossary, test_notes_export,
                   test_ai_mode, test_speech, test_persistence):
            try:
                fn(label, path, c)
            except Exception as e:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                c.ok(False, f"{fn.__name__} 실행 오류: {e}")
        if label == "deploy":
            try:
                test_mini_backend(label, c)
            except Exception as e:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                c.ok(False, f"test_mini_backend 실행 오류: {e}")
        print(f"  {c.passes} passed, {len(c.fails)} failed")
        for f in c.fails:
            print("   FAIL:", f)
        total_fail += len(c.fails)
    print("\nRESULT:", "ALL PASS" if total_fail == 0 else f"{total_fail} FAILURES")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
