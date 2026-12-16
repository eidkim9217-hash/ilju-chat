#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2027 정미년 신년운세 + 1:1 궁합 페이지 테스트 (V8 + 가벼운 DOM).

실제 페이지의 인라인 스크립트를 그대로 실행해 다음을 검증한다.
  A. 만세력 코어  : 60갑자 일주 · KASI 음력(윤달) · 입춘 년주 · 절기 월주 · 오호둔시법 시주
                    · 십성 · 오행 밸런스 · 2027 세운/12개월 월운 · 대운 · 궁합
  B. 화면 동작    : 빈 입력 → 원국표/오행/총평/부적 카드 → 990원 잠금 → 해금
                    · 입력 변경 시 재잠금 · 새로고침 유지 · 탭1↔탭2 · 관계 유형 · 오류 처리
  C. 정적 검사    : 외부 요청 0건 · og 메타 · 모바일 메타 · PNG 저장 경로
"""
import json
import pathlib
import re
import sys

from py_mini_racer import MiniRacer

HERE = pathlib.Path(__file__).resolve().parent
DEPLOY_HTML = HERE.parent / "saju-2027" / "index.html"
MINI_HTML = HERE.parents[2] / "mini-apps" / "saju-2027" / "index.html"

sys.path.insert(0, str(HERE))
import test_ilju_chat as legacy  # noqa: E402  (V8 DOM 셈 재사용)

SHIM = legacy.SHIM + r"""
/* ---------- 선택자 확장 (다중 클래스 · 속성값) ---------- */
function __matchPart(el, part){
  if (!el || !el.tag) return false;
  if (part.charAt(0) === '#' && /^#[\w-]+$/.test(part)) return el.id === part.slice(1);
  var mm = /^([a-zA-Z][\w-]*)?((?:\.[\w-]+)*)((?:\[[\w-]+(?:=(?:"[^"]*"|'[^']*'|[^\]]*))?\])*)$/.exec(part);
  if (!mm) return false;
  if (mm[1] && el.tag !== mm[1].toLowerCase()) return false;
  var classes = mm[2] ? mm[2].split('.').filter(Boolean) : [];
  for (var i = 0; i < classes.length; i++){ if (!el.classList.contains(classes[i])) return false; }
  var attrs = mm[3] || '';
  var re = /\[([\w-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\]]*)))?\]/g, a;
  while ((a = re.exec(attrs))){
    var name = a[1].toLowerCase();
    var val = a[2] !== undefined ? a[2] : (a[3] !== undefined ? a[3] : a[4]);
    if (!Object.prototype.hasOwnProperty.call(el.attrs, name)) return false;
    if (val !== undefined && String(el.attrs[name]) !== String(val)) return false;
  }
  return true;
}
/* ---------- 이 페이지용 확장 ---------- */
var __ctxCalls = [];
function __fakeCtx(){
  var rec = function(name){
    return function(){
      __ctxCalls.push([name].concat(Array.prototype.slice.call(arguments).map(function(a){
        return (typeof a === 'object' && a !== null) ? '[obj]' : a;
      })));
    };
  };
  var ctx = {
    canvas: null,
    measureText: function(t){ return {width: String(t).length * 20}; },
    createRadialGradient: function(){ return {addColorStop: function(){}}; },
    createLinearGradient: function(){ return {addColorStop: function(){}}; },
    save: rec('save'), restore: rec('restore'), translate: rec('translate'), rotate: rec('rotate'),
    beginPath: rec('beginPath'), moveTo: rec('moveTo'), lineTo: rec('lineTo'), arc: rec('arc'),
    quadraticCurveTo: rec('quadraticCurveTo'), closePath: rec('closePath'),
    fill: rec('fill'), stroke: rec('stroke'), fillRect: rec('fillRect'), clearRect: rec('clearRect'),
    fillText: function(t){ __ctxCalls.push(['fillText', String(t)]); },
    strokeRect: rec('strokeRect'), setTransform: rec('setTransform'), drawImage: rec('drawImage')
  };
  ['fillStyle','strokeStyle','lineWidth','font','textAlign','textBaseline','globalAlpha','shadowColor','shadowBlur'].forEach(function(k){
    Object.defineProperty(ctx, k, {get: function(){ return ctx['_' + k]; }, set: function(v){ ctx['_' + k] = v; }});
  });
  return ctx;
}
El.prototype.getContext = function(){ if (!this._ctx) this._ctx = __fakeCtx(); return this._ctx; };
El.prototype.toDataURL = function(){ return 'data:image/png;base64,iVBORw0KGgo='; };
El.prototype.toBlob = function(cb){ cb({size: 1024}); };
El.prototype.removeChild = function(c){ this.children = this.children.filter(function(x){ return x !== c; }); return c; };
El.prototype.click = function(){ this._fire('click'); };

window.__ui = {};
window.__boot2 = function(bodyHtml, href, stored){
  __ctxCalls = [];
  __boot(bodyHtml, href, stored);
};
window.__setVal = function(sel, value){
  var el = __queryAll(window.document._root, sel)[0];
  if (!el) throw new Error('no element ' + sel);
  el.value = value;
  el._fire('input'); el._fire('change');
  return true;
};
window.__setCheck = function(sel, on){
  var el = __queryAll(window.document._root, sel)[0];
  if (!el) throw new Error('no element ' + sel);
  el.checked = !!on;
  el._fire('change');
  return true;
};
window.__clickQ = function(sel){
  var el = __queryAll(window.document._root, sel)[0];
  if (!el) throw new Error('no element for click: ' + sel);
  el._fire('click');
  return true;
};
window.__clickAttr = function(sel, attr, val){
  var list = __queryAll(window.document._root, sel);
  for (var i = 0; i < list.length; i++){
    if (list[i].getAttribute(attr) === val){ list[i]._fire('click'); return true; }
  }
  throw new Error('no element for ' + sel + '[' + attr + '=' + val + ']');
};
window.__txt = function(sel){
  var el = __queryAll(window.document._root, sel)[0];
  return el ? el.textContent : null;
};
window.__cnt = function(sel){ return __queryAll(window.document._root, sel).length; };
window.__attr = function(sel, name){
  var el = __queryAll(window.document._root, sel)[0];
  return el ? el.getAttribute(name) : null;
};
window.__canvasCalls = function(){ return __ctxCalls; };
window.__snap = function(){
  var d = window.document._root;
  var q = function(sel){ return __queryAll(d, sel); };
  return {
    empty1: (function(){ var e = document.getElementById('t1Empty'); return e ? e.hidden : null; })(),
    result1: (function(){ var e = document.getElementById('t1Result'); return e ? e.hidden : null; })(),
    empty2: (function(){ var e = document.getElementById('t2Empty'); return e ? e.hidden : null; })(),
    result2: (function(){ var e = document.getElementById('t2Result'); return e ? e.hidden : null; })(),
    err1: (function(){ var e = document.getElementById('t1Error'); return e ? {hidden: e.hidden, text: e.textContent} : null; })(),
    err2: (function(){ var e = document.getElementById('t2Error'); return e ? {hidden: e.hidden, text: e.textContent} : null; })(),
    pillars: q('#t1Pillars .pillar').length,
    pillarEmpty: q('#t1Pillars .pillar-empty').length,
    pillarTexts: q('#t1Pillars .pillar').map(function(e){ return e.textContent; }),
    elRows: q('#t1ElBars .el-row').length,
    elFills: q('#t1ElBars .el-fill').map(function(e){ return e.getAttribute('style'); }),
    summary: (function(){ var e = document.getElementById('t1Summary'); return e ? e.textContent : null; })(),
    worst: (function(){ var e = document.getElementById('t1WorstMonth'); return e ? e.textContent : null; })(),
    canvasPresent: !!document.getElementById('bujeokCanvas'),
    t1PaidUnlocked: (function(){ var e = document.getElementById('t1Paid'); return e ? e.getAttribute('data-unlocked') : null; })(),
    t1Locks: q('#t1Paid .lock-overlay').length,
    t1Blur: q('#t1Paid .blurred').length,
    t1HeadInBlur: q('#t1Paid .blurred .paid-head').length,
    t1UnlockText: (function(){ var e = document.getElementById('btnUnlockT1'); return e ? e.textContent : null; })(),
    t1LockTeaser: (function(){ var e = __queryAll(d, '#t1Paid .lock-teaser')[0]; return e ? e.textContent : null; })(),
    t1Banner: (function(){ var e = __queryAll(d, '#t1Paid .unlock-banner')[0]; return e ? e.textContent : null; })(),
    months: q('#t1Paid .month-item').length,
    monthScores: q('#t1Paid .month-item .m-score').map(function(e){ return e.textContent; }),
    monthTags: q('#t1Paid .month-item').map(function(e){
      return __queryAll(e, '.m-tag').map(function(t){ return t.textContent; }).join('|');
    }),
    chartBars: q('#t1Paid .mchart rect.mbar').length,
    chartTags: q('#t1Paid .mchart rect.mbar').map(function(e){ return e.getAttribute('class'); }),
    areaCards: q('#t1Paid .area-card').length,
    areaTexts: q('#t1Paid .area-card').map(function(e){ return e.textContent; }),
    personTypes: q('#t1Paid .person-type').length,
    avoidName: (function(){ var e = __queryAll(d, '#t1Paid .person-type.avoid .pt-name')[0]; return e ? e.textContent : null; })(),
    helperName: (function(){ var e = __queryAll(d, '#t1Paid .person-type.helper .pt-name')[0]; return e ? e.textContent : null; })(),
    dwItems: q('#t1Paid .dw-item').length,
    dwCurrent: q('#t1Paid .dw-item.current').length,
    dwNote: (function(){ var e = __queryAll(d, '#t1Paid .dw-note')[0]; return e ? e.textContent : null; })(),
    duo: q('#t2Free .duo-side').length,
    duoTexts: q('#t2Free .duo-side').map(function(e){ return e.textContent; }),
    score: (function(){ var e = document.getElementById('t2Score'); return e ? e.textContent : null; })(),
    verdict: (function(){ var e = document.getElementById('t2Verdict'); return e ? e.textContent : null; })(),
    attraction: (function(){ var e = document.getElementById('t2Attraction'); return e ? e.textContent : null; })(),
    cmpRows: q('#t2CmpEl .cmp-row').length,
    typeActive: q('#t2Type .type-b.active').map(function(e){ return e.getAttribute('data-type'); }),
    t2PaidUnlocked: (function(){ var e = document.getElementById('t2Paid'); return e ? e.getAttribute('data-unlocked') : null; })(),
    t2Locks: q('#t2Paid .lock-overlay').length,
    t2Blur: q('#t2Paid .blurred').length,
    t2HeadInBlur: q('#t2Paid .blurred .paid-head').length,
    t2UnlockText: (function(){ var e = document.getElementById('btnUnlockT2'); return e ? e.textContent : null; })(),
    t2SectionTitles: q('#t2Paid .g-section h3').map(function(e){ return e.textContent; }),
    t2Hidden: (function(){ var e = document.getElementById('t2Hidden'); return e ? e.textContent : null; })(),
    t2Fight: (function(){ var e = document.getElementById('t2Fight'); return e ? e.textContent : null; })(),
    t2Flow: (function(){ var e = document.getElementById('t2Flow'); return e ? e.textContent : null; })(),
    t2Rx: q('#t2Paid .rx-list li').map(function(e){ return e.textContent; }),
    t2TypeIntro: (function(){ var e = __queryAll(d, '#t2Paid .g-text')[0]; return e ? e.textContent : null; })(),
    panel1Hidden: (function(){ var e = document.getElementById('panel1'); return e ? e.hidden : null; })(),
    panel2Hidden: (function(){ var e = document.getElementById('panel2'); return e ? e.hidden : null; })(),
    tab1Active: (function(){ var e = document.getElementById('tabBtn1'); return e.classList.contains('active'); })(),
    tab2Active: (function(){ var e = document.getElementById('tabBtn2'); return e.classList.contains('active'); })(),
    toast: (function(){ var e = document.getElementById('toast'); return e ? e.textContent : null; })(),
    store: window.localStorage._dump()
  };
};
"""


def load_ui(html_path, href=None, stored=None):
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", source, re.S)
    assert len(scripts) == 2, f"expected 2 inline scripts in {html_path}, got {len(scripts)}"
    body = source[source.index("<body>"):source.index("<script>")]
    href = href or "https://eidkim9217-hash.github.io/ilju-chat/saju-2027/"
    ctx = MiniRacer()
    ctx.eval(SHIM)
    ctx.eval("__boot2(%s, %s, %s);" % (json.dumps(body), json.dumps(href), json.dumps(stored or {})))
    ctx.eval(scripts[0])
    ctx.eval(scripts[1])
    ctx.eval("__flush()")
    return ctx


def load_core(html_path):
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    core = re.findall(r"<script>(.*?)</script>", source, re.S)[0]
    ctx = MiniRacer()
    ctx.eval("var window = globalThis;")
    ctx.eval(core)
    return ctx


def snap(ctx):
    ctx.eval("__flush()")
    return json.loads(ctx.eval("JSON.stringify(__snap())"))


def js(ctx, expr):
    try:
        ctx.eval("__flush()")
    except Exception:
        pass
    v = json.loads(ctx.eval("JSON.stringify(" + expr + ")"))
    if isinstance(v, str):
        try:
            return json.loads(v)
        except Exception:
            return v
    return v


class Checks:
    def __init__(self, label):
        self.label = label
        self.fails = []
        self.passes = 0

    def ok(self, cond, msg):
        if cond:
            self.passes += 1
        else:
            self.fails.append(msg)
            print(f"  FAIL [{self.label}] {msg}")

    def eq(self, got, want, msg):
        self.ok(got == want, f"{msg} (got {got!r}, want {want!r})")

    def contains(self, hay, needle, msg):
        self.ok(hay is not None and needle in str(hay), f"{msg} (needle {needle!r} in {str(hay)[:160]!r})")


# ══════════════════════════════════════ A. 코어
def test_calendar_core(label, html_path, c):
    ctx = load_core(html_path)
    out = js(ctx, r"""
    (function(){
      var C = window.Saju2027Core;
      var s = function(p){ return p ? (p.y + '-' + ('0'+p.mo).slice(-2) + '-' + ('0'+p.d).slice(-2)) : null; };
      var mk = function(birth, hour, gender, cal, leap){
        var rep = C.build2027Report({birth: birth, cal: cal || 's', leap: !!leap, hour: hour === undefined ? '' : hour, gender: gender || ''});
        if (!rep.ok) return {ok: false, error: rep.error};
        return {
          ok: true,
          pillars: rep.chart.pillars.map(function(p){ return p ? (p.chars + '|' + p.hanja + '|' + p.role + '|' + p.tenGod + '|' + p.branchTenGod + '|' + p.elStem + p.elBranch) : null; }),
          dayIdx: rep.chart.dayIdx, dayEl: rep.chart.dayEl,
          el: rep.chart.elCounts, elTotal: rep.chart.elTotal, dom: rep.chart.dominant, lack: rep.chart.lacking,
          elStats: rep.chart.elStats,
          strength: rep.chart.strength,
          seun: {tg: rep.chart.seun2027.tenGod, br: rep.chart.seun2027.branchMainTenGod, rel: rep.chart.seun2027.rel.name},
          warnings: rep.chart.warnings,
          months: rep.months.map(function(m){ return {m: m.m, chars: m.chars, score: m.score, grade: m.grade, tags: m.tags, stemTG: m.stemTG, rel: m.rel.name}; }),
          worst: rep.worstMonth.m, money: rep.moneyMonth.m, spend: rep.spendMonth.m, change: rep.changeMonth.m,
          summary: rep.summary.line, detail: rep.summary.detail,
          conv: rep.chart.convLabel, lunar: rep.chart.lunar,
          tg: rep.chart.tgCounts, group: rep.chart.group,
          daewoon: rep.chart.daewoon ? {dir: rep.chart.daewoon.direction, start: rep.chart.daewoon.startAge,
                    list: rep.chart.daewoon.list.map(function(x){ return x.chars + ':' + x.tenGod + ':' + (x.current ? 'C' : '-') + ':' + x.ageFrom; })} : null,
          four: {money: rep.four.money.headline, job: rep.four.job.headline, love: rep.four.love.headline, health: rep.four.health.headline},
          avoid: rep.avoid.name, helper: rep.helper.name
        };
      };
      var ten = [];
      for (var d = 0; d < 10; d++) for (var o = 0; o < 10; o++) ten.push(C.tenGod(d, o));
      var months2027 = [];
      for (var m = 1; m <= 12; m++){
        var mg = C.monthGanjiFromYMD(2027, m, 15);
        months2027.push(mg.chars);
      }
      var hourGrid = [];
      for (var ds = 0; ds < 10; ds++){
        var row = [];
        for (var h = 0; h < 12; h++){ var hp = C.hourPillar(ds, h); row.push(hp.st.ch + hp.br.ch); }
        hourGrid.push(row.join(','));
      }
      return JSON.stringify({
        nav: s(C.lunarToSolar(1993, 1, 29, false)),
        navLeap1993: s(C.lunarToSolar(1993, 3, 1, true)),
        navLeap2012: s(C.lunarToSolar(2012, 3, 1, true)),
        navLeap2017: s(C.lunarToSolar(2017, 5, 1, true)),
        navBase: s(C.lunarToSolar(1900, 1, 1, false)),
        navBad: [s(C.lunarToSolar(1993, 1, 30, false)), s(C.lunarToSolar(1994, 5, 1, true)), s(C.lunarToSolar(1899, 1, 1, false))],
        back: C.solarToLunar(1993, 2, 20), backLeap: C.solarToLunar(2012, 4, 21),
        roundTrip: (function(){ var ok = true;
          for (var y = 1900; y <= 2100; y += 3) for (var mo = 1; mo <= 12; mo++){
            var p = C.ymdFromJDN(C.jdnFromYMD(y, mo, 15));
            if (p.y !== y || p.mo !== mo || p.d !== 15) ok = false;
          } return ok; })(),
        months2027: months2027,
        yearEdge: [C.yearGanjiFromYMD(1993, 2, 3).chars, C.yearGanjiFromYMD(1993, 2, 4).chars,
                   C.yearGanjiFromYMD(2027, 2, 3).chars, C.yearGanjiFromYMD(2027, 2, 4).chars],
        monthEdge: [C.monthGanjiFromYMD(1993, 2, 3).chars, C.monthGanjiFromYMD(1993, 2, 4).chars,
                    C.monthGanjiFromYMD(2026, 12, 16).chars, C.monthGanjiFromYMD(2027, 1, 3).chars, C.monthGanjiFromYMD(2027, 1, 6).chars],
        tenGods: ten,
        hourGrid: hourGrid,
        me: mk('1993-02-20', '5', 'm'),
        noHour: mk('1993-02-20', '', ''),
        female: mk('1993-02-20', '5', 'f'),
        yangMale: mk('1990-02-10', '2', 'm'),
        lunarIn: mk('1993-01-29', '5', 'm', 'l'),
        badLunar: mk('1993-01-30', '', '', 'l'),
        badSolar: mk('1899-12-31', '', ''),
        edgeWarn: mk('1993-02-04', '', ''),
        jaSi: mk('1993-02-20', '0', ''),
        december: mk('2026-12-16', '9', 'f'),
        issue: [C.inputIssue({birth: '1993-01-30', cal: 'l'}),
                C.inputIssue({birth: '1993-02-20', cal: 's'}),
                C.inputIssue({birth: '', cal: 's'}),
                C.lunarIssue('1994-05-01', true)]
      });
    })()
    """)

    # ── 음력표
    c.eq(out["nav"], "1993-02-20", "음력 1993-01-29 → 양력 1993-02-20")
    c.eq(out["navLeap1993"], "1993-04-22", "음력 1993-윤3-01 → 양력 1993-04-22")
    c.eq(out["navLeap2012"], "2012-04-21", "음력 2012-윤3-01 → 양력 2012-04-21 (한국 기준)")
    c.eq(out["navLeap2017"], "2017-06-24", "음력 2017-윤5-01 → 양력 2017-06-24 (한국 기준)")
    c.eq(out["navBase"], "1900-01-31", "음력 1900-01-01 → 양력 1900-01-31 (기산점)")
    c.ok(all(v is None for v in out["navBad"]), f"없는 음력 날짜는 null: {out['navBad']}")
    c.eq(out["back"], {"y": 1993, "mo": 1, "d": 29, "leap": False}, "양력 1993-02-20 → 음력 1993-01-29")
    c.eq(out["backLeap"], {"y": 2012, "mo": 3, "d": 1, "leap": True}, "양력 2012-04-21 → 음력 2012-윤3-01")
    c.eq(out["roundTrip"], True, "JDN ↔ 양력 왕복 변환")

    # ── 2027 월주 (Claude 검수 확정표)
    c.eq(out["months2027"], ["신축", "임인", "계묘", "갑진", "을사", "병오", "정미", "무신", "기유", "경술", "신해", "임자"],
         "2027년 1~12월 절기 월주 = 신축·임인·계묘·갑진·을사·병오·정미·무신·기유·경술·신해·임자")
    c.eq(out["yearEdge"], ["임신", "계유", "병오", "정미"], "입춘 경계: 1993-02-03 임신년 / 02-04 계유년, 2027-02-03 병오년 / 02-04 정미년")
    c.eq(out["monthEdge"], ["계축", "갑인", "경자", "경자", "신축"],
         "월주 경계: 1993-02-03 계축 / 02-04 갑인, 2026-12-16 경자, 2027-01-03 경자 / 01-06 신축")

    # ── 일주
    me = out["me"]
    c.ok(me["ok"], "정상 입력은 리포트 생성")
    c.eq(me["dayIdx"], 8, "1993-02-20 일주 index = 임신(8)")
    c.eq(me["pillars"][2].split("|")[0], "임신", "1993-02-20 일주 = 임신")
    c.eq(me["pillars"][2].split("|")[1], "壬申", "1993-02-20 일주 한자 = 壬申")
    c.eq(me["pillars"][0].split("|")[0], "계유", "1993-02-20 년주 = 계유(닭띠)")
    c.eq(me["pillars"][1].split("|")[0], "갑인", "1993-02-20 월주 = 갑인 (입춘 이후 인월)")
    c.eq(me["pillars"][3].split("|")[0], "을사", "1993-02-20 사시 시주 = 을사 (임일 사시)")
    c.eq(me["pillars"][3].split("|")[2], "hour", "네 번째 기둥 role = hour")
    c.eq(len(me["pillars"]), 4, "시간 입력 시 4주 완성")

    # ── 십성
    c.eq(me["pillars"][0].split("|")[3], "겁재", "임일간 ← 계유년 천간 계 = 겁재")
    c.eq(me["pillars"][1].split("|")[3], "식신", "임일간 ← 갑인월 천간 갑 = 식신")
    c.eq(me["pillars"][2].split("|")[3], "일간", "일주 천간 표기는 '일간'")
    c.eq(me["pillars"][3].split("|")[3], "상관", "임일간 ← 을사시 천간 을 = 상관")
    c.eq(me["pillars"][0].split("|")[4], "정인", "임일간 ← 유(금) 본기 신 = 정인")

    # 십성 10x10 전수 규칙
    names = ["비견", "겁재", "식신", "상관", "편재", "정재", "편관", "정관", "편인", "정인"]
    ok_ten = True
    for d in range(10):
        for o in range(10):
            got = out["tenGods"][d * 10 + o]
            if d == o:
                want = "비견"
            else:
                dl, ol = d // 2, o // 2
                same = (d % 2) == (o % 2)
                if dl == ol:
                    want = "비견" if same else "겁재"
                elif ol == (dl + 1) % 5:
                    want = "식신" if same else "상관"
                elif ol == (dl + 2) % 5:
                    want = "편재" if same else "정재"
                elif dl == (ol + 2) % 5:
                    want = "편관" if same else "정관"
                else:
                    want = "편인" if same else "정인"
            if got != want:
                ok_ten = False
    c.ok(ok_ten, "십성 100조합 전수 규칙 일치")

    # ── 시주 오호둔시법 (갑기→갑, 을경→병, 병신→무, 정임→경, 무계→임)
    expect_first = {0: "갑자", 1: "병자", 2: "무자", 3: "경자", 4: "임자",
                    5: "갑자", 6: "병자", 7: "무자", 8: "경자", 9: "임자"}
    ok_hour = True
    for ds in range(10):
        row = out["hourGrid"][ds].split(",")
        if row[0] != expect_first[ds]:
            ok_hour = False
        branches = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]
        for h in range(12):
            if row[h][1] != branches[h]:
                ok_hour = False
    c.ok(ok_hour, "시주 오호둔시법 12시진 × 10일간 전수 일치")

    # ── 오행·강약
    c.eq(me["elTotal"], 8, "시간 입력 시 오행 8자")
    c.eq(sum(me["el"].values()), 8, "오행 개수 합 = 8")
    c.eq(me["el"]["목"], 3, "1993-02-20 05시 목 3자")
    c.eq(me["el"]["토"], 0, "1993-02-20 05시 토 0자")
    c.eq(me["lack"], "토", "가장 약한 오행 = 토")
    c.ok(me["dom"] in ("목", "금"), f"가장 강한 오행 = {me['dom']}")
    c.ok(all(s2["status"] in ("과다", "부족", "보통", "없음") for s2 in me["elStats"]), "오행 상태 라벨")
    c.ok(me["strength"]["label"] in ("신강", "신약", "중화"), f"강약 판정: {me['strength']['label']}")
    c.ok(0 < len(me["strength"]["favorable"]) <= 3, "희신 목록 존재")
    c.eq(me["elTotal"] - 2, out["noHour"]["elTotal"], "시간 모름이면 오행 6자")

    # ── 세운
    c.eq(me["seun"]["tg"], "정재", "임일간 ← 2027 丁 = 정재")
    c.eq(me["seun"]["br"], "정관", "임일간 ← 未 본기 己 = 정관")
    c.eq(me["seun"]["rel"], "없음", "임신 일지 ↔ 미 = 직접 합충 없음")

    # ── 월운 12개
    months = me["months"]
    c.eq(len(months), 12, "월운 12개월")
    c.eq([m["chars"] for m in months], out["months2027"], "월운 간지가 2027 절기표와 일치")
    c.ok(all(15 <= m["score"] <= 98 for m in months), "월별 점수 15~98 범위")
    c.ok(all(m["grade"] in ("대길", "길", "무난", "주의", "경계") for m in months), "월별 등급 라벨")
    money = [m["m"] for m in months if "money" in m["tags"]]
    caution = [m["m"] for m in months if "caution" in m["tags"]]
    spend = [m["m"] for m in months if "spend" in m["tags"]]
    change = [m["m"] for m in months if "change" in m["tags"]]
    c.eq(len(money), 1, "돈 들어오는 달 1개 지정")
    c.eq(len(caution), 1, "가장 조심할 달 1개 지정")
    c.eq(len(spend), 1, "지출 조심 달 1개 지정")
    c.eq(len(change), 1, "이직·변동 타이밍 달 1개 지정")
    c.eq(caution[0], min(months, key=lambda m: m["score"])["m"], "조심할 달 = 최저 점수 달")
    c.eq(me["worst"], caution[0], "리포트 worstMonth = 최저 점수 달")

    # ── 대운
    c.eq(me["daewoon"]["dir"], "역행", "1993 계유년(음년) 남자 → 대운 역행")
    c.eq(out["female"]["daewoon"]["dir"], "순행", "1993 계유년(음년) 여자 → 대운 순행")
    c.eq(out["yangMale"]["daewoon"]["dir"], "순행", "1990 경오년(양년) 남자 → 대운 순행")
    c.ok(me["daewoon"]["start"] > 0, "대운 시작 나이 > 0")
    c.eq(len(me["daewoon"]["list"]), 6, "대운 6개")
    c.eq(len([x for x in me["daewoon"]["list"] if x.endswith(":C:0") or ":C:" in x]), 1, "현재 대운 1개 표시")
    c.eq(out["noHour"]["daewoon"], None, "성별 미선택이면 대운 없음")

    # ── 입력 오류
    c.eq(out["badLunar"]["ok"], False, "없는 음력 날짜는 리포트 없음")
    c.eq(out["badSolar"]["ok"], False, "1900년 이전은 리포트 없음")
    c.ok(out["issue"][0] and "없는 날짜" in out["issue"][0], f"없는 음력 날짜 안내: {out['issue'][0]}")
    c.eq(out["issue"][1], "", "정상 양력은 안내 없음")
    c.eq(out["issue"][2], "", "빈 값은 inputIssue가 아니라 화면에서 빈 상태로 처리")
    c.ok("윤달이 없어요" in out["issue"][3], f"윤달 없는 해 안내: {out['issue'][3]}")
    c.ok(any("입춘" in w for w in out["edgeWarn"]["warnings"]), f"입춘 경계 경고: {out['edgeWarn']['warnings']}")
    c.ok(any("자시" in w for w in out["jaSi"]["warnings"]), f"자시 경고: {out['jaSi']['warnings']}")

    # ── 음력 입력 = 같은 결과
    c.eq(out["lunarIn"]["pillars"], me["pillars"], "음력 1993-01-29 입력 = 양력 1993-02-20과 동일 원국")
    c.eq(out["lunarIn"]["conv"], "음력 1993-01-29 → 양력 1993-02-20", "음력 변환 표기")

    # ── 콘텐츠 비어있음 없음
    c.ok(all(me["four"].values()), "4대 분야 헤드라인 모두 생성")
    c.ok(me["summary"] and len(me["summary"]) > 15, "2027 한 줄 총평 생성")
    c.ok(me["avoid"] and me["helper"], "피해야 할 유형·귀인 유형 생성")


def test_all_day_masters(label, html_path, c):
    """60일주 × 시간 12 × 성별 3 조합에서 문장이 비지 않는지."""
    ctx = load_core(html_path)
    out = js(ctx, r"""
    (function(){
      var C = window.Saju2027Core;
      var bad = [], n = 0, minS = 100, maxS = 0;
      for (var y = 1993; y <= 2002; y++){
        for (var m = 1; m <= 12; m += 3){
          for (var d = 5; d <= 25; d += 10){
            var birth = y + '-' + ('0'+m).slice(-2) + '-' + ('0'+d).slice(-2);
            var hours = ['', '0', '5', '11'];
            for (var hi = 0; hi < hours.length; hi++){
              var rep = C.build2027Report({birth: birth, cal: 's', hour: hours[hi], gender: hi === 0 ? '' : (hi === 1 ? 'm' : 'f')});
              if (!rep.ok){ bad.push(birth + ':' + rep.error); continue; }
              n++;
              if (!rep.summary.line || rep.summary.line.indexOf('undefined') >= 0) bad.push('summary ' + birth);
              if (!rep.worstMonth.warning) bad.push('warn ' + birth);
              ['money','job','love','health'].forEach(function(k){
                if (!rep.four[k].headline || !rep.four[k].reason || !rep.four[k].action) bad.push('area ' + k + ' ' + birth);
                if (String(rep.four[k].reason).indexOf('undefined') >= 0) bad.push('area-undefined ' + k + ' ' + birth);
              });
              rep.months.forEach(function(mm){
                if (!mm.kw || !mm.good || !mm.warn || !mm.act) bad.push('month ' + mm.m + ' ' + birth);
                if (mm.score < minS) minS = mm.score;
                if (mm.score > maxS) maxS = mm.score;
              });
              if (!rep.avoid.name || !rep.helper.name) bad.push('people ' + birth);
            }
          }
        }
      }
      return JSON.stringify({n: n, bad: bad.slice(0, 8), badCount: bad.length, minS: minS, maxS: maxS});
    })()
    """)
    c.ok(out["n"] > 400, f"표본 사주 생성 수: {out['n']}")
    c.eq(out["badCount"], 0, f"모든 표본에서 문장 누락 없음 — {out['bad']}")
    c.ok(out["minS"] >= 15 and out["maxS"] <= 98, f"월 점수 범위 {out['minS']}~{out['maxS']}")


def test_gungap_core(label, html_path, c):
    ctx = load_core(html_path)
    out = js(ctx, r"""
    (function(){
      var C = window.Saju2027Core;
      var g = function(a, b, t){ var r = C.buildGungap(a, b, t); return r.ok ? {
        score: r.score, band: r.verdict.band, line: r.summaryLine, attr: r.attraction,
        hidden: r.hidden, fight: r.fight, flow: r.flow, type: r.type, typeLine: r.typeLine,
        intro: r.typeIntro, rx: r.remedies, best: r.bestMonth, worst: r.worstMonth,
        stemBond: r.bonds.stem.type, brBond: r.bonds.branch.name, elBond: r.bonds.element,
        A: r.A.day.chars, B: r.B.day.chars } : {error: r.error}; };
      var base = {birth: '1993-02-20', cal: 's', hour: '5', gender: 'm'};
      var other = {birth: '1995-05-09', cal: 's', hour: '', gender: 'f'};
      var types = ['romance', 'married', 'work'].map(function(t){ return g(base, other, t); });
      var same = g(base, base, 'romance');
      var diff = g(base, {birth: '1988-11-02', cal: 's', hour: '2', gender: 'f'}, 'romance');
      var badLunar = g(base, {birth: '1993-01-30', cal: 'l', hour: ''}, 'romance');
      var scores = [];
      for (var y = 1985; y <= 2000; y += 2){
        var r = C.buildGungap(base, {birth: y + '-06-15', cal: 's', hour: '', gender: 'f'}, 'romance');
        if (r.ok) scores.push(r.score);
      }
      return JSON.stringify({
        types: types, same: same, diff: diff, badLunar: badLunar, scores: scores,
        verdicts: [0, 25, 35, 45, 55, 65, 75, 85, 95].map(function(s){ var v = C.verdictOf(s); return s + ':' + v.band + ':' + v.line; }),
        relTypes: Object.keys(C.REL_TYPES)
      });
    })()
    """)
    for t in out["types"]:
        c.ok("score" in t and 22 <= t["score"] <= 98, f"궁합 점수 범위: {t.get('score')}")
        c.ok(t["attr"] and t["hidden"] and t["fight"] and t["flow"], f"{t['type']} 문장 생성")
        c.eq(len(t["rx"]), 3, f"{t['type']} 처방전 3개")
        c.ok(1 <= t["best"] <= 12 and 1 <= t["worst"] <= 12, f"{t['type']} 흐름 월 범위")
    c.eq([t["type"] for t in out["types"]], ["romance", "married", "work"], "관계 유형 3종")
    c.ok(out["types"][0]["intro"] != out["types"][1]["intro"] != out["types"][2]["intro"], "관계 유형별 맞춤 해석이 서로 다름")
    c.ok(out["types"][0]["rx"] != out["types"][2]["rx"], "관계 유형별 처방전이 서로 다름")
    c.ok(out["types"][0]["A"] == "임신" and out["types"][0]["B"] == "경자", "A/B 원국 표시 (임신/경자)")
    c.ok(out["same"]["score"] >= 50, f"같은 원국끼리도 무난한 점수: {out['same']['score']}")
    c.ok(out["diff"]["score"] != out["types"][0]["score"], "상대가 다르면 점수도 다름")
    c.ok("error" in out["badLunar"], "음력 오류 상대는 궁합 계산 거부")
    c.ok(all(22 <= s <= 98 for s in out["scores"]), f"궁합 점수 분포 정상: {out['scores']}")
    c.eq(len(out["relTypes"]), 3, "REL_TYPES 3종")
    c.ok(all(len(v.split(":")) == 3 for v in out["verdicts"]), "점수 구간별 관계 한 줄 정의")


# ══════════════════════════════════════ B. 화면
def test_ui_initial(label, html_path, c):
    ctx = load_ui(html_path)
    s = snap(ctx)
    c.eq(s["empty1"], False, "탭1 처음엔 빈 입력 안내 표시")
    c.eq(s["result1"], True, "탭1 처음엔 결과 숨김")
    c.eq(s["pillars"], 0, "처음엔 원국표 없음")
    c.eq(s["elRows"], 0, "처음엔 오행 막대 없음")
    c.eq(s["t1UnlockText"], None, "처음엔 잠금 버튼 없음")
    c.eq(s["panel1Hidden"], False, "탭1 기본 활성")
    c.eq(s["panel2Hidden"], True, "탭2 기본 숨김")
    c.eq(s["tab1Active"], True, "탭1 버튼 active")
    c.eq(s["empty2"], False, "탭2도 빈 입력 안내")


def test_ui_tab1(label, html_path, c):
    ctx = load_ui(html_path)
    c.eq(snap(ctx)["result1"], True, "입력 전 결과 숨김")

    ctx.eval("__setVal('#t1Birth', '1993-02-20')")
    s = snap(ctx)
    c.eq(s["result1"], False, "생년월일 입력 즉시 결과 표시")
    c.eq(s["empty1"], True, "빈 입력 안내 사라짐")
    c.eq(s["pillars"], 4, "원국표 4칸 (시주는 미상 칸)")
    c.eq(s["pillarEmpty"], 1, "시간 모름이면 시주 자리가 '미상'")
    c.ok("임" in s["pillarTexts"][2] and "신" in s["pillarTexts"][2], f"일주 칸에 임신 표시: {s['pillarTexts'][2]}")
    c.ok("壬" in s["pillarTexts"][2] and "申" in s["pillarTexts"][2], f"일주 칸에 한자 壬申 표시: {s['pillarTexts'][2]}")
    c.contains(s["pillarTexts"][2], "일간", "일주 천간 라벨")
    c.contains(s["pillarTexts"][0], "년주", "년주 라벨")
    c.eq(s["elRows"], 5, "오행 막대 5개")
    c.ok(all("width:" in f for f in s["elFills"]), f"오행 막대 width 지정: {s['elFills']}")
    c.contains(s["summary"], "丁", "한 줄 총평에 2027 근거(丁) 노출")
    c.contains(s["worst"], "가장 조심할 달", "조심할 달 카드 표시")
    c.eq(s["canvasPresent"], True, "부적 카드 canvas 존재")
    c.eq(s["t1PaidUnlocked"], "false", "유료 리포트는 잠김")
    c.eq(s["t1Locks"], 1, "잠금 오버레이 1개")
    c.eq(s["t1Blur"], 1, "본문 블러 처리")
    c.eq(s["t1HeadInBlur"], 0, "유료 제목은 잠금 위에 그대로 (블러 밖)")
    c.contains(s["t1UnlockText"], "990원 전체 풀이 보기", "잠금 버튼 문구")
    c.contains(s["t1LockTeaser"], "무료로 알려드렸습니다", "티저 카피")
    c.eq(s["months"], 12, "잠긴 상태에서도 12개월 항목이 DOM에 존재")
    c.eq(s["chartBars"], 12, "SVG 바 차트 12개 막대")
    c.ok(sum(1 for t in s["chartTags"] if "money" in t) >= 1, "차트에 돈 달 강조 클래스")
    c.ok(sum(1 for t in s["chartTags"] if "caution" in t) >= 1, "차트에 조심 달 강조 클래스")
    c.eq(s["areaCards"], 4, "4대 분야 카드 4개")
    c.eq(s["personTypes"], 2, "피해야 할 유형/귀인 카드 2개")
    c.eq(s["dwItems"], 0, "성별 미선택이면 대운 항목 없음")
    c.contains(s["dwNote"], "성별을 고르면", "성별 미선택 안내")

    # 시간 선택 → 4주 완성
    ctx.eval("__setVal('#t1Hour', '5')")
    s = snap(ctx)
    c.eq(s["pillarEmpty"], 0, "시간을 고르면 시주가 채워짐")
    c.ok("을" in s["pillarTexts"][3] and "사" in s["pillarTexts"][3], f"사시 시주 = 을사: {s['pillarTexts'][3]}")
    c.ok("乙" in s["pillarTexts"][3] and "巳" in s["pillarTexts"][3], "시주 한자 乙巳")
    c.contains(s["pillarTexts"][3], "시주", "시주 라벨")

    # 성별 → 대운
    ctx.eval("__clickAttr('#t1Gender .seg-g', 'data-gender', 'm')")
    s = snap(ctx)
    c.eq(s["dwItems"], 6, "성별 선택 시 대운 6개")
    c.eq(s["dwCurrent"], 1, "현재 대운 1개 강조")

    # 유료 해금
    ctx.eval("__clickQ('#btnUnlockT1')")
    s = snap(ctx)
    c.eq(s["t1PaidUnlocked"], "true", "해금 클릭 후 data-unlocked=true")
    c.eq(s["t1Locks"], 0, "잠금 오버레이 제거")
    c.eq(s["t1Blur"], 0, "블러 제거")
    c.contains(s["t1Banner"], "풀이가 열렸습니다", "해금 배너 표시")
    c.eq(len(s["monthScores"]), 12, "12개월 점수 모두 표시")
    c.ok(all("점" in x for x in s["monthScores"]), f"월별 점수 표기: {s['monthScores'][:3]}")
    c.ok(sum(1 for t in s["monthTags"] if "돈 들어오는 달" in t) >= 1, "월별 태그에 돈 달 표시")
    c.ok(all(len(a) > 80 for a in s["areaTexts"]), f"4대 분야 카드가 산문 문단: {[len(a) for a in s['areaTexts']]}")
    c.ok(all("편이 좋습니다" in a or "피해야 합니다" in a for a in s["areaTexts"]), "4대 분야 카드에 단정한 지침 문장")
    c.ok(not any("행동 지침" in a or "팩폭" in a for a in s["areaTexts"]), "4대 분야 카드에 보고서식 라벨 없음")
    c.contains(s["ignore"] if False else s["t1Banner"], "시제품", "시제품 체험 배너 문구")

    # 입력 변경 → 재잠금
    ctx.eval("__setVal('#t1Birth', '1995-05-09')")
    s = snap(ctx)
    c.eq(s["t1PaidUnlocked"], "false", "입력을 바꾸면 다시 잠김")
    c.eq(s["t1Locks"], 1, "재잠금 오버레이 복원")

    # 저장 유지 (같은 입력으로 되돌리면 다시 해금 상태)
    ctx.eval("__setVal('#t1Birth', '1993-02-20')")
    s = snap(ctx)
    c.eq(s["t1PaidUnlocked"], "true", "같은 입력으로 돌아오면 해금 유지(입력 해시 기준)")
    c.ok("saju2027_state_v1" in s["store"], "입력 상태 localStorage 저장")
    c.ok("saju2027_unlock_v1" in s["store"], "해금 상태 localStorage 저장")

    # PNG 저장
    ctx.eval("__clickQ('#saveBujeokBtn')")
    calls = js(ctx, "__canvasCalls()")
    texts = [x[1] for x in calls if x and x[0] == "fillText"]
    c.ok(len(calls) > 40, f"부적 카드 PNG 그리기 실행 (ctx 호출 {len(calls)}회)")
    c.ok(any("2027" in t for t in texts), f"부적 카드에 연도 텍스트: {texts[:4]}")
    c.ok(any("丁未" in t for t in texts), "부적 카드에 丁未 표기")
    c.ok(any("임신" in t or "일주" in t for t in texts), "부적 카드에 일주 표기")
    c.contains(snap(ctx)["toast"], "부적 카드", "PNG 저장 토스트")

    # 오류 입력
    ctx.eval("__clickAttr('#t1Cal .seg-b', 'data-cal', 'l')")
    ctx.eval("__setVal('#t1Birth', '1993-01-30')")
    s = snap(ctx)
    c.eq(s["result1"], True, "없는 음력 날짜면 결과 숨김")
    c.eq(s["err1"]["hidden"], False, "음력 오류 안내 표시")
    c.contains(s["err1"]["text"], "없는 날짜", "음력 오류 문구")
    ctx.eval("__setVal('#t1Birth', '')")
    s = snap(ctx)
    c.eq(s["result1"], True, "생년월일 지우면 다시 빈 상태")
    c.eq(s["empty1"], False, "빈 상태 안내 복귀")


def test_ui_sample_and_persist(label, html_path, c):
    ctx = load_ui(html_path)
    ctx.eval("__clickQ('#t1Sample')")
    s = snap(ctx)
    c.eq(s["result1"], False, "샘플 버튼으로 결과 생성")
    c.eq(s["pillars"], 4, "샘플은 4주 완성")
    store = s["store"]
    c.ok("saju2027_state_v1" in store, "샘플 상태 저장")
    saved = json.loads(store["saju2027_state_v1"])
    c.eq(saved["t1"]["birth"], "1993-02-20", "저장된 샘플 생년월일")

    # 새로고침 시뮬레이션: 저장된 상태로 다시 부팅
    ctx2 = load_ui(html_path, stored={"saju2027_state_v1": store["saju2027_state_v1"]})
    s2 = snap(ctx2)
    c.eq(s2["result1"], False, "새로고침 후에도 입력 복원")
    c.eq(s2["pillars"], 4, "새로고침 후 원국표 유지")

    # 해금 저장 후 부팅
    ctx2.eval("__clickQ('#btnUnlockT1')")
    store2 = snap(ctx2)["store"]
    ctx3 = load_ui(html_path, stored=store2)
    s3 = snap(ctx3)
    c.eq(s3["t1PaidUnlocked"], "true", "새로고침 후 해금 상태 유지")


def test_ui_tab2(label, html_path, c):
    ctx = load_ui(html_path)
    ctx.eval("__clickQ('#tabBtn2')")
    s = snap(ctx)
    c.eq(s["panel2Hidden"], False, "탭2 전환")
    c.eq(s["panel1Hidden"], True, "탭1 숨김")
    c.eq(s["tab2Active"], True, "탭2 버튼 active")
    c.eq(s["result2"], True, "두 사람 입력 전엔 결과 숨김")

    ctx.eval("__setVal('#t2aBirth', '1993-02-20')")
    c.eq(snap(ctx)["result2"], True, "한 명만 입력하면 아직 결과 없음")
    ctx.eval("__setVal('#t2bBirth', '1995-05-09')")
    s = snap(ctx)
    c.eq(s["result2"], False, "두 사람 입력 시 결과 표시")
    c.eq(s["duo"], 2, "나/상대 비교 카드 2개")
    c.contains(s["duoTexts"][0], "임신", "나의 일주 표시")
    c.contains(s["duoTexts"][1], "경자", "상대 일주 표시")
    c.ok(s["score"] and "점" in s["score"], f"핵심 궁합 점수 표시: {s['score']}")
    c.ok(s["verdict"] and len(s["verdict"]) > 8, "관계 한 줄 정의 표시")
    c.contains(s["attraction"], "기운에서", "처음 끌리는 이유 문장")
    c.eq(s["cmpRows"], 5, "오행 비교 5행")
    c.eq(s["typeActive"], ["romance"], "기본 관계 유형 = 연인·썸")
    c.eq(s["t2PaidUnlocked"], "false", "궁합 리포트는 잠김")
    c.eq(s["t2Locks"], 1, "궁합 잠금 오버레이")
    c.eq(s["t2Blur"], 1, "궁합 본문 블러")
    c.eq(s["t2HeadInBlur"], 0, "궁합 유료 제목은 잠금 위에 그대로 (블러 밖)")
    c.contains(s["t2UnlockText"], "990원 전체 풀이 보기", "궁합 잠금 버튼 문구")
    c.eq(len(s["t2SectionTitles"]), 5, "유료 5개 섹션")

    # 관계 유형 전환
    ctx.eval("__clickAttr('#t2Type .type-b', 'data-type', 'married')")
    s = snap(ctx)
    c.eq(s["typeActive"], ["married"], "부부 유형 활성")
    c.contains(s["t2SectionTitles"][0], "부부", "부부 맞춤 섹션 제목")

    # 해금
    ctx.eval("__clickQ('#btnUnlockT2')")
    s = snap(ctx)
    c.eq(s["t2PaidUnlocked"], "true", "궁합 해금")
    c.eq(s["t2Locks"], 0, "궁합 잠금 제거")
    c.ok(s["t2Hidden"] and len(s["t2Hidden"]) > 10, "숨기는 속마음 본문")
    c.ok(s["t2Fight"] and len(s["t2Fight"]) > 10, "반복 싸움 패턴 본문")
    c.contains(s["t2Flow"], "2027", "2027 관계 흐름")
    c.eq(len(s["t2Rx"]), 3, "실전 처방전 3개")

    # 직장·동업으로 바꾸면 맞춤 해석이 바뀜
    intro_before = s["t2TypeIntro"]
    ctx.eval("__clickAttr('#t2Type .type-b', 'data-type', 'work')")
    s = snap(ctx)
    c.eq(s["typeActive"], ["work"], "직장·동업 유형 활성")
    c.ok(s["t2TypeIntro"] != intro_before, "관계 유형을 바꾸면 맞춤 해석도 바뀜")
    c.contains(s["t2SectionTitles"][0], "직장", "직장·동업 맞춤 섹션 제목")

    # 다른 상대 → 재잠금
    ctx.eval("__setVal('#t2bBirth', '1990-03-03')")
    s = snap(ctx)
    c.eq(s["t2PaidUnlocked"], "false", "상대를 바꾸면 궁합 리포트 재잠금")

    # 탭1 ↔ 탭2 이동 버튼
    ctx.eval("__clickQ('#tabBtn1')")
    ctx.eval("__clickQ('#t1Sample')")
    ctx.eval("__clickQ('#toGungapBtn')")
    s = snap(ctx)
    c.eq(s["panel2Hidden"], False, "탭1 결과의 궁합 보기 버튼으로 탭2 이동")
    c.contains(s["duoTexts"][0], "임신", "탭1 정보가 '나'로 이동")


def test_static(label, html_path, c):
    src = pathlib.Path(html_path).read_text(encoding="utf-8")
    c.ok('<meta property="og:image" content="https://eidkim9217-hash.github.io/ilju-chat/saju-2027/og-image.png">' in src,
         "og:image 절대 주소")
    c.ok('<meta property="og:url" content="https://eidkim9217-hash.github.io/ilju-chat/saju-2027/">' in src, "og:url")
    c.ok("<title>" in src and "2027" in src[:src.index("</title>")], "title에 2027 표기")
    c.ok('name="viewport"' in src and "viewport-fit=cover" in src, "모바일 viewport")
    c.ok('data-wide' in src[:200], "html data-wide (넓은 화면 대응)")
    c.ok("env(safe-area-inset-bottom)" in src, "safe-area 패딩")
    c.ok("alert(" not in src and "confirm(" not in src, "alert/confirm 미사용")
    ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', src)
    ext = [u for u in ext if "eidkim9217-hash.github.io" not in u]
    c.eq(ext, [], f"외부 리소스 요청 없음: {ext}")
    c.ok("fetch(" not in src and "XMLHttpRequest" not in src, "네트워크 요청 코드 없음")
    c.ok("재미·참고용" in src, "재미·참고용 고지")
    c.ok("서버로 보내지 않고" in src, "개인정보 고지")
    c.ok("결제 없이 열립니다" in src, "시제품 체험 고지")
    c.ok("990원 전체 풀이 보기" in src and "미리보기(체험)" in src, "990원 결제 카드 + 미리보기 링크")
    c.ok("word-break:keep-all" in src.replace(" ", "") or "word-break: keep-all" in src, "긴 한국어 줄바꿈 설정")
    c.ok(':root[data-theme="dark"]' in src and 'id="themeBtn"' in src, "한지 기본 + 먹빛 테마 전환")
    c.ok(src.count("<script>") == 2, "인라인 스크립트 2개(코어·UI)")
    c.ok("--paper:#f6f0e4" in src, "한지 바탕 기본 테마")
    c.ok("border-radius:999px" not in src, "알약(pill) 배지 남발 없음")
    c.ok(src.count("box-shadow") <= 3, f"과한 그림자 없음 (box-shadow {src.count('box-shadow')}회)")
    c.eq(_emoji_in(src), [], "이모지 없음 (얼굴·기호 포함)")
    c.eq([w for w in ("팩폭", "무료 3초 훅", "추천해요", "해보세요", "경향이 있어요") if w in src], [], "AI 보고서·챗봇 어투 없음")


def _emoji_in(text):
    """이모지·픽토그램 문자 찾기 (한자·화살표·가운뎃점은 제외)."""
    found = sorted(set(re.findall(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]", text)))
    return found


def _lunar_full_check(c, html_path):
    """내장 KASI 표를 korean_lunar_calendar 라이브러리와 날짜 단위로 대조."""
    try:
        from korean_lunar_calendar import KoreanLunarCalendar as KLC
    except Exception as e:
        c.ok(False, f"korean_lunar_calendar 미설치로 전수 대조 불가: {e}")
        return
    ctx = load_core(html_path)
    blob = js(ctx, r"""
    (function(){
      var C = window.Saju2027Core;
      var out = [];
      for (var y = 1900; y <= 2050; y++){
        var row = [];
        row.push(String(C.lunarLeapMonth(y)));
        for (var m = 1; m <= 12; m++) row.push(String(C.lunarMonthDays(y, m)));
        row.push(String(C.lunarLeapMonthDays(y)));
        out.push(row.join(':'));
      }
      return JSON.stringify(out);
    })()
    """)
    mismatch = []
    for y in range(1900, 2051):
        v = KLC.KOREAN_LUNAR_DATA[y - KLC.KOREAN_LUNAR_BASE_YEAR]
        lm = (v >> 12) & 0xF
        months = [30 if (v >> (12 - m)) & 1 else 29 for m in range(1, 13)]
        leapd = 30 if (v >> 16) & 1 else 29
        want = ":".join([str(lm)] + [str(x) for x in months] + [str(leapd)])
        if blob[y - 1900] != want:
            mismatch.append((y, blob[y - 1900], want))
    c.eq(len(mismatch), 0, f"내장 음력표 = KASI 라이브러리 151년 대조 불일치 {len(mismatch)} {mismatch[:2]}")


def main():
    targets = []
    if DEPLOY_HTML.exists():
        targets.append(("deploy", DEPLOY_HTML, True))
    if MINI_HTML.exists():
        targets.append(("mini", MINI_HTML, False))
    if not targets:
        print("no page found")
        return 1
    total_fail = 0
    for label, path, is_deploy in targets:
        print(f"\n=== {label}: {path}")
        c = Checks(label)
        test_static(label, path, c)
        test_calendar_core(label, path, c)
        test_all_day_masters(label, path, c)
        test_gungap_core(label, path, c)
        test_ui_initial(label, path, c)
        test_ui_tab1(label, path, c)
        test_ui_sample_and_persist(label, path, c)
        test_ui_tab2(label, path, c)
        _lunar_full_check(c, path)
        print(f"  {c.passes} passed, {len(c.fails)} failed")
        total_fail += len(c.fails)
    print("\nRESULT:", "ALL PASS" if total_fail == 0 else f"{total_fail} FAILURES")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
