#!/usr/bin/env python3
"""일주단톡방 페이지 동작 테스트.

Node 없이 py_mini_racer(V8) + 가벼운 DOM 셈으로 실제 페이지의 인라인 스크립트를
그대로 실행해 다음을 검증한다.
  1) 처음 열면 샘플 4인이 아니라 빈 2칸으로 시작하고 안내 문구가 뜬다
  2) 1명 입력 -> 일주 카드 즉시 생성, 2명 입력 -> 역할극 카드·시뮬레이션 생성
  3) 샘플 4인방 구경 버튼이 동작한다
  4) 입춘 기준 년주 띠와 일주 동물이 구분돼 표시된다 (1993-02-20 => 닭띠/원숭이)
  5) 배포판의 ?m= 초대 링크·동일 상태 재방문 동작
"""
import json
import pathlib
import re
import sys

from py_mini_racer import MiniRacer

HERE = pathlib.Path(__file__).resolve().parent
DEPLOY_HTML = HERE.parent / "index.html"
MINI_HTML = HERE.parents[2] / "mini-apps" / "ilju-chat" / "index.html"

SHIM = r"""
function __decodeEnt(s){
  return String(s).replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
}
var __nodeSeq = 0;
function __toDash(k){ return String(k).replace(/[A-Z]/g, function(m){ return '-' + m.toLowerCase(); }); }
function ClassList(el){ this.el = el; }
ClassList.prototype._arr = function(){ return (this.el.attrs['class'] || '').split(/\s+/).filter(Boolean); };
ClassList.prototype._set = function(a){ this.el.attrs['class'] = a.join(' '); };
ClassList.prototype.add = function(){ var a = this._arr(); for (var i=0;i<arguments.length;i++){ if (a.indexOf(arguments[i]) < 0) a.push(arguments[i]); } this._set(a); };
ClassList.prototype.remove = function(){ var rm = Array.prototype.slice.call(arguments), a = this._arr().filter(function(x){ return rm.indexOf(x) < 0; }); this._set(a); };
ClassList.prototype.contains = function(c){ return this._arr().indexOf(c) >= 0; };
ClassList.prototype.toggle = function(c, force){
  var has = this.contains(c);
  var on = (force === undefined) ? !has : !!force;
  if (on) this.add(c); else this.remove(c);
  return on;
};
function El(tag){
  this.tag = String(tag || 'div').toLowerCase();
  this.attrs = {};
  this.children = [];
  this.textParts = [];
  this.parent = null;
  this._listeners = {};
  this._value = undefined;
  this._html = null;
  this.classList = new ClassList(this);
  __nodeSeq++;
}
Object.defineProperty(El.prototype, 'id', { get: function(){ return this.attrs['id'] || ''; } });
Object.defineProperty(El.prototype, 'className', {
  get: function(){ return this.attrs['class'] || ''; },
  set: function(v){ this.attrs['class'] = String(v); }
});
Object.defineProperty(El.prototype, 'hidden', {
  get: function(){ return Object.prototype.hasOwnProperty.call(this.attrs, 'hidden'); },
  set: function(v){ if (v) this.attrs['hidden'] = ''; else delete this.attrs['hidden']; }
});
Object.defineProperty(El.prototype, 'disabled', {
  get: function(){ return Object.prototype.hasOwnProperty.call(this.attrs, 'disabled'); },
  set: function(v){ if (v) this.attrs['disabled'] = ''; else delete this.attrs['disabled']; }
});
Object.defineProperty(El.prototype, 'value', {
  get: function(){ return this._value !== undefined ? this._value : (this.attrs['value'] || ''); },
  set: function(v){ this._value = String(v == null ? '' : v); this.attrs['value'] = this._value; }
});
Object.defineProperty(El.prototype, 'textContent', {
  get: function(){
    var s = this.textParts.join('');
    for (var i=0;i<this.children.length;i++) s += this.children[i].textContent;
    return s;
  },
  set: function(v){ this.children = []; this.textParts = [v == null ? '' : String(v)]; this._html = null; }
});
Object.defineProperty(El.prototype, 'innerHTML', {
  get: function(){
    if (this._html !== null) return this._html;
    var out = this.textParts.join('');
    for (var i=0;i<this.children.length;i++){
      var c = this.children[i];
      var attrs = '';
      for (var k in c.attrs) attrs += ' ' + k + '="' + String(c.attrs[k]).replace(/"/g, '&quot;') + '"';
      if (c.tag === '#text') out += c.textParts.join('');
      else out += '<' + c.tag + attrs + '>' + c.innerHTML + '</' + c.tag + '>';
    }
    return out;
  },
  set: function(v){
    this._html = String(v == null ? '' : v);
    this.children = []; this.textParts = [];
    var frag = __parseHTML(this._html, null);
    this.children = frag.children; this.textParts = frag.textParts;
    for (var i=0;i<this.children.length;i++) this.children[i].parent = this;
  }
});
Object.defineProperty(El.prototype, 'dataset', {
  get: function(){
    var self = this;
    return new Proxy({}, {
      get: function(t, k){ return self.attrs['data-' + __toDash(k)]; },
      set: function(t, k, v){ self.attrs['data-' + __toDash(k)] = String(v); return true; }
    });
  }
});
Object.defineProperty(El.prototype, 'offsetWidth', { get: function(){ return 0; } });
El.prototype.setAttribute = function(k, v){ this.attrs[String(k).toLowerCase()] = String(v); };
El.prototype.getAttribute = function(k){ var v = this.attrs[String(k).toLowerCase()]; return v === undefined ? null : v; };
El.prototype.appendChild = function(c){ this.children.push(c); c.parent = this; return c; };
El.prototype.addEventListener = function(type, fn){ (this._listeners[type] = this._listeners[type] || []).push(fn); };
El.prototype._fire = function(type, ev){
  var list = this._listeners[type] || [];
  ev = ev || {};
  ev.type = type; ev.target = this;
  if (!ev.preventDefault) ev.preventDefault = function(){};
  for (var i=0;i<list.length;i++) list[i].call(this, ev);
};
El.prototype.focus = function(){};
El.prototype.select = function(){};
El.prototype.setSelectionRange = function(){};
El.prototype.scrollIntoView = function(){};
El.prototype.querySelectorAll = function(sel){ return __queryAll(this, sel); };
El.prototype.querySelector = function(sel){ var a = __queryAll(this, sel); return a.length ? a[0] : null; };

var __VOID = {area:1,base:1,br:1,col:1,embed:1,hr:1,img:1,input:1,link:1,meta:1,param:1,source:1,track:1,wbr:1};
function __parseHTML(html, parent){
  var root = new El('#fragment');
  var stack = [root];
  var re = /<!--[\s\S]*?-->|<\/([a-zA-Z][\w:-]*)\s*>|<([a-zA-Z][\w:-]*)((?:"[^"]*"|'[^']*'|[^>"'])*)>|([^<]+)/g;
  var m;
  while ((m = re.exec(html))){
    if (m[1]){
      var name = m[1].toLowerCase();
      for (var i = stack.length - 1; i >= 1; i--){
        if (stack[i].tag === name){ stack.length = i; break; }
      }
    } else if (m[2]){
      var nm = m[2].toLowerCase();
      var el = new El(nm);
      var attrStr = m[3] || '';
      var are = /([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+)))?/g;
      var a;
      while ((a = are.exec(attrStr))){
        var val = a[2] !== undefined ? a[2] : (a[3] !== undefined ? a[3] : (a[4] !== undefined ? a[4] : ''));
        el.attrs[a[1].toLowerCase()] = __decodeEnt(val);
      }
      stack[stack.length - 1].appendChild(el);
      if (!__VOID[nm] && !/\/\s*$/.test(attrStr)) stack.push(el);
    } else if (m[4]){
      var t = __decodeEnt(m[4]);
      if (t) stack[stack.length - 1].textParts.push(t);
    }
  }
  return root;
}
function __matchPart(el, part){
  if (!el || !el.tag) return false;
  var mm;
  if (part.charAt(0) === '#' && /^#[\w-]+$/.test(part)) return el.id === part.slice(1);
  mm = /^([a-zA-Z][\w-]*)?(?:\.([\w-]+))?(?:\[([\w-]+)\])?$/.exec(part);
  if (!mm) return false;
  if (mm[1] && el.tag !== mm[1].toLowerCase()) return false;
  if (mm[2] && !el.classList.contains(mm[2])) return false;
  if (mm[3] && !Object.prototype.hasOwnProperty.call(el.attrs, mm[3])) return false;
  return true;
}
function __walk(root, out){
  for (var i=0;i<root.children.length;i++){
    var c = root.children[i];
    out.push(c);
    __walk(c, out);
  }
  return out;
}
function __queryAll(root, sel){
  var groups = String(sel).split(',').map(function(s){ return s.trim(); }).filter(Boolean);
  var all = __walk(root, []);
  var res = [];
  groups.forEach(function(g){
    var parts = g.split(/\s+/);
    all.forEach(function(el){
      if (!__matchPart(el, parts[parts.length - 1])) return;
      if (parts.length > 1){
        var pi = parts.length - 2;
        var p = el.parent;
        while (p && pi >= 0){
          if (__matchPart(p, parts[pi])) pi--;
          p = p.parent;
        }
        if (pi >= 0) return;
      }
      if (res.indexOf(el) < 0) res.push(el);
    });
  });
  return res;
}

/* ---------- 브라우저 전역 폴리필 ---------- */
var window = globalThis;
window.window = window;
var B64C = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
window.btoa = function(s){
  var out = '';
  for (var i = 0; i < s.length; i += 3){
    var c1 = s.charCodeAt(i) & 255;
    var c2 = (i + 1 < s.length) ? (s.charCodeAt(i + 1) & 255) : NaN;
    var c3 = (i + 2 < s.length) ? (s.charCodeAt(i + 2) & 255) : NaN;
    out += B64C.charAt(c1 >> 2);
    out += B64C.charAt(((c1 & 3) << 4) | (isNaN(c2) ? 0 : (c2 >> 4)));
    out += isNaN(c2) ? '=' : B64C.charAt(((c2 & 15) << 2) | (isNaN(c3) ? 0 : (c3 >> 6)));
    out += isNaN(c3) ? '=' : B64C.charAt(c3 & 63);
  }
  return out;
};
window.atob = function(s){
  s = String(s).replace(/[^A-Za-z0-9+/=]/g, '');
  var out = '';
  for (var i = 0; i < s.length; i += 4){
    var n1 = B64C.indexOf(s.charAt(i)), n2 = B64C.indexOf(s.charAt(i + 1));
    var n3 = s.charAt(i + 2) === '=' ? -1 : B64C.indexOf(s.charAt(i + 2));
    var n4 = s.charAt(i + 3) === '=' ? -1 : B64C.indexOf(s.charAt(i + 3));
    out += String.fromCharCode((n1 << 2) | (n2 >> 4));
    if (n3 >= 0) out += String.fromCharCode(((n2 & 15) << 4) | (n3 >> 2));
    if (n3 >= 0 && n4 >= 0) out += String.fromCharCode(((n3 & 3) << 6) | n4);
  }
  return out;
};
window.TextEncoder = function(){};
window.TextEncoder.prototype.encode = function(str){
  var s = unescape(encodeURIComponent(String(str)));
  var arr = new Uint8Array(s.length);
  for (var i = 0; i < s.length; i++) arr[i] = s.charCodeAt(i);
  return arr;
};
window.TextDecoder = function(){};
window.TextDecoder.prototype.decode = function(bytes){
  var s = '';
  for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
  return decodeURIComponent(escape(s));
};
function URLSearchParams(q){
  this.q = String(q == null ? '' : q).replace(/^\?/, '');
}
URLSearchParams.prototype._pairs = function(){
  if (!this.q) return [];
  return this.q.split('&').map(function(p){
    var i = p.indexOf('=');
    var k = (i < 0 ? p : p.slice(0, i)).replace(/\+/g, ' ');
    var v = (i < 0 ? '' : p.slice(i + 1)).replace(/\+/g, ' ');
    return [decodeURIComponent(k), decodeURIComponent(v)];
  });
};
URLSearchParams.prototype.get = function(k){
  var ps = this._pairs();
  for (var i = 0; i < ps.length; i++) if (ps[i][0] === k) return ps[i][1];
  return null;
};
URLSearchParams.prototype.has = function(k){ return this.get(k) !== null; };
URLSearchParams.prototype.delete = function(k){
  this.q = this._pairs().filter(function(p){ return p[0] !== k; })
    .map(function(p){ return encodeURIComponent(p[0]) + '=' + encodeURIComponent(p[1]); }).join('&');
};
URLSearchParams.prototype.toString = function(){ return this.q; };
window.URLSearchParams = URLSearchParams;
function URLPoly(href){
  this.href = String(href);
  this._parse();
}
URLPoly.prototype._parse = function(){
  var mm = /^(https?:\/\/[^?#]*)([^?#]*)(\?[^#]*)?(#.*)?$/.exec(this.href) || [null, '', '', '', ''];
  this.origin = mm[1]; this.pathname = mm[2] || '/'; this.search = mm[3] || ''; this.hash = mm[4] || '';
  var self = this;
  var sp = new URLSearchParams(this.search);
  this.searchParams = {
    has: function(k){ return sp.has(k); },
    get: function(k){ return sp.get(k); },
    delete: function(k){ sp.delete(k); self.search = sp.q ? '?' + sp.q : ''; }
  };
};
URLPoly.prototype.toString = function(){ return this.origin + this.pathname + this.search + this.hash; };
window.URL = URLPoly;

var __timers = [];
var __timerSeq = 0;
window.setTimeout = function(fn, ms){ var id = ++__timerSeq; __timers.push({id: id, fn: fn}); return id; };
window.clearTimeout = function(id){ __timers = __timers.filter(function(t){ return t.id !== id; }); };
window.__flush = function(){
  var guard = 0;
  while (__timers.length && guard < 50){
    var batch = __timers; __timers = [];
    for (var i = 0; i < batch.length; i++){ try { batch[i].fn(); } catch(e){ throw e; } }
    guard++;
  }
  return true;
};
var __store = {};
window.localStorage = {
  getItem: function(k){ return Object.prototype.hasOwnProperty.call(__store, k) ? __store[k] : null; },
  setItem: function(k, v){ __store[k] = String(v); },
  removeItem: function(k){ delete __store[k]; },
  _dump: function(){ return JSON.parse(JSON.stringify(__store)); }
};
var __loc = { href: 'https://eidkim9217-hash.github.io/ilju-chat/', search: '' };
function __syncLoc(){
  var mm = /^(https?:\/\/[^?#]*)([^?#]*)(\?[^#]*)?(#.*)?$/.exec(__loc.href) || [null, '', '/', '', ''];
  __loc.search = mm[3] || '';
}
window.location = __loc;
window.history = {
  _calls: [],
  replaceState: function(a, b, url){
    this._calls.push(String(url));
    if (url === undefined || url === null) return;
    url = String(url);
    if (/^https?:\/\//.test(url)) __loc.href = url;
    else __loc.href = 'https://eidkim9217-hash.github.io' + (url.charAt(0) === '/' ? url : '/' + url);
    __syncLoc();
  }
};
window.navigator = { clipboard: null };
window.console = console;

window.document = {
  _root: null,
  createElement: function(tag){ return new El(tag); },
  getElementById: function(id){
    var all = __walk(this._root, []);
    for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i];
    return null;
  },
  querySelectorAll: function(sel){ return __queryAll(this._root, sel); },
  querySelector: function(sel){ var a = __queryAll(this._root, sel); return a.length ? a[0] : null; }
};

window.__boot = function(bodyHtml, href, stored){
  __loc.href = href || 'https://eidkim9217-hash.github.io/ilju-chat/';
  __syncLoc();
  __store = {};
  if (stored){ for (var k in stored) __store[k] = stored[k]; }
  var root = new El('#document');
  root.children = __parseHTML(bodyHtml, null).children;
  root.children.forEach(function(c){ c.parent = root; });
  var body = root.children.find(function(c){ return c.tag === 'body'; }) || root;
  window.document._root = root;
  window.document.body = body;
  window.__body = body;
};

window.__rowEls = function(){ return __queryAll(window.document._root, '.mrow'); };
window.__state = function(){
  var rows = __queryAll(window.document._root, '.mrow').map(function(r){
    var nameIn = r.querySelector('.in-name'), birthIn = r.querySelector('.in-birth');
    var chip = r.querySelector('.mchip');
    return {
      name: nameIn ? nameIn.value : null,
      birth: birthIn ? birthIn.value : null,
      namePh: nameIn ? (nameIn.attrs['placeholder'] || '') : '',
      chip: chip ? chip.textContent : ''
    };
  });
  var cards = __queryAll(window.document._root, '.icard').map(function(c){ return c.textContent; });
  var room = window.document.getElementById('roomCard');
  var actions = window.document.getElementById('cardActions');
  var simBody = window.document.getElementById('simBody');
  var iljuBox = window.document.getElementById('iljuCards');
  var banner = window.document.getElementById('inviteBanner');
  var reset = window.document.getElementById('resetSample');
  var toast = window.document.getElementById('toast');
  return {
    rows: rows,
    rowCount: rows.length,
    cards: cards,
    cardCount: cards.length,
    iljuHtml: iljuBox ? iljuBox.innerHTML : '',
    roomHtml: room ? room.innerHTML : '',
    roomChatCards: __queryAll(room, '.chatcard').length,
    chatCards: __queryAll(room, '.chatcard').length,
    actionsHidden: actions ? actions.hidden : null,
    saveHidden: window.document.getElementById('saveCardBtn') ? window.document.getElementById('saveCardBtn').hidden : null,
    copyHidden: window.document.getElementById('copyInviteBtn') ? window.document.getElementById('copyInviteBtn').hidden : null,
    simHtml: simBody ? simBody.innerHTML : '',
    simText: simBody ? simBody.textContent : '',
    simChat: __queryAll(simBody, '.chat').length,
    resetLabel: reset ? reset.textContent : '',
    toastText: toast ? toast.textContent : '',
    bannerHidden: banner ? banner.hidden : null,
    bannerText: banner ? banner.textContent : '',
    href: __loc.href,
    search: __loc.search,
    store: window.localStorage._dump(),
    memberListHtml: window.document.getElementById('memberList').innerHTML
  };
};
window.__type = function(rowIndex, which, value){
  var rows = __queryAll(window.document._root, '.mrow');
  var row = rows[rowIndex];
  var input = row.querySelector(which === 'name' ? '.in-name' : '.in-birth');
  input.value = value;
  input._fire('input');
  return true;
};
window.__click = function(sel){
  var el = __queryAll(window.document._root, sel)[0];
  if (!el) throw new Error('no element for click: ' + sel);
  el._fire('click');
  return true;
};
"""


def load_page(html_path, href=None, stored=None):
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    scripts = re.findall(r"<script>(.*?)</script>", source, re.S)
    assert len(scripts) == 2, f"expected 2 inline scripts in {html_path}, got {len(scripts)}"
    body = source[source.index("<body>"):source.index("<script>")]
    href = href or "https://eidkim9217-hash.github.io/ilju-chat/"
    ctx = MiniRacer()
    ctx.eval(SHIM)
    ctx.eval("__boot(%s, %s, %s);" % (json.dumps(body), json.dumps(href), json.dumps(stored or {})))
    ctx.eval(scripts[0])
    ctx.eval(scripts[1])
    return ctx


def state(ctx):
    return json.loads(ctx.eval("JSON.stringify(__state())"))


def flush(ctx):
    ctx.eval("__flush()")


def type_text(ctx, row, which, value):
    ctx.eval("__type(%s, %s, %s)" % (row, json.dumps(which), json.dumps(value)))
    flush(ctx)
    return state(ctx)


def click(ctx, selector):
    ctx.eval("__click(%s)" % json.dumps(selector))
    flush(ctx)
    return state(ctx)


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


def test_core(label, html_path, c):
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    core = re.findall(r"<script>(.*?)</script>", source, re.S)[0]
    ctx = MiniRacer()
    ctx.eval("var window = globalThis;")
    ctx.eval(core)
    out = json.loads(ctx.eval("""
    (function(){
      const C = window.IljuCore;
      const m = b => { const x = C.metaOf({name:'t', birth:b}); return x ? {
        idx:x.idx, chars:x.chars, hanja:x.hanja, animal:x.br.animal,
        year:x.yearGanji.chars, yearAnimal:x.yearGanji.animal, before:x.yearGanji.beforeIpchun,
        same:x.sameZodiac, label:x.zodiacLabel } : null; };
      return JSON.stringify({
        me: m('1993-02-20'),
        before: m('1991-02-03'),
        bday1993: m('1993-02-04'),
        bday1993Prev: m('1993-02-03'),
        newYear: m('1984-02-04'),
        same: m('1990-02-10'),
        invalid: [C.metaOf({name:'t', birth:''}), C.metaOf({name:'t', birth:'1993-02-30'}), C.iljuFromBirth('abc'), C.metaOf({name:'t', birth:'1899-12-31'})]
      });
    })()
    """))
    me = out["me"]
    c.eq(me["idx"], 8, "1993-02-20 일주 index = 임신(8)")
    c.eq(me["chars"], "임신", "1993-02-20 일주 = 임신")
    c.eq(me["hanja"], "壬申", "1993-02-20 일주 한자 = 壬申")
    c.eq(me["animal"], "원숭이", "1993-02-20 일주 동물 = 원숭이")
    c.eq(me["year"], "계유", "1993-02-20 년주 = 계유")
    c.eq(me["yearAnimal"], "닭", "1993-02-20 띠 = 닭")
    c.eq(me["same"], False, "1993-02-20 띠와 일주 동물은 다름")
    c.ok("닭띠(계유년)" in me["label"] and "원숭이(임신일주)" in me["label"], f"라벨 구분 표기: {me['label']}")
    c.eq(out["before"]["year"], "경오", "입춘 전(1991-02-03)은 전년도 경오년")
    c.eq(out["before"]["yearAnimal"], "말", "입춘 전(1991-02-03) 띠 = 말")
    c.eq(out["before"]["before"], True, "1991-02-03 beforeIpchun 플래그")
    c.eq(out["bday1993"]["year"], "계유", "1993-02-04(입춘일)은 계유년")
    c.eq(out["bday1993Prev"]["year"], "임신", "1993-02-03은 임신년")
    c.eq(out["newYear"]["year"], "갑자", "1984-02-04는 갑자년")
    c.eq(out["same"]["same"], True, "1990-02-10은 띠와 일주 동물이 같음")
    c.ok("일주도 말" in out["same"]["label"], f"같을 때 표기: {out['same']['label']}")
    c.ok(all(v is None for v in out["invalid"]), f"잘못된 생년월일은 null: {out['invalid']}")


def test_static(label, html_path, c):
    src = pathlib.Path(html_path).read_text(encoding="utf-8")
    c.ok("👀 샘플 4인방으로 먼저 구경하기" in src, "샘플 버튼 라벨 변경")
    c.ok("↺ 샘플 4인으로 되돌리기" not in src, "예전 샘플 버튼 라벨 제거")
    c.ok("띠</b>는 태어난 해, <b>일주 동물</b>은 태어난 날의 동물이라 서로 다를 수 있어요" in src, "02 섹션 부제에 띠/일주 구분 설명")
    c.ok("입춘" in src and "2월 4일" in src, "입춘 기준 띠 설명")
    c.ok("yearGanjiFromYMD" in src and "zodiacLabel" in src, "년주 띠 계산 코드 존재")
    c.ok("blankMembers(2)" in src, "초기 빈 2칸 코드 존재")
    c.ok("닭띠(계유년)" in src and "임신(壬申)" in src, "푸터 예시 띠/일주 병기")


def test_flow(label, html_path, is_deploy, c):
    # 1) 처음 열기: 빈 2칸
    ctx = load_page(html_path)
    st = state(ctx)
    c.eq(st["rowCount"], 2, "처음 열면 빈 입력칸 2개")
    c.ok(all(r["name"] == "" and r["birth"] == "" for r in st["rows"]), f"처음 입력칸은 비어 있음: {st['rows']}")
    c.eq(st["rows"][0]["namePh"], "나", "첫 칸 이름 placeholder = 나")
    c.eq(st["rows"][1]["namePh"], "친구 1", "둘째 칸 이름 placeholder = 친구 1")
    c.ok(not any(n in st["memberListHtml"] + st["iljuHtml"] + st["roomHtml"] + st["simHtml"] for n in ["정훈", "태오", "수빈", "유진"]), "처음엔 샘플 4인 이름이 채워지지 않음")
    c.ok("생년월일을 입력하면" in st["rows"][0]["chip"], "빈 칸 chip 안내 문구")
    c.ok("생년월일을 입력하면" in st["iljuHtml"] and "일주 카드가 바로" in st["iljuHtml"], "02 빈 상태 안내")
    c.ok("생년월일을 입력하면" in st["roomHtml"] and "역할극 카드" in st["roomHtml"], "03 빈 상태 안내")
    c.ok("생년월일을 입력하면" in st["simText"] and "2명 이상" in st["simText"], "04 빈 상태 안내")
    c.eq(st["actionsHidden"], True, "빈 상태에선 03 버튼 숨김")
    c.eq(st["resetLabel"], "👀 샘플 4인방으로 먼저 구경하기", "샘플 구경 버튼")
    c.eq(st["cardCount"], 0, "처음엔 일주 카드 없음")
    c.eq(st["chatCards"], 0, "처음엔 역할극 카드 없음")

    # 2) 1명 입력 -> 바로 일주 카드
    st = type_text(ctx, 0, "name", "정훈")
    st = type_text(ctx, 0, "birth", "1993-02-20")
    c.eq(st["cardCount"], 1, "1명 입력 시 일주 카드 1장 생성")
    card = st["cards"][0] if st["cards"] else ""
    c.ok("정훈" in card, f"카드에 이름: {card[:80]}")
    c.ok("임신(壬申)" in card, "카드에 임신(壬申)")
    c.ok("🐔 닭띠(계유년)" in card and "일주 동물: 🐵 원숭이(임신일주)" in card, f"카드에 띠/일주 동물 구분 표기: {card[:120]}")
    c.ok("일주(태어난 날) 동물" in card, "카드에 일주 동물 캡션")
    c.ok("닭띠(계유년)" in st["rows"][0]["chip"] and "원숭이(임신일주)" in st["rows"][0]["chip"], f"멤버 chip에 띠/일주 구분: {st['rows'][0]['chip']}")
    c.eq(st["chatCards"], 0, "1명일 땐 역할극 카드 아직 없음")
    c.ok("2명 이상" in st["roomHtml"], "1명일 땐 2명 이상 안내")
    c.eq(st["simChat"], 0, "1명일 땐 시뮬레이션 없음")
    c.ok("한 명 더 입력하면" in st["simText"], "1명일 땐 한 명 더 입력 안내")
    stored_members = json.loads(st["store"].get("ilju.members.v1", "[]"))
    c.ok(any(m.get("birth") == "1993-02-20" for m in stored_members), "입력값이 localStorage에 저장")

    # 3) 2명 입력 -> 역할극 카드 + 시뮬레이션
    st = type_text(ctx, 1, "name", "친구")
    st = type_text(ctx, 1, "birth", "1995-05-09")
    c.eq(st["cardCount"], 2, "2명 입력 시 일주 카드 2장")
    c.eq(st["chatCards"], 1, "2명 입력 시 역할극 카드 생성")
    c.eq(st["actionsHidden"], False, "역할극 카드 버튼 표시")
    c.ok("닭띠(계유년)" in st["roomHtml"] and "💰" not in st["roomHtml"], "역할극 카드 렌더")
    c.ok("🐔 닭띠(계유년) · 일주 동물: 🐵 원숭이(임신일주)" in st["roomHtml"], "역할극 카드 멤버 줄에 띠/일주 구분")
    c.ok("🐷 돼지띠(을해년) · 일주 동물: 🐭 쥐(경자일주)" in st["roomHtml"], "둘째 멤버 띠/일주 구분")
    c.ok(st["simChat"] >= 1, "2명 입력 시 시뮬레이션 채팅 생성")
    c.ok("990원" in st["simHtml"] or "시제품" in st["simHtml"], "시뮬레이션 잠금/풀버전 렌더")
    if is_deploy:
        c.ok("?m=" in st["href"], "입력 후 URL에 ?m= 공유 링크 반영")
        c.ok("1993-02-20" not in st["href"], "URL은 인코딩된 상태")

    # 4) 띠와 일주 동물이 같은 경우
    st = type_text(ctx, 0, "birth", "1990-02-10")
    card = next((x for x in st["cards"] if "정훈" in x), "")
    c.ok("말띠 · 일주도 말(병오일주)" in card, f"같은 동물일 때 표기: {card[:120]}")

    # 5) 샘플 구경 버튼
    ctx2 = load_page(html_path)
    st = click(ctx2, "#resetSample")
    c.eq(st["rowCount"], 4, "샘플 버튼 → 4명 로드")
    c.eq([r["name"] for r in st["rows"]], ["정훈", "태오", "수빈", "유진"], "샘플 4인 이름")
    c.eq(st["cardCount"], 4, "샘플 4인 일주 카드 4장")
    c.eq(st["chatCards"], 1, "샘플 4인 역할극 카드")
    c.ok(st["simChat"] >= 1, "샘플 4인 시뮬레이션")
    c.ok("샘플 4인방" in st["toastText"], f"샘플 토스트: {st['toastText']}")
    c.ok("🐔 닭띠(계유년) · 일주 동물: 🐵 원숭이(임신일주)" in st["cards"][0], "샘플 첫 카드 띠/일주 표기")
    c.ok("🐴 말띠(경오년)" in st["cards"][1] and "용(갑진일주)" in st["cards"][1], f"태오(1991-02-03, 입춘 전) 카드 표기: {st['cards'][1][:120]}")


def test_deploy_url(label, html_path, c):
    # 초대 링크로 열기: 내용이 저장값과 다르면 초대 배너
    payload = [["친구", "1995-05-09"]]
    encoded = _encode_room(payload)
    href = "https://eidkim9217-hash.github.io/ilju-chat/?m=" + encoded
    ctx = load_page(html_path, href=href)
    st = state(ctx)
    c.eq(st["rowCount"], 1, "초대 링크 → 1명 로드")
    c.eq(st["rows"][0]["name"], "친구", "초대 링크 이름")
    c.eq(st["bannerHidden"], False, "초대 링크 배너 표시")
    c.ok("초대 링크" in st["bannerText"], "초대 배너 문구")
    stored = st["store"]

    # 같은 링크를 다시 열면(이미 내 저장값과 같음) 초대 배너 없이 그대로
    ctx = load_page(html_path, href=href, stored=stored)
    st2 = state(ctx)
    c.eq(st2["rowCount"], 1, "같은 링크 재방문 → 그대로 1명")
    c.eq(st2["bannerHidden"], True, "같은 링크 재방문 땐 초대 배너 숨김")

    # 빈칸만 담긴 ?m= 링크는 무시하고 빈 2칸으로 시작
    href_blank = "https://eidkim9217-hash.github.io/ilju-chat/?m=" + _encode_room([["", ""], ["", ""]])
    ctx = load_page(html_path, href=href_blank)
    st = state(ctx)
    c.eq(st["rowCount"], 2, "빈 ?m= 링크 → 빈 2칸")
    c.eq(st["bannerHidden"], True, "빈 ?m= 링크는 초대 배너 없음")

    # 이름만 입력할 땐 ?m= 파라미터를 만들지 않고, 생년월일을 넣으면 만든다
    ctx = load_page(html_path)
    st = type_text(ctx, 0, "name", "정훈")
    c.ok("m=" not in st["search"], f"생년월일 없을 땐 ?m= 없음: {st['search']}")
    st = type_text(ctx, 0, "birth", "1993-02-20")
    c.ok("?m=" in st["search"], "생년월일 입력 후 ?m= 생성")


def _encode_room(pairs):
    import base64
    raw = json.dumps(pairs, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def main():
    targets = [("deploy", DEPLOY_HTML, True)]
    if MINI_HTML.exists():
        targets.append(("mini-app", MINI_HTML, False))
    else:
        print(f"(skip mini-app: {MINI_HTML} not found)")
    total_fails = 0
    for label, path, is_deploy in targets:
        print(f"== {label}: {path} ==")
        if not path.exists():
            print("  missing file")
            total_fails += 1
            continue
        c = Checks(label)
        for fn in ("test_static", "test_core"):
            try:
                if fn == "test_static":
                    test_static(label, path, c)
                else:
                    test_core(label, path, c)
            except Exception as e:
                c.ok(False, f"{fn} raised {type(e).__name__}: {e}")
        for fn, call in (
            ("flow", lambda: test_flow(label, path, is_deploy, c)),
        ):
            try:
                call()
            except Exception as e:
                import traceback
                traceback.print_exc()
                c.ok(False, f"{fn} raised {type(e).__name__}: {e}")
        if is_deploy:
            try:
                test_deploy_url(label, path, c)
            except Exception as e:
                import traceback
                traceback.print_exc()
                c.ok(False, f"deploy_url raised {type(e).__name__}: {e}")
        print(f"  passed={c.passes} failed={len(c.fails)}")
        total_fails += len(c.fails)
    print("ALL PASS" if total_fails == 0 else f"{total_fails} FAILURES")
    return 1 if total_fails else 0


if __name__ == "__main__":
    sys.exit(main())
