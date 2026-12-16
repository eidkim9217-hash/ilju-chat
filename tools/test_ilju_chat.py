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
window.__rowState = function(r){
  var nameIn = r.querySelector('.in-name'), birthIn = r.querySelector('.in-birth');
  var chip = r.querySelector('.mchip');
  var segs = r.querySelectorAll('.seg-b').map(function(b){ return {cal: b.attrs['data-cal'], on: b.attrs['aria-pressed'] === 'true'}; });
  var onSeg = segs.filter(function(s){ return s.on; })[0];
  var leapWrap = r.querySelector('.leap');
  var leapBox = r.querySelector('.in-leap');
  var lab = r.querySelector('.birth-lab');
  return {
    name: nameIn ? nameIn.value : null,
    birth: birthIn ? birthIn.value : null,
    namePh: nameIn ? (nameIn.attrs['placeholder'] || '') : '',
    birthMax: birthIn ? (birthIn.attrs['max'] || '') : '',
    chip: chip ? chip.textContent : '',
    chipHtml: chip ? chip.innerHTML : '',
    segs: segs,
    cal: onSeg ? onSeg.cal : null,
    leap: leapBox ? !!leapBox.checked : null,
    leapShown: leapWrap ? !leapWrap.hidden : null,
    leapText: leapWrap ? leapWrap.textContent : '',
    lab: lab ? lab.textContent : ''
  };
};
window.__state = function(){
  var rows = __queryAll(window.document._root, '.mrow').map(window.__rowState);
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
    simTitle: window.document.getElementById('simTitle') ? window.document.getElementById('simTitle').textContent : '',
    simMeta: window.document.getElementById('simMeta') ? window.document.getElementById('simMeta').textContent : '',
    tasteText: (function(){ var t = __queryAll(simBody, '.taste')[0]; return t ? t.textContent : ''; })(),
    tasteMonth: (function(){ var t = __queryAll(simBody, '.taste-month')[0]; return t ? t.textContent : ''; })(),
    rpBlocks: __queryAll(simBody, '.rp-block').length,
    rpHeads: __queryAll(simBody, '.rp-h').map(function(e){ return e.textContent; }),
    simLocked: __queryAll(simBody, '.lock-overlay').length,
    simBlur: __queryAll(simBody, '.locked-report').length,
    lockTitle: (function(){ var t = __queryAll(simBody, '.lock-title')[0]; return t ? t.textContent : ''; })(),
    protoBtnText: (function(){ var t = __queryAll(simBody, '#btnUnlockProto')[0]; return t ? t.textContent : ''; })(),
    payBtnText: (function(){ var t = __queryAll(simBody, '#btnUnlockPay')[0]; return t ? t.textContent : ''; })(),
    payNoticeHidden: (function(){ var t = __queryAll(simBody, '#payNotice')[0]; return t ? t.hidden : null; })(),
    unlockBanner: (function(){ var t = __queryAll(simBody, '.unlock-banner')[0]; return t ? t.textContent : ''; })(),
    relockBtnText: (function(){ var t = __queryAll(simBody, '#relockBtn')[0]; return t ? t.textContent : ''; })(),
    statusRows: __queryAll(simBody, '.st-row').length,
    badges: __queryAll(simBody, '.st-badge').map(function(e){ return e.textContent; }),
    statusNames: __queryAll(simBody, '.st-name').map(function(e){ return e.textContent; }),
    pairNames: __queryAll(simBody, '.rp-pair .rp-names').map(function(e){ return e.textContent; }),
    roomTeaser: (function(){ var t = __queryAll(room, '.cc-teaser')[0]; return t ? t.textContent : ''; })(),
    roomBubbles: __queryAll(room, '.cc-bubble').length,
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
window.__clickSeg = function(rowIndex, cal){
  var row = __queryAll(window.document._root, '.mrow')[rowIndex];
  if (!row) throw new Error('no row ' + rowIndex);
  var btn = row.querySelectorAll('.seg-b').filter(function(b){ return b.attrs['data-cal'] === cal; })[0];
  if (!btn) throw new Error('no segment ' + cal + ' in row ' + rowIndex);
  btn._fire('click');
  return true;
};
window.__toggleLeap = function(rowIndex, on){
  var row = __queryAll(window.document._root, '.mrow')[rowIndex];
  if (!row) throw new Error('no row ' + rowIndex);
  var el = row.querySelector('.in-leap');
  if (!el) throw new Error('no leap input in row ' + rowIndex);
  el.checked = !!on;
  el._fire('change');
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


def click_seg(ctx, row, cal):
    ctx.eval("__clickSeg(%s, %s)" % (row, json.dumps(cal)))
    flush(ctx)
    return state(ctx)


def toggle_leap(ctx, row, on):
    ctx.eval("__toggleLeap(%s, %s)" % (row, "true" if on else "false"))
    flush(ctx)
    return state(ctx)


def load_core(html_path):
    """페이지의 코어 스크립트(DOM 없음)만 V8 에 올린다."""
    source = pathlib.Path(html_path).read_text(encoding="utf-8")
    core = re.findall(r"<script>(.*?)</script>", source, re.S)[0]
    ctx = MiniRacer()
    ctx.eval("var window = globalThis;")
    ctx.eval(core)
    return ctx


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


def test_month_core(label, html_path, c):
    """월운(절기 기준 월간지) 계산 + 이달의 관계 경보·귀인 리포트 생성."""
    ctx = load_core(html_path)
    out = json.loads(ctx.eval(r"""
    (function(){
      const C = window.IljuCore;
      const mm = (y, mo, d) => { const x = C.monthGanjiFromYMD(y, mo, d); return x ? {
        idx:x.idx, chars:x.chars, hanja:x.hanja, name:x.name, label:x.label, shortLabel:x.shortLabel,
        stem:x.stem, branch:x.branch, stemEl:x.stemEl, branchEl:x.branchEl, term:x.term } : null; };
      const sample = [
        {name:'정훈', birth:'1993-02-20'},
        {name:'태오', birth:'1991-02-03'},
        {name:'수빈', birth:'1995-05-09'},
        {name:'유진', birth:'1995-11-23'}
      ];
      const toList = arr => arr.map((s, i) => { const mt = C.metaOf(s); return {id:i+1, name:s.name, birth:s.birth, cal:'s', leap:false, meta:mt, dn:s.name}; });
      const list = toList(sample);
      const data = C.buildCardData(list, new Date(2026, 11, 16, 12, 0, 0));
      const data2 = C.buildCardData(list, new Date(2026, 11, 16, 12, 0, 0));
      const dataJun = C.buildCardData(list, new Date(2026, 5, 15, 12, 0, 0));
      const two = toList([{name:'정훈', birth:'1993-02-20'}, {name:'친구', birth:'1995-05-09'}]);
      const d2 = C.buildCardData(two, new Date(2026, 11, 16));
      const six = toList([
        {name:'정훈', birth:'1993-02-20'}, {name:'태오', birth:'1991-02-03'}, {name:'수빈', birth:'1995-05-09'},
        {name:'유진', birth:'1995-11-23'}, {name:'민지', birth:'1998-07-07'}, {name:'준호', birth:'1988-03-15'}
      ]);
      const d6 = C.buildCardData(six, new Date(2026, 11, 16));
      const mDec = C.monthGanjiFromYMD(2026, 12, 16);
      const profs = list.map(m => C.monthProfileOf(m.meta, mDec));
      const ma = C.metaOf({name:'x', birth:'1990-02-10'});          // 병오일주 (지지 오)
      const pChung = C.monthProfileOf(ma, mDec);
      let pStemHap = null, stemHapBirth = null;
      for (let mo = 1; mo <= 12 && !pStemHap; mo++){
        for (let d = 1; d <= 28 && !pStemHap; d++){
          const b = '1995-' + String(mo).padStart(2,'0') + '-' + String(d).padStart(2,'0');
          const mt = C.metaOf({name:'y', birth:b});
          if (mt && mt.stem === 1){ pStemHap = C.monthProfileOf(mt, mDec); stemHapBirth = b; }
        }
      }
      let badMonth = 0, count = 0;
      for (let y = 2024; y <= 2027; y++) for (let mo = 1; mo <= 12; mo++) for (let d = 1; d <= 28; d++){
        const x = C.monthGanjiFromYMD(y, mo, d);
        count++;
        if (!x || x.idx % 10 !== x.stem || x.idx % 12 !== x.branch || !x.name.endsWith('월') || Math.abs(x.year - y) > 1) badMonth++;
      }
      const D = (dt) => ({month: dt.month.name, monthLabel: dt.month.label,
        counts: dt.report.counts, sumLen: dt.report.summary.length,
        np: dt.report.nervous.length, bp: dt.report.benefactors.length, ap: dt.report.avoidPairs.length,
        stLen: dt.report.status.length, badges: dt.report.status.map(s => s.badge),
        statusOk: dt.report.status.every(s => ['🟢 순항','🟡 말조심','🔴 예민주의','✨ 귀인운'].indexOf(s.badge) >= 0 && !!s.tip),
        nervousOk: dt.report.nervous.every(s => ['자존심','일정 압박','감정 기복','기력 소모'].indexOf(s.point) >= 0 && !!s.why && !!s.tip),
        benefOk: dt.report.benefactors.every(s => !!s.why && !!s.topic && !!s.tip),
        pairOk: dt.report.avoidPairs.every(p => p.a !== p.b && p.a >= 0 && p.b >= 0 && p.a < dt.report.status.length && p.b < dt.report.status.length && !!p.why && !!p.avoid && !!p.pass),
        disjoint: dt.report.nervous.every(n => !dt.report.benefactors.some(b => b.idx === n.idx)),
        teaser: dt.teaser, temp: dt.temp, hasOld: ('sim' in dt) || ('preview' in dt),
        awards: dt.awards.length, hasReport: !!dt.report,
        summary: dt.report.summary, statusNames: dt.report.status.map(s => s.name)});
      return JSON.stringify({
        mDec: mm(2026,12,16), m203: mm(2026,2,3), m204: mm(2026,2,4), m110: mm(2026,1,10),
        m105: mm(2026,1,5), m106: mm(2026,1,6),
        mMar6: mm(2026,3,6), mApr5: mm(2026,4,5), mDec6: mm(2026,12,6), mDec7: mm(2026,12,7),
        m2025: mm(2025,12,16), mJun6: mm(2026,6,6), mJun5: mm(2026,6,5),
        bad: [C.monthGanjiFromYMD(2026,13,1), C.monthGanjiFromYMD(2026,2,30), C.monthGanjiFromYMD(1899,1,1), C.monthGanjiFromYMD(2026,0,1)],
        fromDate: C.monthGanjiFromDate(new Date(2026, 11, 16)).name,
        profChars: list.map(m => m.meta.chars),
        profs: profs.map(p => ({t:p.t, s:p.s, tense:p.tense.map(x=>x.key), good:p.good.map(x=>x.key)})),
        pChung: {t:pChung.t, tense:pChung.tense.map(x=>x.key), point:pChung.tense.length ? pChung.tense[0].point : ''},
        pStemHap: pStemHap ? {s:pStemHap.s, good:pStemHap.good.map(x=>x.key), birth: stemHapBirth} : null,
        badMonth: badMonth, count: count,
        d4: D(data), d4b: D(data2), dJun: D(dataJun), d2: D(d2), d6: D(d6),
        same: JSON.stringify(data.report) === JSON.stringify(data2.report)
      });
    })()
    """))
    # 1) 월간지 계산 — 절기 입절일 + 오호둔월법
    md = out["mDec"]
    c.eq(md["chars"], "경자", "2026-12-16 월운 = 경자")
    c.eq(md["hanja"], "庚子", "2026-12-16 월운 한자 = 庚子")
    c.eq(md["name"], "경자월", "월운 이름 경자월")
    c.eq(md["label"], "2026년 12월 · 경자(庚子)월", "월운 라벨 형식")
    c.eq(md["shortLabel"], "2026년 12월 · 경자월", "월운 짧은 라벨")
    c.eq((md["idx"], md["stem"], md["branch"]), (36, 6, 0), "경자 = 60갑자 36번(경6·자0)")
    c.eq(md["stemEl"], "금", "경자월 천간 오행 = 금")
    c.eq(md["branchEl"], "수", "경자월 지지 오행 = 수")
    c.eq(md["term"], "대설", "12월 자월은 대설 이후")
    c.eq(out["mDec6"]["name"], "기해월", "2026-12-06(대설 전) = 기해월")
    c.eq(out["mDec7"]["name"], "경자월", "2026-12-07(대설) = 경자월")
    c.eq(out["m203"]["name"], "기축월", "2026-02-03(입춘 전) = 기축월")
    c.eq(out["m204"]["name"], "경인월", "2026-02-04(입춘) = 경인월")
    c.eq(out["m110"]["name"], "기축월", "2026-01-10 = 기축월")
    c.eq(out["m105"]["name"], "무자월", "2026-01-05(소한 전) = 무자월")
    c.eq(out["m106"]["name"], "기축월", "2026-01-06(소한) = 기축월")
    c.eq(out["mMar6"]["name"], "신묘월", "2026-03-06(경칩) = 신묘월")
    c.eq(out["mApr5"]["name"], "임진월", "2026-04-05(청명) = 임진월")
    c.eq(out["mJun5"]["name"], "계사월", "2026-06-05(망종 전) = 계사월")
    c.eq(out["mJun6"]["name"], "갑오월", "2026-06-06(망종) = 갑오월")
    c.eq(out["m2025"]["name"], "무자월", "2025-12-16 = 무자월(을사년)")
    c.ok(all(v is None for v in out["bad"]), f"잘못된 날짜는 null: {out['bad']}")
    c.eq(out["fromDate"], "경자월", "monthGanjiFromDate(Date)")
    c.eq(out["badMonth"], 0, f"2024~2027 매일 월간지 60갑자 유효성({out['count']}일)")

    # 2) 월운 × 일주 관계 점수
    c.eq(out["profChars"], ["임신", "갑진", "경자", "무오"], f"샘플 4인 일주: {out['profChars']}")
    c.ok("samhap" in out["profs"][1]["good"] and "geuk" in out["profs"][1]["tense"], f"태오(갑진) = 월운 금이 목을 극: {out['profs'][1]}")
    c.ok("hyung" in out["profs"][2]["tense"] and "sameel" in out["profs"][2]["tense"], f"수빈(경자) = 월운과 형·비화: {out['profs'][2]}")
    pr = out["profs"]
    c.ok(len(pr) == 4, "4인 프로필 생성")
    c.ok("samhap" in pr[0]["good"] and "birth" in pr[0]["good"], f"정훈(임신) = 자월과 삼합·생: {pr[0]}")
    c.ok("geuk" in pr[1]["tense"], f"태오(계유) = 월운 금이 수를 생해 기운 빠져나감/극: {pr[1]}")
    c.ok("chung" in pr[3]["tense"] and "drain" in pr[3]["tense"], f"유진(을축) = 자월과 충: {pr[3]}")
    c.ok("chung" in out["pChung"]["tense"] and out["pChung"]["point"] == "감정 기복", f"지지 오 vs 자 충 → 예민 포인트 감정 기복: {out['pChung']}")
    c.ok(out["pStemHap"] is not None and "stemhap" in out["pStemHap"]["good"], f"천간 을+경 합 → 시너지: {out['pStemHap']}")

    # 3) 리포트 구조 — 4개 블록
    d4 = out["d4"]
    c.eq(d4["month"], "경자월", "리포트 기준 월운 = 경자월")
    c.eq(d4["monthLabel"], "2026년 12월 · 경자(庚子)월", "리포트 월운 라벨")
    c.eq(d4["stLen"], 4, "멤버별 상태표 = 멤버 4명")
    c.ok(1 <= d4["np"] <= 2, f"예민한 사람 TOP 1~2명: {d4['np']}")
    c.ok(1 <= d4["bp"] <= 2, f"귀인 1~2명: {d4['bp']}")
    c.ok(1 <= d4["ap"] <= 2, f"피해야 할 조합 1~2쌍: {d4['ap']}")
    c.eq(d4["counts"], {"nervous": d4["np"], "pairs": d4["ap"], "benefactors": d4["bp"]}, "리포트 카운트 일치")
    c.ok(d4["statusOk"] and d4["nervousOk"] and d4["benefOk"] and d4["pairOk"], f"블록별 필수 필드 완비: {d4}")
    c.ok(d4["disjoint"], "예민 TOP과 귀인은 겹치지 않음")
    c.ok(d4["hasReport"] and not d4["hasOld"] and d4["awards"] > 0, "새 리포트만 생성(옛 sim/preview 제거), 어워드 유지")
    c.eq(d4["temp"]["label"] in ["따뜻한 순항", "무난한 달", "말조심 경보", "예민 주의보"], True, f"방 온도 라벨: {d4['temp']}")
    c.ok(len(d4["summary"]) == 3, f"무료 맛보기 요약 3줄: {len(d4['summary'])}")
    c.ok("2026년 12월 · 경자(庚子)월" in d4["summary"][0], f"요약 1줄에 월운 이름: {d4['summary'][0]}")
    c.ok(f"예민 주의보' {d4['np']}명" in d4["summary"][1] and f"말조심 조합' {d4['ap']}쌍" in d4["summary"][1], f"요약 2줄에 카운트: {d4['summary'][1]}")
    c.ok("방 온도는" in d4["summary"][2], f"요약 3줄에 방 온도: {d4['summary'][2]}")
    c.ok("이번 달(경자월)" in d4["teaser"] and f"예민 주의보 {d4['np']}명" in d4["teaser"] and f"말조심 조합 {d4['ap']}쌍" in d4["teaser"], f"티저 문구: {d4['teaser']}")
    c.ok("(아래 990원 리포트에서 확인)" in d4["teaser"], "티저에 990원 리포트 안내")
    c.ok(all(n in d4["statusNames"] for n in ["정훈", "태오", "수빈", "유진"]), f"상태표에 전 멤버: {d4['statusNames']}")
    c.ok(any(b == "🔴 예민주의" for b in d4["badges"]) and any(b == "✨ 귀인운" for b in d4["badges"]), f"상태표 배지에 예민·귀인 포함: {d4['badges']}")
    c.ok(out["same"], "같은 입력·같은 날짜 → 같은 리포트(결정적)")

    # 4) 날짜가 바뀌면 월운과 리포트가 바뀐다 / 인원수별 동작
    dj = out["dJun"]
    c.eq(dj["month"], "갑오월", "2026-06-15 리포트 = 갑오월")
    c.ok("이번 달(갑오월)" in dj["teaser"], f"6월 티저: {dj['teaser']}")
    d2 = out["d2"]
    c.eq(d2["stLen"], 2, "2인 상태표 2줄")
    c.ok(d2["np"] == 1 and d2["bp"] == 1 and d2["ap"] == 1, f"2인: 예민 1 · 귀인 1 · 조합 1: {d2['counts']}")
    c.ok(d2["statusOk"] and d2["nervousOk"] and d2["benefOk"] and d2["pairOk"], "2인 리포트 필드 완비")
    d6 = out["d6"]
    c.eq(d6["stLen"], 6, "6인 상태표 6줄")
    c.ok(1 <= d6["np"] <= 2 and 1 <= d6["bp"] <= 2 and 1 <= d6["ap"] <= 2, f"6인도 상한 2 유지: {d6['counts']}")
    c.ok(d6["statusOk"] and d6["nervousOk"] and d6["benefOk"] and d6["pairOk"] and d6["disjoint"], "6인 리포트 필드 완비")


def test_static(label, html_path, c):
    src = pathlib.Path(html_path).read_text(encoding="utf-8")
    c.ok("👀 샘플 4인방으로 먼저 구경하기" in src, "샘플 버튼 라벨 변경")
    c.ok("↺ 샘플 4인으로 되돌리기" not in src, "예전 샘플 버튼 라벨 제거")
    c.ok("띠</b>는 태어난 해, <b>일주 동물</b>은 태어난 날의 동물이라 서로 다를 수 있어요" in src, "02 섹션 부제에 띠/일주 구분 설명")
    c.ok("입춘" in src and "2월 4일" in src, "입춘 기준 띠 설명")
    c.ok("yearGanjiFromYMD" in src and "zodiacLabel" in src, "년주 띠 계산 코드 존재")
    c.ok("blankMembers(2)" in src, "초기 빈 2칸 코드 존재")
    c.ok("닭띠(계유년)" in src and "임신(壬申)" in src, "푸터 예시 띠/일주 병기")
    # 04 개편 — 이달의 관계 경보 & 귀인 리포트
    c.ok("이달의 관계 경보 &amp; 귀인 리포트" in src, "04 섹션 제목 개편")
    c.ok("이달에 말 조심할 사람·예민한 사람·자주 대화하면 좋은 귀인" in src, "히어로 소개 문구 개편")
    c.ok("④ 🔒 이달의 관계 리포트" in src, "상단 칩 04 라벨 개편")
    c.ok("20줄 풀버전" not in src and "나머지 17줄" not in src, "예전 가상 대화 20줄 문구 제거")
    c.ok("이달에 대화 피해야 할 조합" in src and "지금 예민한 사람 TOP" in src, "리포트 블록 1·2 제목")
    c.ok("자주 대화하면 좋은 귀인" in src and "이번 달 멤버별 한 줄 상태표" in src, "리포트 블록 3·4 제목")
    c.ok("오호둔월법" in src and "MONTH_TERMS" in src and "monthGanjiFromYMD" in src, "월운 계산 코드 존재")
    c.ok("buildMonthReport" in src and "monthProfileOf" in src, "관계 리포트 생성 코드 존재")
    c.ok("이 말은 피하세요" in src and "이렇게 넘기세요" in src, "대처 팁 문구 존재")
    c.ok("🔓 시제품 체험: 990원 잠금 미리 열어보기" in src, "시제품 체험 버튼 유지")
    c.ok("locked-report" in src and "lock-overlay" in src, "블러 잠금 구조 존재")
    c.ok("cc-teaser" in src and "이달의 방 온도 &amp; 관계 경보" in src, "03번 카드 관계 경보 티저")
    c.ok("cc-bubble" not in src or "data.preview" not in src, "03번 카드 가상 대화 미리보기 제거")
    c.ok("월운(月運)" in src and "경자(庚子)월" in src, "푸터 월운 설명")
    m = re.search(r'<meta property="og:description" content="([^"]*)"', src)
    if m:
        og = m.group(1)
        c.ok("귀인" in og and ("말 조심" in og or "말조심" in og), f"og:description 개편: {og}")
        c.ok("예민" in og, f"og:description 에 예민 포함: {og}")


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
    c.eq(st["rpBlocks"], 0, "1명일 땐 관계 리포트 블록 없음")
    c.eq(st["simLocked"], 0, "1명일 땐 잠금 없음")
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
    # 04) 이달의 관계 경보 & 귀인 리포트 — 무료 맛보기 + 블러 잠금
    c.eq(st["rpBlocks"], 4, "2명 입력 시 4개 리포트 블록 생성")
    c.eq(st["simLocked"], 1, "잠금 오버레이 표시")
    c.eq(st["simBlur"], 1, "블러 처리된 리포트 블록 존재")
    c.ok("990원" in st["simHtml"] and "990원으로 풀버전 열기" in st["simText"], "990원 버튼 표시")
    c.ok("시제품 체험: 990원 잠금 미리 열어보기" in st["protoBtnText"], f"시제품 체험 버튼: {st['protoBtnText']}")
    c.ok(st["simTitle"].endswith("이달의 관계 리포트"), f"04 제목: {st['simTitle']}")
    c.ok("월" in st["tasteMonth"] and "·" in st["tasteMonth"], f"무료 맛보기 월운 이름: {st['tasteMonth']}")
    c.ok("예민 주의보" in st["tasteText"] and "말조심 조합" in st["tasteText"], f"무료 맛보기 요약: {st['tasteText'][:120]}")
    c.ok("누가 예민하고" in st["tasteText"] and "990원 리포트" in st["tasteText"], "궁금증 유발 티저 문구")
    c.eq(len(st["rpHeads"]), 4, f"블록 제목 4개: {st['rpHeads']}")
    c.ok("이달에 대화 피해야 할 조합" in st["rpHeads"][0] and "지금 예민한 사람 TOP" in st["rpHeads"][1], f"블록 1·2 제목: {st['rpHeads']}")
    c.ok("자주 대화하면 좋은 귀인" in st["rpHeads"][2] and "이번 달 멤버별 한 줄 상태표" in st["rpHeads"][3], f"블록 3·4 제목: {st['rpHeads']}")
    c.ok("이번 달(" in st["roomTeaser"] and "'예민 주의보" in st["roomTeaser"] and "말조심 조합" in st["roomTeaser"], f"03번 카드 티저: {st['roomTeaser']}")
    c.ok("990원 리포트에서 확인" in st["roomTeaser"], "03번 카드 티저 안내")
    c.eq(st["roomBubbles"], 0, "03번 카드에 가상 대화 버블 없음")

    # 3-1) 잠금 해제 — 990원 버튼 안내 → 시제품 체험 버튼 → 다시 잠그기
    st = click(ctx, "#btnUnlockPay")
    c.eq(st["payNoticeHidden"], False, "990원 버튼 → 시제품이라 결제 미연결 안내")
    c.eq(st["simLocked"], 1, "결제 안내만으로는 잠금이 열리지 않음")
    st = click(ctx, "#btnUnlockProto")
    c.eq(st["simLocked"], 0, "시제품 체험 → 잠금 오버레이 사라짐")
    c.eq(st["simBlur"], 0, "시제품 체험 → 블러 해제")
    c.eq(st["rpBlocks"], 4, "해제 후 4개 블록 선명하게 표시")
    c.ok("시제품 체험 모드" in st["unlockBanner"], f"체험 모드 배너: {st['unlockBanner']}")
    c.ok("다시 잠그기" in st["relockBtnText"], "다시 잠그기 버튼")
    c.ok("이달에 대화 피해야 할 조합" in st["simText"] and "지금 예민한 사람 TOP" in st["simText"], "블록 1·2 내용")
    c.ok("자주 대화하면 좋은 귀인" in st["simText"] and "이번 달 멤버별 한 줄 상태표" in st["simText"], "블록 3·4 내용")
    c.ok("이 말은 피하세요" in st["simText"] and "이렇게 넘기세요" in st["simText"], "실전 대처 팁 표시")
    c.ok("상대할 때 요령" in st["simText"], "예민한 사람 상대 요령 표시")
    c.ok("같이 이야기하면 좋은 주제" in st["simText"], "귀인 대화 주제 표시")
    c.eq(st["statusRows"], 2, "멤버별 한 줄 상태표 = 멤버 수만큼")
    c.ok(all(b in ["🟢 순항", "🟡 말조심", "🔴 예민주의", "✨ 귀인운"] for b in st["badges"]), f"상태 배지 종류: {st['badges']}")
    c.ok(all(n in st["statusNames"] for n in ["정훈", "친구"]), f"상태표 멤버 이름: {st['statusNames']}")
    c.eq(st["store"].get("ilju.unlock.v1"), "1", "체험 해제 상태 저장")
    c.ok("풀버전을 열었어요" in st["toastText"], f"해제 토스트: {st['toastText']}")
    st = click(ctx, "#relockBtn")
    c.eq(st["simLocked"], 1, "다시 잠그기 → 잠금 복귀")
    c.eq(st["store"].get("ilju.unlock.v1"), "0", "다시 잠금 상태 저장")
    c.ok("다시 잠갔어요" in st["toastText"], f"재잠금 토스트: {st['toastText']}")
    c.eq(st["rpBlocks"], 4, "재잠금 후에도 4개 블록은 블러 뒤에 유지")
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
    c.ok("샘플 4인방" in st["toastText"], f"샘플 토스트: {st['toastText']}")
    c.eq(st["rpBlocks"], 4, "샘플 4인 관계 리포트 4개 블록")
    c.eq(st["simLocked"], 1, "샘플 4인도 잠금 상태로 시작")
    c.ok("이번 달(" in st["roomTeaser"], "샘플 4인 03 카드 티저")
    st = click(ctx2, "#btnUnlockProto")
    c.eq(st["simLocked"], 0, "샘플 4인 잠금 해제")
    c.eq(st["statusRows"], 4, "샘플 4인 상태표 4줄")
    c.ok(all(n in st["statusNames"] for n in ["정훈", "태오", "수빈", "유진"]), f"샘플 4인 상태표 이름: {st['statusNames']}")
    c.ok(sum(1 for b in st["badges"] if b == "🔴 예민주의") >= 1, f"예민주의 배지 ≥1: {st['badges']}")
    c.ok(sum(1 for b in st["badges"] if b == "✨ 귀인운") >= 1, f"귀인운 배지 ≥1: {st['badges']}")
    c.ok(sum(1 for b in st["badges"] if b == "🟡 말조심") >= 1, f"말조심 배지 ≥1: {st['badges']}")

    # 6) 저장된 체험 해제 상태로 다시 열면 처음부터 열려 있음
    stored_unlocked = {
        "ilju.unlock.v1": "1",
        "ilju.members.v1": json.dumps([
            {"name": "정훈", "birth": "1993-02-20", "cal": "s", "leap": False},
            {"name": "친구", "birth": "1995-05-09", "cal": "s", "leap": False},
        ], ensure_ascii=False),
    }
    ctx3 = load_page(html_path, stored=stored_unlocked)
    st3 = state(ctx3)
    c.eq(st3["simLocked"], 0, "저장된 체험 해제 상태로 열면 바로 열림")
    c.eq(st3["rpBlocks"], 4, "저장된 해제 상태에서도 4개 블록")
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


# ══════════════════════════════════════════════════════════
#  음력 ↔ 양력 변환 (한국천문연구원 KASI 음력표 내장)
# ══════════════════════════════════════════════════════════
LMIN, LMAX = 1900, 2050


def _kinfo(y):
    """KASI 음력표 그 해의 (윤달번호, 평달 12개 크기, 윤달 크기)."""
    from korean_lunar_calendar import KoreanLunarCalendar as KLC
    v = KLC.KOREAN_LUNAR_DATA[y - KLC.KOREAN_LUNAR_BASE_YEAR]
    lm = (v >> 12) & 0xF
    months = [30 if (v >> (12 - m)) & 1 else 29 for m in range(1, 13)]
    leapd = 30 if (v >> 16) & 1 else 29
    return lm, months, leapd


def test_lunar_core(label, html_path, c):
    ctx = load_core(html_path)
    out = json.loads(ctx.eval(r"""
    (function(){
      const C = window.IljuCore;
      const s = p => p ? (p.y + '-' + String(p.mo).padStart(2,'0') + '-' + String(p.d).padStart(2,'0')) : null;
      const meta = m => { const x = C.metaOf(m); return x ? {idx:x.idx, chars:x.chars, conv:x.convLabel, leapNote:x.leapNote,
        solar:x.solar, lunarText:x.lunarText, year:x.yearGanji.chars, zodiac:x.zodiacLabel} : null; };
      return JSON.stringify({
        ex: s(C.lunarToSolar(1993,1,29,false)),
        leap1993: s(C.lunarToSolar(1993,3,1,true)),
        leap2012: s(C.lunarToSolar(2012,3,1,true)),
        leap2017: s(C.lunarToSolar(2017,5,1,true)),
        newYear1988: s(C.lunarToSolar(1988,1,1,false)),
        newYear1997: s(C.lunarToSolar(1997,1,1,false)),
        newYear2024: s(C.lunarToSolar(2024,1,1,false)),
        base1900: s(C.lunarToSolar(1900,1,1,false)),
        bad: [C.lunarToSolar(1993,1,30,false), C.lunarToSolar(1994,5,1,true), C.lunarToSolar(1899,1,1,false),
              C.lunarToSolar(2051,1,1,false), C.lunarToSolar(1993,13,1,false), C.lunarToSolar(1993,0,1,false)],
        back: C.solarToLunar(1993,2,20),
        backLeap: C.solarToLunar(2012,4,21),
        backBad: C.solarToLunar(1899,1,1),
        ymdOk: (function(){ let ok = true;
          for (let y = 1900; y <= 2100; y += 7) for (let mo = 1; mo <= 12; mo++){
            const p = C.ymdFromJDN(C.jdnFromYMD(y, mo, 15));
            if (p.y !== y || p.mo !== mo || p.d !== 15) ok = false;
          } return ok; })(),
        metaLunar: meta({name:'정훈', birth:'1993-01-29', cal:'l'}),
        metaSolar: meta({name:'정훈', birth:'1993-02-20'}),
        metaLeap: meta({name:'친구', birth:'2012-03-01', cal:'l', leap:true}),
        metaBad: C.metaOf({name:'x', birth:'1993-01-30', cal:'l'}),
        issues: [C.lunarIssue('1993-01-30', false), C.lunarIssue('1994-05-01', true),
                 C.lunarIssue('1899-01-01', false), C.lunarIssue('1993-03-01', false), C.lunarIssue('', false)]
      });
    })()
    """))
    c.eq(out["ex"], "1993-02-20", "음력 1993-01-29 → 양력 1993-02-20")
    c.eq(out["leap1993"], "1993-04-22", "음력 1993-윤3-01 → 양력 1993-04-22")
    c.eq(out["leap2012"], "2012-04-21", "음력 2012-윤3-01 → 양력 2012-04-21 (한국 기준)")
    c.eq(out["leap2017"], "2017-06-24", "음력 2017-윤5-01 → 양력 2017-06-24 (한국 기준)")
    c.eq(out["newYear1988"], "1988-02-18", "음력 1988-01-01 → 양력 1988-02-18")
    c.eq(out["newYear1997"], "1997-02-08", "음력 1997-01-01 → 양력 1997-02-08")
    c.eq(out["newYear2024"], "2024-02-10", "음력 2024-01-01 → 양력 2024-02-10")
    c.eq(out["base1900"], "1900-01-31", "음력 1900-01-01 → 양력 1900-01-31 (기산점)")
    c.ok(all(v is None for v in out["bad"]), f"없는 음력 날짜는 null: {out['bad']}")
    c.eq(out["back"], {"y": 1993, "mo": 1, "d": 29, "leap": False}, "양력 1993-02-20 → 음력 1993-01-29")
    c.eq(out["backLeap"], {"y": 2012, "mo": 3, "d": 1, "leap": True}, "양력 2012-04-21 → 음력 2012-윤3-01")
    c.eq(out["backBad"], None, "음력표 범위 밖 양력은 null")
    c.eq(out["ymdOk"], True, "JDN ↔ 양력 왕복 변환")
    ml = out["metaLunar"]
    c.ok(ml is not None, "음력 멤버도 일주 계산")
    if ml:
        c.eq(ml["idx"], 8, "음력 1993-01-29 일주 index = 임신(8)")
        c.eq(ml["chars"], "임신", "음력 1993-01-29 일주 = 임신")
        c.eq(ml["year"], "계유", "음력 1993-01-29 년주 = 계유")
        c.eq(ml["conv"], "음력 1993-01-29 → 양력 1993-02-20", "변환 표시 문구")
        c.eq(ml["leapNote"], "윤3월", "1993년은 윤3월 안내")
        c.eq(ml["solar"], "1993-02-20", "meta.solar")
        c.eq(ml["lunarText"], "1993-01-29", "meta.lunarText")
        c.ok("닭띠(계유년)" in ml["zodiac"], f"음력 입력도 띠 표시: {ml['zodiac']}")
    c.eq(out["metaSolar"]["idx"], 8, "양력과 음력 입력이 같은 일주")
    c.eq(out["metaSolar"]["conv"], "", "양력 입력엔 변환 문구 없음(군더더기 금지)")
    c.eq(out["metaSolar"]["lunarText"], "1993-01-29", "양력 입력도 음력 상당일 계산")
    mp = out["metaLeap"]
    c.eq(mp["lunarText"] if mp else None, "2012-윤3-01", "윤달 표기 2012-윤3-01")
    c.eq(mp["solar"] if mp else None, "2012-04-21", "윤달 입력 양력 변환")
    c.eq(mp["conv"] if mp else None, "음력 2012-윤3-01 → 양력 2012-04-21", "윤달 변환 문구")
    c.eq(out["metaBad"], None, "없는 음력 날짜 멤버는 meta null")
    c.ok("없는 날짜" in out["issues"][0] and "29일까지" in out["issues"][0], f"없는 날 안내: {out['issues'][0]}")
    c.ok("윤달이 없어요" in out["issues"][1], f"윤달 없는 해 안내: {out['issues'][1]}")
    c.ok("1900~2050" in out["issues"][2], f"범위 안내: {out['issues'][2]}")
    c.eq(out["issues"][3], "", "정상 음력 날짜엔 안내 없음")
    c.ok("골라" in out["issues"][4], f"빈 값 안내: {out['issues'][4]}")

    # 내장 표 = 생성기 표
    try:
        import gen_lunar_data
        c.eq(gen_lunar_data.current_html_array(), gen_lunar_data.build(), "내장 LUNAR_INFO = 생성기 표(1900~2050)")
    except Exception as e:
        c.ok(False, f"음력표 생성기 대조 실패 {type(e).__name__}: {e}")


def test_lunar_full(label, html_path, c):
    """음력 1900~2050 모든 날짜(55k)를 KASI 표와 하루씩 대조하고, 중국 달력과의 차이도 확인."""
    import datetime
    from korean_lunar_calendar import KoreanLunarCalendar as KLC
    ctx = load_core(html_path)
    blob = ctx.eval(r"""
    (function(){
      const C = window.IljuCore;
      const p2 = n => (n < 10 ? '0' + n : '' + n);
      let out = '';
      for (let y = 1900; y <= 2050; y++){
        const lm = C.lunarLeapMonth(y);
        for (let mo = 1; mo <= 12; mo++){
          const n = C.lunarMonthDays(y, mo);
          for (let d = 1; d <= n; d++){
            const s = C.lunarToSolar(y, mo, d, false);
            out += s ? ('' + s.y + p2(s.mo) + p2(s.d)) : '00000000';
          }
          if (lm === mo){
            const ln = C.lunarLeapMonthDays(y);
            for (let d = 1; d <= ln; d++){
              const s = C.lunarToSolar(y, mo, d, true);
              out += s ? ('' + s.y + p2(s.mo) + p2(s.d)) : '00000000';
            }
          }
        }
      }
      return out;
    })()
    """)
    kctx = KLC()
    one = datetime.timedelta(days=1)
    total = out_of_range = checked = mismatches = 0
    mism = []
    prev = None
    idx = 0
    for y in range(LMIN, LMAX + 1):
        lm, months, leapd = _kinfo(y)
        for mo in range(1, 13):
            groups = [(False, months[mo - 1])] + ([(True, leapd)] if lm == mo else [])
            for leap, days in groups:
                start = None
                if kctx.setLunarDate(y, mo, 1, leap):
                    start = datetime.date(*map(int, kctx.SolarIsoFormat().split("-")))
                for d in range(1, days + 1):
                    total += 1
                    got = blob[idx:idx + 8]
                    idx += 8
                    if start is not None:
                        checked += 1
                        want = (start + datetime.timedelta(days=d - 1)).strftime("%Y%m%d")
                        if got != want:
                            mismatches += 1
                            if len(mism) < 6:
                                mism.append((y, mo, d, leap, got, want))
                    else:
                        out_of_range += 1
                        if prev is not None and got != (prev + one).strftime("%Y%m%d"):
                            mismatches += 1
                            if len(mism) < 6:
                                mism.append((y, mo, d, leap, got, (prev + one).strftime("%Y%m%d")))
                    if got != "00000000":
                        prev = datetime.date(int(got[:4]), int(got[4:6]), int(got[6:8]))
    c.eq(idx, len(blob), "음력 날짜 수와 결과 길이 일치")
    c.ok(total > 55000, f"음력 날짜 개수 {total}")
    c.eq(mismatches, 0, f"음력→양력 전수 대조(KASI) 불일치 0 — {checked}일 확인, 범위 밖 {out_of_range}일 {mism[:3]}")

    # 중국(lunar-python) 달력과의 차이 — 한국·중국 표준시 차이로 생기는 알려진 차이
    try:
        from lunar_python import Lunar
    except Exception as e:
        print(f"  (skip lunar-python 대조: {type(e).__name__}: {e})")
        return
    diff_years = set()
    one_day = 0
    big = []
    for y in range(LMIN, LMAX + 1):
        lm, months, leapd = _kinfo(y)
        for mo in range(1, 13):
            for leap in ([False, True] if lm == mo else [False]):
                if not kctx.setLunarDate(y, mo, 1, leap):
                    continue
                ks = kctx.SolarIsoFormat()
                try:
                    lp = Lunar.fromYmd(y, -mo if leap else mo, 1).getSolar().toYmd()
                except Exception:
                    continue
                if ks != lp:
                    diff_years.add(y)
                    dd = (datetime.date(*map(int, ks.split("-"))) - datetime.date(*map(int, lp.split("-")))).days
                    if dd == 1:
                        one_day += 1
                    else:
                        big.append((y, mo, leap, ks, lp, dd))
    print(f"  중국 달력과 다른 해 {len(diff_years)}개 · 하루 밀린 달 {one_day}개 · 윤달 자리가 다른 해 {sorted({b[0] for b in big})}")
    c.eq(sorted(b[0] for b in big), [2012, 2017], "윤달 자리가 중국과 다른 해는 2012·2017년")
    c.eq(len(diff_years), 57, f"중국 달력과 초하루가 다른 해 57개 (찾음 {len(diff_years)}) ")
    c.ok(2012 in diff_years and 2017 in diff_years and 1988 in diff_years and 1997 in diff_years,
         "한국 기준으로 바로잡아야 하는 해(1988·1997·2012·2017) 포함")


def test_lunar_flow(label, html_path, is_deploy, c):
    ctx = load_page(html_path)
    st = state(ctx)
    c.eq(st["rows"][0]["cal"], "s", "기본은 양력 세그먼트")
    c.eq(st["rows"][0]["leapShown"], False, "양력일 땐 윤달 토글 숨김")
    c.ok("(양력)" in st["rows"][0]["lab"], f"라벨 양력: {st['rows'][0]['lab']}")

    # 음력으로 전환 (날짜 없음)
    st = click_seg(ctx, 0, "l")
    c.eq(st["rows"][0]["cal"], "l", "음력 세그먼트 선택 상태")
    c.ok("(음력)" in st["rows"][0]["lab"], f"라벨 음력: {st['rows'][0]['lab']}")
    c.ok("음력 생일을 넣으면" in st["rows"][0]["chip"], f"음력 빈 칸 안내: {st['rows'][0]['chip']}")
    c.eq(st["rows"][0]["birthMax"], "2050-12-29", "음력은 2050년까지")

    # 음력 1993-01-29 = 정훈님 양력 생일
    st = type_text(ctx, 0, "name", "정훈")
    st = type_text(ctx, 0, "birth", "1993-01-29")
    chip = st["rows"][0]["chip"]
    c.ok("음력 1993-01-29 → 양력 1993-02-20" in chip, f"칩에 변환된 양력 날짜: {chip}")
    c.ok("임신(壬申)" in chip, "칩에 임신 일주")
    c.ok("닭띠(계유년)" in chip and "원숭이(임신일주)" in chip, f"칩에 띠·일주 구분: {chip}")
    c.ok("윤3월" in chip, f"1993년 윤3월 안내: {chip}")
    c.eq(st["rows"][0]["leapShown"], False, "음력 1월엔 윤달 체크 숨김(윤달은 3월)")
    c.eq(st["cardCount"], 1, "음력 입력으로 일주 카드 생성")
    c.ok("음력 1993-01-29 → 양력 1993-02-20" in st["cards"][0], f"카드에 변환 표시: {st['cards'][0][:160]}")
    c.ok("일주(태어난 날) 동물" in st["cards"][0], "음력 입력도 일주 카드 동물 표시")
    stored = json.loads(st["store"].get("ilju.members.v1", "[]"))
    c.eq(stored[0].get("cal"), "l", "저장값에 음력 구분")
    c.eq(stored[0].get("birth"), "1993-01-29", "저장값은 음력 날짜 그대로")

    # 윤달 — 1993-03-01 → 윤달 토글 등장, 켜면 윤3월로 계산
    st = type_text(ctx, 0, "birth", "1993-03-01")
    c.eq(st["rows"][0]["leapShown"], True, "1993년 3월엔 윤달 토글 표시")
    c.ok("윤3월" in st["rows"][0]["leapText"], f"윤달 라벨: {st['rows'][0]['leapText']}")
    solar_before = st["rows"][0]["chip"]
    st = toggle_leap(ctx, 0, True)
    chip = st["rows"][0]["chip"]
    c.eq(st["rows"][0]["leap"], True, "윤달 체크 상태")
    c.ok("음력 1993-윤3-01 → 양력 1993-04-22" in chip, f"윤달 변환 표시: {chip}")
    c.ok(solar_before != chip, "윤달 켜면 결과가 달라짐")
    c.eq(st["cards"][0].count("계유") > 0, True, f"윤달도 일주 카드 생성(양력 1993-04-22 = 계유): {st['cards'][0][:80]}")
    stored = json.loads(st["store"].get("ilju.members.v1", "[]"))
    c.eq(stored[0].get("leap"), True, "저장값에 윤달 표시")

    # 윤달이 없는 해 안내
    st = type_text(ctx, 0, "birth", "1994-05-10")
    c.eq(st["rows"][0]["leapShown"], False, "윤달 없는 해엔 토글 없음")
    c.eq(st["rows"][0]["leap"], False, "달을 바꾸면 윤달 체크는 풀림")
    c.ok("윤달 없는 해" in st["rows"][0]["chip"], f"윤달 없는 해 안내: {st['rows'][0]['chip']}")
    c.ok("음력 1994-05-10 → 양력" in st["rows"][0]["chip"], "1994년 음력 변환")

    # 없는 음력 날짜
    st = type_text(ctx, 0, "birth", "1993-01-30")
    chip = st["rows"][0]["chip"]
    c.ok("없는 날짜" in chip and "29일까지" in chip, f"없는 음력 30일 안내: {chip}")
    c.eq(st["cardCount"], 0, "없는 음력 날짜는 카드 없음")
    c.eq(st["rows"][0]["leapShown"], False, "없는 날짜엔 윤달 토글 숨김")

    # 양력으로 되돌리면 같은 '날' 유지 (음력 1993-윤3-01 → 양력 1993-04-22)
    st = type_text(ctx, 0, "birth", "1993-03-01")
    st = toggle_leap(ctx, 0, True)
    st = click_seg(ctx, 0, "s")
    c.eq(st["rows"][0]["cal"], "s", "양력 세그먼트로 복귀")
    c.eq(st["rows"][0]["birth"], "1993-04-22", f"음력 윤3-01 → 양력 1993-04-22 (got {st['rows'][0]['birth']})")
    c.eq(st["rows"][0]["leap"], False, "양력에선 윤달 해제")
    c.ok("음력 →" not in st["rows"][0]["chip"], "양력이 되면 변환 문구 사라짐")

    # 양력 1993-02-20 → 음력으로 바꾸면 1993-01-29
    st = type_text(ctx, 0, "birth", "1993-02-20")
    st = click_seg(ctx, 0, "l")
    c.eq(st["rows"][0]["birth"], "1993-01-29", f"양력 1993-02-20 → 음력 1993-01-29 (got {st['rows'][0]['birth']})")
    c.ok("음력 1993-01-29 → 양력 1993-02-20" in st["rows"][0]["chip"], "전환 후에도 같은 양력 날짜")

    # 둘째 멤버: 음력 2024-01-01 (설날)
    st = type_text(ctx, 1, "name", "친구")
    st = click_seg(ctx, 1, "l")
    st = type_text(ctx, 1, "birth", "2024-01-01")
    c.ok("음력 2024-01-01 → 양력 2024-02-10" in st["rows"][1]["chip"], f"2024 설날: {st['rows'][1]['chip']}")
    c.eq(st["cardCount"], 2, "음력·양력 섞여도 카드 2장")
    c.ok("🐲" in st["roomHtml"] or "용띠" in st["roomHtml"], "역할극 카드에 음력 멤버 반영")
    c.ok("음력 2024-01-01 → 양력 2024-02-10" in st["roomHtml"], "역할극 카드에 변환 표시")
    c.eq(st["chatCards"], 1, "음력·양력 섞여도 역할극 카드 생성")


def test_lunar_url(label, html_path, c):
    """?m= 3원소 포맷 — [이름, 음력, "L"|"LY"]."""
    payload = [["정훈", "1993-01-29", "L"], ["친구", "2012-03-01", "LY"]]
    encoded = _encode_room(payload)
    href = "https://eidkim9217-hash.github.io/ilju-chat/?m=" + encoded
    ctx = load_page(html_path, href=href)
    st = state(ctx)
    c.eq(st["rowCount"], 2, "음력 초대 링크 → 2명")
    c.eq(st["rows"][0]["cal"], "l", "[이름,음력,\"L\"] → 음력 복원")
    c.eq(st["rows"][0]["birth"], "1993-01-29", "음력 날짜 그대로 복원")
    c.eq(st["rows"][1]["cal"], "l", "두 번째도 음력")
    c.eq(st["rows"][1]["leap"], True, "[\"LY\"] → 윤달 복원")
    c.eq(st["bannerHidden"], False, "음력 초대 링크 배너")
    c.ok("음력 1993-01-29 → 양력 1993-02-20" in st["rows"][0]["chip"], "초대 링크에서도 변환 표시")
    # 2원소(예전 링크)는 그대로 양력
    old = load_page(html_path, href="https://eidkim9217-hash.github.io/ilju-chat/?m=" + _encode_room([["정훈", "1993-02-20"]]))
    st_old = state(old)
    c.eq(st_old["rows"][0]["cal"], "s", "예전 2원소 링크는 양력으로 복원")
    c.eq(st_old["rows"][0]["birth"], "1993-02-20", "예전 링크 날짜 유지")

    # 내 URL 내보내기: 음력 멤버는 3원소로
    import base64
    ctx = load_page(html_path)
    st = type_text(ctx, 0, "birth", "1993-01-29")
    st = click_seg(ctx, 0, "l")
    st = type_text(ctx, 0, "birth", "1993-03-01")
    st = toggle_leap(ctx, 0, True)
    c.ok("?m=" in st["search"], "음력 입력 후 ?m= 생성")
    raw = st["search"].split("?m=")[-1].replace(" ", "+").replace("-", "+").replace("_", "/")
    raw += "=" * (-len(raw) % 4)
    payload = json.loads(base64.b64decode(raw).decode("utf-8"))
    c.eq(payload[0][2], "LY", f"URL에 윤달 3원소 저장: {payload}")
    # 양력 멤버는 2원소 그대로
    ctx2 = load_page(html_path)
    st2 = type_text(ctx2, 0, "birth", "1993-02-20")
    raw2 = st2["search"].split("?m=")[-1].replace(" ", "+").replace("-", "+").replace("_", "/")
    raw2 += "=" * (-len(raw2) % 4)
    payload2 = json.loads(base64.b64decode(raw2).decode("utf-8"))
    c.eq(payload2, [["", "1993-02-20"]], f"양력은 예전 2원소 형식 유지: {payload2}")


# ── 초대 링크 인코딩(테스트용) ──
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
        for fn in ("test_static", "test_core", "test_month_core", "test_lunar_core"):
            try:
                if fn == "test_static":
                    test_static(label, path, c)
                elif fn == "test_core":
                    test_core(label, path, c)
                elif fn == "test_month_core":
                    test_month_core(label, path, c)
                else:
                    test_lunar_core(label, path, c)
            except Exception as e:
                c.ok(False, f"{fn} raised {type(e).__name__}: {e}")
        for fn, call in (
            ("flow", lambda: test_flow(label, path, is_deploy, c)),
            ("lunar_flow", lambda: test_lunar_flow(label, path, is_deploy, c)),
        ):
            try:
                call()
            except Exception as e:
                import traceback
                traceback.print_exc()
                c.ok(False, f"{fn} raised {type(e).__name__}: {e}")
        if is_deploy:
            for fn, call in (
                ("deploy_url", lambda: test_deploy_url(label, path, c)),
                ("lunar_url", lambda: test_lunar_url(label, path, c)),
                ("lunar_full", lambda: test_lunar_full(label, path, c)),
            ):
                try:
                    call()
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    c.ok(False, f"{fn} raised {type(e).__name__}: {e}")
        print(f"  passed={c.passes} failed={len(c.fails)}")
        total_fails += len(c.fails)
    print("ALL PASS" if total_fails == 0 else f"{total_fails} FAILURES")
    return 1 if total_fails else 0


if __name__ == "__main__":
    sys.exit(main())
