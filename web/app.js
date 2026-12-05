/* PC Remote — telefon tarafı
 * Taşıma: WebRTC DataChannel (sırasız, yeniden göndermesiz = en düşük gecikme)
 *         veya aynı ağda doğrudan WebSocket (bilgisayar uygulaması sayfayı sunduğunda).
 * Her paket kolun TAM durumunu taşır; kaybolan paket bir sonrakiyle telafi edilir.
 */
'use strict';
(() => {
const VERSION = '1.1.0';
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);
const qs = new URLSearchParams(location.search);
const hs = new URLSearchParams(location.hash.slice(1));

const SIG_URL = qs.get('sig') || 'wss://0.peerjs.com/peerjs';
const SIG_KEY = qs.get('key') || 'peerjs';
const ICE = [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:stun.cloudflare.com:3478' }];
const LAN = (window.PCR_LAN === true && qs.get('mode') !== 'rtc');

// ---------------- Ayarlar ----------------
const store = {
  get(k, d) { try { const v = localStorage.getItem('pcr.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('pcr.' + k, JSON.stringify(v)); } catch {} },
};
const cfg = {
  style: store.get('style', 'ps'),
  float: store.get('float', true),
  curve: store.get('curve', 'lin'),
  dz: store.get('dz', 8),
  op: store.get('op', 100),
  hgame: store.get('hgame', true),
  hprof: store.get('hprof', 'fifa'),
  hgain: store.get('hgain', 100),
  hbtn: store.get('hbtn', true),
  hcon: store.get('hcon', true),
};
function setCfg(k, v) { cfg[k] = v; store.set(k, v); }
let clientId = store.get('cid', null);
if (!clientId) { clientId = rnd(12); store.set('cid', clientId); }
const ua = navigator.userAgent;
const devName = /iPhone/.test(ua) ? 'iPhone' : /iPad/.test(ua) ? 'iPad' : /Android/.test(ua) ? 'Android' : 'Telefon';

function rnd(n) { const a = 'abcdefghijkmnopqrstuvwxyz23456789'; const b = crypto.getRandomValues(new Uint8Array(n)); let s = ''; for (const x of b) s += a[x % a.length]; return s; }
function normCode(c) { return (c || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6); }
const clamp = (v, a, b) => Math.min(Math.max(v, a), b);

let code = normCode(hs.get('pc') || qs.get('pc')) || store.get('code', '');
if (hs.get('pc') || qs.get('pc')) { store.set('code', code); history.replaceState(null, '', location.pathname + location.search); }

// ---------------- Cihaz kontrolü ----------------
const isMobile = /iPhone|iPod|Android|iPad/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ||
  (matchMedia('(pointer:coarse)').matches && navigator.maxTouchPoints > 0 && Math.min(screen.width, screen.height) < 820);
const force = qs.get('force') === '1';

function show(id) { for (const s of ['desktop', 'setup', 'pad']) $('#' + s).hidden = s !== id; }

function qrSvg(text) {
  try { const q = qrcode(0, 'M'); q.addData(text); q.make(); return q.createSvgTag({ cellSize: 6, margin: 0, scalable: true }); }
  catch { return ''; }
}
if (!isMobile && !force) {
  show('desktop');
  const url = location.origin + location.pathname + (code ? '#pc=' + code : '');
  $('#desktop-url').textContent = url;
  $('#desktop-qr').innerHTML = qrSvg(url);
  return;
}

// =====================================================================
// Dokunsal geri bildirim (titreşim)
// Android: Vibration API. iPhone: Safari titreşim API'si sunmaz; iOS 18+'da
// "switch" onay kutusunun dokunsal tıkı kullanılır (hafif, kısa tıklar).
// =====================================================================
const Hap = {
  vib: typeof navigator.vibrate === 'function',
  sw: $('#hap-lbl'),
  tap(ms = 12) {
    if (this.vib) { try { navigator.vibrate(ms); } catch {} }
    else { try { this.sw.click(); } catch {} }
  },
  connect() { if (!cfg.hcon) return; if (this.vib) navigator.vibrate([30, 70, 45]); else { this.tap(); setTimeout(() => this.tap(), 120); setTimeout(() => this.tap(), 240); } },
};
const PROFILES = {
  // FIFA / EA FC: şut, müdahale, direk, gol anlarında kısa ve net vuruşlar; zayıf ortam titreşimini yok say
  fifa: { low: 1.0, high: 0.85, th: 0.10, gain: 1.2, maxMs: 900 },
  gen: { low: 1.0, high: 0.7, th: 0.05, gain: 1.0, maxMs: 3000 },
  max: { low: 1.0, high: 1.0, th: 0.03, gain: 1.6, maxMs: 3000 },
};
const Rumble = {
  lvl: 0, since: 0, timer: null, stopT: null,
  set(l, r) {
    if (!cfg.hgame) { this.stop(); return; }
    const p = PROFILES[cfg.hprof] || PROFILES.fifa;
    let i = Math.max(l * p.low, r * p.high) / 255 * p.gain * (cfg.hgain / 100);
    i = clamp(i, 0, 1);
    if (i < p.th) { this.stop(); return; }
    this.lvl = i; this.since = performance.now();
    clearTimeout(this.stopT);
    this.stopT = setTimeout(() => this.stop(), p.maxMs); // takılı kalmasın
    if (Hap.vib) {
      // titreşim motoru: güce göre açık/kapalı oranı
      if (i > 0.85) navigator.vibrate(p.maxMs);
      else {
        const on = Math.round(10 + 45 * i), off = Math.max(8, 60 - on), pat = [];
        for (let t = 0; t < p.maxMs; t += on + off) pat.push(on, off);
        navigator.vibrate(pat);
      }
    } else if (!this.timer) this.loop();
  },
  loop() {
    if (this.lvl <= 0) { this.timer = null; return; }
    Hap.tap();
    this.timer = setTimeout(() => this.loop(), Math.round(150 - 112 * this.lvl)); // güçlü = sık tık
  },
  stop() {
    this.lvl = 0; clearTimeout(this.stopT); clearTimeout(this.timer); this.timer = null;
    if (Hap.vib) { try { navigator.vibrate(0); } catch {} }
  },
};

// =====================================================================
// Kol durumu ve paket
// =====================================================================
const BIT = { A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, BACK: 6, START: 7, LS: 8, RS: 9, HOME: 10, UP: 11, DOWN: 12, LEFT: 13, RIGHT: 14, TOUCH: 15, LT: 16, RT: 17 };
const counts = new Uint8Array(18);
const st = { lx: 0, ly: 0, rx: 0, ry: 0 };
let seq = 0;
const pkt = new ArrayBuffer(18), pv = new DataView(pkt);
function buildPacket() {
  let b = 0;
  for (let i = 0; i < 16; i++) if (counts[i]) b |= (1 << i);
  seq = (seq + 1) & 0xffff;
  pv.setUint8(0, 1); pv.setUint8(1, 0); pv.setUint16(2, seq, true);
  pv.setUint32(4, b >>> 0, true);
  pv.setInt16(8, st.lx, true); pv.setInt16(10, st.ly, true);
  pv.setInt16(12, st.rx, true); pv.setInt16(14, st.ry, true);
  pv.setUint8(16, counts[16] ? 255 : 0); pv.setUint8(17, counts[17] ? 255 : 0);
  return pkt;
}
let lastSent = 0;
function flush() { if (link && link.ready) { link.send(buildPacket()); lastSent = performance.now(); } }
// Boştayken de 40 ms'de bir tam durum gönder: kayıp paket asla takılı tuş bırakmaz.
setInterval(() => { if (performance.now() - lastSent > 38) flush(); }, 20);

// =====================================================================
// Etiketler
// =====================================================================
const SYM = {
  tri: '<svg viewBox="0 0 24 24"><path d="M12 4.5 20.5 19h-17z" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linejoin="round"/></svg>',
  cir: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="7.8" fill="none" stroke="currentColor" stroke-width="2.3"/></svg>',
  crs: '<svg viewBox="0 0 24 24"><path d="M5.5 5.5l13 13m0-13l-13 13" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
  sqr: '<svg viewBox="0 0 24 24"><rect x="5" y="5" width="14" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="2.3"/></svg>',
};
const LABELS = {
  ps: { Y: SYM.tri, B: SYM.cir, A: SYM.crs, X: SYM.sqr, LT: 'L2', LB: 'L1', RB: 'R1', RT: 'R2', BACK: 'SHARE', START: 'OPTIONS', TOUCH: 'Touchpad' },
  xb: { Y: 'Y', B: 'B', A: 'A', X: 'X', LT: 'LT', LB: 'LB', RB: 'RB', RT: 'RT', BACK: 'VIEW', START: 'MENU', TOUCH: 'View' },
};
const NAMES = {
  ps: { LT: 'L2', LB: 'L1', RB: 'R1', RT: 'R2', BACK: 'Share', START: 'Options', TOUCH: 'Touchpad', HOME: 'PS tuşu', MENU: 'Ayarlar', LS: 'L3', RS: 'R3', STICK_L: 'Sol analog', STICK_R: 'Sağ analog', DPAD: 'Yön tuşları', FACE: '△ ○ ✕ □' },
  xb: { LT: 'LT', LB: 'LB', RB: 'RB', RT: 'RT', BACK: 'View', START: 'Menu', TOUCH: 'Touchpad', HOME: 'Home', MENU: 'Ayarlar', LS: 'L3', RS: 'R3', STICK_L: 'Sol analog', STICK_R: 'Sağ analog', DPAD: 'Yön tuşları', FACE: 'Y B A X' },
};
function applyStyle() {
  document.body.classList.toggle('xb', cfg.style === 'xb');
  const L = LABELS[cfg.style] || LABELS.ps;
  $$('[data-lbl]').forEach((el) => { el.innerHTML = L[el.dataset.lbl] ?? ''; });
  document.documentElement.style.setProperty('--op', cfg.op / 100);
}

// =====================================================================
// Düzen motoru: her öğenin merkezi (sahnenin oranı) + boyut çarpanı
// =====================================================================
const stage = $('#stage');
const BASE = { // genişlik, yükseklik (u = sahne yüksekliğinin %1'i)
  LT: [25, 12.5], LB: [21, 10.5], RB: [21, 10.5], RT: [25, 12.5],
  BACK: [11, 11], TOUCH: [72, 19], START: [11, 11], HOME: [12, 12], MENU: [27, 9.5],
  LS: [10, 10], RS: [10, 10], STICK_L: [38, 38], STICK_R: [32, 32], DPAD: [34, 34], FACE: [48, 48],
};
const DEF = {
  LT: [0.062, 0.0625], LB: [0.187, 0.0525], RB: [0.813, 0.0525], RT: [0.938, 0.0625],
  BACK: [0.288, 0.11], TOUCH: [0.5, 0.11], START: [0.712, 0.11], HOME: [0.5, 0.295], MENU: [0.5, 0.425],
  LS: [0.385, 0.425], RS: [0.615, 0.425], STICK_L: [0.16, 0.55], STICK_R: [0.635, 0.74], DPAD: [0.35, 0.78], FACE: [0.86, 0.47],
};
const IDS = Object.keys(BASE);
const els = {}; $$('#stage [data-id]').forEach((e) => { els[e.dataset.id] = e; });
const LAYOUT_VER = 1;
let layout = store.get('layout', null);
if (!layout || layout._v !== LAYOUT_VER) layout = { _v: LAYOUT_VER };
let U = 3.7, SW = 0, SH = 0;

function L(id) { const d = DEF[id], v = layout[id]; return { x: v ? v.x : d[0], y: v ? v.y : d[1], s: v ? v.s : 1 }; }
function rectOf(id, p = L(id)) {
  const w = BASE[id][0] * U * p.s, h = BASE[id][1] * U * p.s;
  const cx = p.x * SW, cy = p.y * SH;
  return { l: cx - w / 2, t: cy - h / 2, r: cx + w / 2, b: cy + h / 2, w, h, cx, cy };
}
function placeAll() {
  SW = stage.clientWidth; SH = stage.clientHeight;
  if (!SW || !SH) return;
  U = Math.min(SH / 100, SW / 205);
  document.documentElement.style.setProperty('--u', U.toFixed(3) + 'px');
  for (const id of IDS) place(id);
}
function place(id) {
  const e = els[id], p = L(id), r = rectOf(id, p);
  e.style.left = r.l + 'px'; e.style.top = r.t + 'px'; e.style.width = r.w + 'px'; e.style.height = r.h + 'px';
  e.style.setProperty('--k', (U * p.s).toFixed(3) + 'px');
  if (id === 'STICK_L' || id === 'STICK_R') placeZone(id === 'STICK_L' ? 'l' : 'r');
}
function placeZone(side) {
  // Görünmez dokunma alanı: analogun ~2.3 katı; diğer tuşlar üstte olduğu için onlara dokunuş öncelikli
  const r = rectOf(side === 'l' ? 'STICK_L' : 'STICK_R'), z = $('#z-' + side);
  const zw = Math.min(r.w * 2.3, SW * 0.45), zh = Math.min(r.h * 2.3, SH);
  const l = clamp(r.cx - zw / 2, 0, SW - zw), t = clamp(r.cy - zh / 2, 0, SH - zh);
  Object.assign(z.style, { left: l + 'px', top: t + 'px', width: zw + 'px', height: zh + 'px' });
}
function overlaps(id, p) {
  const a = rectOf(id, p), m = 2;
  if (a.l < -1 || a.t < -1 || a.r > SW + 1 || a.b > SH + 1) return 'edge';
  for (const o of IDS) {
    if (o === id) continue;
    const b = rectOf(o);
    if (a.l < b.r + m && a.r > b.l - m && a.t < b.b + m && a.b > b.t - m) return o;
  }
  return null;
}
function saveLayout() { store.set('layout', layout); }

// =====================================================================
// Analog çubuklar
// =====================================================================
class Stick {
  constructor(side) {
    this.side = side; this.id = side === 'l' ? 'STICK_L' : 'STICK_R';
    this.zone = $('#z-' + side); this.base = els[this.id]; this.knob = $('#knob-' + side);
    this.pid = null; this.ox = 0; this.oy = 0; this.R = 50;
  }
  down(pid, x, y) {
    this.pid = pid;
    const sr = stage.getBoundingClientRect(), r = rectOf(this.id), zr = this.zone.getBoundingClientRect();
    this.R = r.w * 0.42;
    let cx = sr.left + r.cx, cy = sr.top + r.cy;
    if (cfg.float) {
      const m = r.w * 0.3;
      cx = clamp(x, zr.left + m, zr.right - m); cy = clamp(y, zr.top + m, zr.bottom - m);
    }
    this.ox = cx; this.oy = cy;
    this.base.classList.add('live');
    this.base.style.transform = `translate(${cx - sr.left - r.cx}px,${cy - sr.top - r.cy}px)`;
    this.move(x, y);
  }
  move(x, y) {
    let dx = x - this.ox, dy = y - this.oy;
    const d = Math.hypot(dx, dy), R = this.R;
    if (d > R) { dx *= R / d; dy *= R / d; }
    this.knob.style.transform = `translate(${dx}px,${dy}px)`;
    const m = Math.min(d / R, 1), dz = cfg.dz / 100;
    let vx = 0, vy = 0;
    if (m > dz && d > 0) {
      let s = (m - dz) / (1 - dz);
      if (cfg.curve === 'soft') s = Math.pow(s, 1.7); // merkezde ince ayar, kenarda tam hız
      const dd = Math.min(d, R); // dx,dy yukarıda R'ye kırpıldı
      vx = (dx / dd) * s; vy = (dy / dd) * s;
    }
    this.set(Math.round(vx * 32767), Math.round(-vy * 32767));
  }
  up() {
    this.pid = null;
    this.base.classList.remove('live');
    this.base.style.transform = ''; this.knob.style.transform = '';
    this.set(0, 0);
  }
  set(x, y) {
    const kx = this.side + 'x', ky = this.side + 'y';
    if (st[kx] !== x || st[ky] !== y) { st[kx] = x; st[ky] = y; flush(); }
  }
}
const sticks = { l: new Stick('l'), r: new Stick('r') };

// =====================================================================
// Dokunma motoru
// =====================================================================
const elsByBit = {};
$$('[data-bit]').forEach((el) => { (elsByBit[BIT[el.dataset.bit]] ||= []).push(el); });
const dpadEls = { UP: $('#d-UP'), DOWN: $('#d-DOWN'), LEFT: $('#d-LEFT'), RIGHT: $('#d-RIGHT') };
const dpad = $('#dpad');

function press(bit) {
  if (counts[bit]++ === 0) {
    (elsByBit[bit] || []).forEach((e) => e.classList.add('on'));
    for (const k in dpadEls) if (BIT[k] === bit) dpadEls[k].classList.add('on');
    if (cfg.hbtn) Hap.tap(9);
    flush();
  }
}
function release(bit) {
  if (counts[bit] && --counts[bit] === 0) {
    (elsByBit[bit] || []).forEach((e) => e.classList.remove('on'));
    for (const k in dpadEls) if (BIT[k] === bit) dpadEls[k].classList.remove('on');
    flush();
  }
}
function dpadBits(x, y) {
  const r = dpad.getBoundingClientRect();
  const dx = x - (r.left + r.width / 2), dy = y - (r.top + r.height / 2);
  if (Math.hypot(dx, dy) < r.width * 0.12) return [];
  const a = Math.atan2(dy, dx) * 180 / Math.PI;
  const sector = Math.round(((a + 360) % 360) / 45) % 8;
  return [['RIGHT'], ['RIGHT', 'DOWN'], ['DOWN'], ['DOWN', 'LEFT'], ['LEFT'], ['LEFT', 'UP'], ['UP'], ['UP', 'RIGHT']][sector].map((k) => BIT[k]);
}
function setBits(rec, bits) {
  for (const b of bits) if (!rec.bits.includes(b)) press(b);
  for (const b of rec.bits) if (!bits.includes(b)) release(b);
  rec.bits = bits;
}
function ctlAt(x, y) {
  let el = document.elementFromPoint(x, y);
  while (el && el !== stage) { if (el.dataset && el.dataset.ctl) return el; el = el.parentElement; }
  return null;
}
function idAt(x, y) {
  // düzenleme modunda: dokunulan noktadaki düzen öğesi (analog dahil)
  const sr = stage.getBoundingClientRect(), px = x - sr.left, py = y - sr.top;
  let best = null;
  for (const id of IDS) { const r = rectOf(id); if (px >= r.l && px <= r.r && py >= r.t && py <= r.b) { if (!best || r.w * r.h < rectOf(best).w * rectOf(best).h) best = id; } }
  return best;
}

const ptrs = new Map();
const pad = $('#pad');
let editing = false;

pad.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (editing) { editDown(e); return; }
  const el = ctlAt(e.clientX, e.clientY);
  if (!el) return;
  const kind = el.dataset.ctl;
  const rec = { kind, el, bits: [] };
  if (kind === 'btn') setBits(rec, [BIT[el.dataset.bit]]);
  else if (kind === 'dpad') setBits(rec, dpadBits(e.clientX, e.clientY));
  else if (kind === 'menu') { el.classList.add('on'); }
  else if (kind === 'stick') {
    const s = sticks[el.dataset.stick];
    if (s.pid !== null) return;
    rec.stick = s; s.down(e.pointerId, e.clientX, e.clientY);
  }
  ptrs.set(e.pointerId, rec);
  try { pad.setPointerCapture(e.pointerId); } catch {}
}, { passive: false });

pad.addEventListener('pointermove', (e) => {
  if (editing) { editMove(e); return; }
  const rec = ptrs.get(e.pointerId);
  if (!rec) return;
  e.preventDefault();
  const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
  const p = evs && evs.length ? evs[evs.length - 1] : e;
  if (rec.kind === 'stick') rec.stick.move(p.clientX, p.clientY);
  else if (rec.kind === 'dpad') setBits(rec, dpadBits(p.clientX, p.clientY));
  else if (rec.kind === 'btn' && rec.el.dataset.slide) {
    const el = ctlAt(p.clientX, p.clientY);
    if (el && el !== rec.el && el.dataset.slide === rec.el.dataset.slide) { rec.el = el; setBits(rec, [BIT[el.dataset.bit]]); }
  }
}, { passive: false });

function end(e) {
  if (editing) { editUp(e); return; }
  const rec = ptrs.get(e.pointerId);
  if (!rec) return;
  ptrs.delete(e.pointerId);
  if (rec.kind === 'stick') rec.stick.up();
  else if (rec.kind === 'menu') {
    rec.el.classList.remove('on');
    if (e.type === 'pointerup' && ctlAt(e.clientX, e.clientY) === rec.el) openSettings();
  } else setBits(rec, []);
}
pad.addEventListener('pointerup', end);
pad.addEventListener('pointercancel', end);
for (const t of ['touchstart', 'touchmove', 'gesturestart', 'gesturechange', 'contextmenu', 'dblclick'])
  pad.addEventListener(t, (e) => e.preventDefault(), { passive: false });
document.addEventListener('gesturestart', (e) => e.preventDefault());

function releaseAll() {
  for (const [, rec] of ptrs) { if (rec.kind === 'stick') rec.stick.up(); else if (rec.bits) setBits(rec, []); }
  ptrs.clear(); counts.fill(0);
  $$('#stage .on').forEach((e) => e.classList.remove('on'));
  flush();
}

// =====================================================================
// Düzen düzenleyici: sürükle, boyutlandır, üst üste binmeyi engelle
// =====================================================================
let sel = null, drag = null;
const eb = { bar: $('#editbar'), name: $('#eb-name'), size: $('#eb-size'), pct: $('#eb-pct') };
function startEdit() {
  closeSettings(); releaseAll();
  editing = true; document.body.classList.add('editing'); eb.bar.hidden = false; toast.hidden = true;
  select(null);
}
function stopEdit() {
  editing = false; document.body.classList.remove('editing'); eb.bar.hidden = true;
  select(null); drag = null; saveLayout();
}
function select(id) {
  if (sel) els[sel].classList.remove('sel');
  sel = id;
  if (!id) { eb.name.textContent = 'Bir tuşu sürükleyin'; eb.size.disabled = true; eb.pct.textContent = '—'; eb.bar.classList.add('low'); return; }
  els[id].classList.add('sel');
  eb.name.textContent = (NAMES[cfg.style] || NAMES.ps)[id];
  eb.size.disabled = false; eb.size.value = Math.round(L(id).s * 100); eb.pct.textContent = eb.size.value + '%';
  eb.bar.classList.toggle('low', L(id).y < 0.5);
}
function bump(id) { const e = els[id]; e.classList.remove('bump'); void e.offsetWidth; e.classList.add('bump'); Hap.tap(20); }
function editDown(e) {
  const id = idAt(e.clientX, e.clientY);
  select(id);
  if (!id) return;
  const p = L(id), sr = stage.getBoundingClientRect();
  drag = { pid: e.pointerId, id, dx: p.x * SW - (e.clientX - sr.left), dy: p.y * SH - (e.clientY - sr.top) };
  try { pad.setPointerCapture(e.pointerId); } catch {}
}
function editMove(e) {
  if (!drag || drag.pid !== e.pointerId) return;
  e.preventDefault();
  const id = drag.id, sr = stage.getBoundingClientRect(), cur = L(id), r = rectOf(id);
  let nx = (e.clientX - sr.left + drag.dx), ny = (e.clientY - sr.top + drag.dy);
  nx = clamp(nx, r.w / 2, SW - r.w / 2) / SW; ny = clamp(ny, r.h / 2, SH - r.h / 2) / SH;
  // Çakışırsa önce tek eksende kaydırmayı dene (öğe diğerinin kenarı boyunca kayar)
  for (const c of [{ x: nx, y: ny }, { x: nx, y: cur.y }, { x: cur.x, y: ny }]) {
    const p = { ...cur, ...c };
    if (!overlaps(id, p)) { layout[id] = p; place(id); return; }
  }
}
function editUp(e) { if (drag && drag.pid === e.pointerId) { drag = null; saveLayout(); if (sel) eb.bar.classList.toggle('low', L(sel).y < 0.5); } }
eb.size.addEventListener('input', () => {
  if (!sel) return;
  const cur = L(sel), s = eb.size.value / 100, p = { ...cur, s };
  // büyürken kenara taşarsa merkezi içeri çek
  const w = BASE[sel][0] * U * s / 2, h = BASE[sel][1] * U * s / 2;
  p.x = clamp(p.x * SW, w, SW - w) / SW; p.y = clamp(p.y * SH, h, SH - h) / SH;
  const hit = overlaps(sel, p);
  if (hit && s > cur.s) { eb.size.value = Math.round(cur.s * 100); bump(hit === 'edge' ? sel : hit); return; }
  layout[sel] = p; place(sel); eb.pct.textContent = Math.round(s * 100) + '%';
});
eb.size.addEventListener('change', saveLayout);
$('#eb-done').addEventListener('click', stopEdit);
$('#eb-flip').addEventListener('click', () => eb.bar.classList.toggle('low'));
$('#eb-reset').addEventListener('click', () => { layout = { _v: LAYOUT_VER }; placeAll(); select(null); saveLayout(); });

// =====================================================================
// Bağlantı katmanı
// =====================================================================
let link = null, rttAvg = null, lastErr = '', padKind = '';
const menu = $('#menu'), toast = $('#toast');
function setStatus(kind, text, detail) {
  menu.classList.toggle('ok', kind === 'ok'); menu.classList.toggle('bad', kind === 'bad');
  $('#status-txt').textContent = text;
  if (kind === 'bad' && detail) lastErr = detail;
  if (kind === 'ok') lastErr = '';
  toast.hidden = kind === 'ok' || !lastErr || editing;
  if (!toast.hidden) toast.textContent = lastErr;
  refreshSettings();
}

function onCtl(msg) {
  let m; try { m = JSON.parse(msg); } catch { return; }
  if (m.t === 'welcome') { padKind = 'Oyuncu ' + m.slot + ' · ' + (m.pad === 'ds4' ? 'DualShock 4' : 'Xbox 360') + (m.pad_ok === false ? ' (sürücü yok!)' : ''); refreshSettings(); Hap.connect(); }
  else if (m.t === 'rumble') Rumble.set(m.l | 0, m.r | 0);
  else if (m.t === 'kick') { link && link.close(true); Rumble.stop(); setStatus('bad', 'Ayrıldı', 'Bilgisayar bu kolu çıkardı. Yeniden bağlanmak için ⚙ → Yeniden bağlan.'); }
  else if (m.t === 'reject') { link && link.close(true); toSetup(m.reason || 'Bağlantı reddedildi'); }
}
function onBin(buf) {
  const v = new DataView(buf);
  if (v.getUint8(0) === 3 && buf.byteLength >= 12) {
    const rtt = performance.now() - v.getFloat64(4, true);
    rttAvg = rttAvg === null ? rtt : rttAvg * 0.8 + rtt * 0.2;
    setStatus('ok', Math.max(1, Math.round(rttAvg)) + ' ms');
    $('#s-rtt').textContent = rtt.toFixed(1) + ' ms (ort. ' + rttAvg.toFixed(1) + ')';
  }
}
const pingBuf = new ArrayBuffer(12), pingV = new DataView(pingBuf);
let pingId = 0;
setInterval(() => {
  if (!link || !link.ready) return;
  pingV.setUint8(0, 2); pingV.setUint8(1, 0); pingV.setUint16(2, (pingId = (pingId + 1) & 0xffff), true);
  pingV.setFloat64(4, performance.now(), true);
  link.send(pingBuf);
}, 1000);
setInterval(() => { if (link && link.ready && rttAvg !== null) link.sendText(JSON.stringify({ t: 'rtt', v: Math.round(rttAvg * 10) / 10 })); }, 2000);

function hello() { return JSON.stringify({ t: 'hello', id: clientId, name: devName, code, v: VERSION }); }

// --- Aynı ağ (bilgisayar sayfayı sunduğunda): WebSocket ---
class LanLink {
  constructor(cb) {
    this.kind = 'lan'; this.cb = cb; this.ready = false; this.dead = false;
    const ws = this.ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');
    ws.binaryType = 'arraybuffer';
    ws.onopen = () => { ws.send(hello()); this.ready = true; cb.open(); };
    ws.onmessage = (e) => (typeof e.data === 'string' ? onCtl(e.data) : onBin(e.data));
    ws.onclose = () => this.fail('Bilgisayarla bağlantı koptu. Uygulama açık mı?');
    ws.onerror = () => {};
  }
  send(b) { if (this.ws.readyState === 1) this.ws.send(b); }
  sendText(t) { if (this.ws.readyState === 1) this.ws.send(t); }
  fail(why) { if (this.dead) return; this.dead = true; this.ready = false; try { this.ws.close(); } catch {} this.cb.close(why, this.manual); }
  close(manual) { this.manual = manual; this.fail('Kapatıldı'); }
}

// --- İnternet üzerinden eşleşme + doğrudan P2P: WebRTC ---
class RtcLink {
  constructor(cb) {
    this.kind = 'rtc'; this.cb = cb; this.ready = false; this.dead = false; this.stage = 'sig';
    this.peer = 'pcr-' + rnd(10); this.target = 'pcremote-' + code.toLowerCase();
    this.timer = setTimeout(() => this.fail({
      sig: 'Eşleşme sunucusuna ulaşılamadı. Telefonun internet bağlantısını kontrol edin.',
      offer: 'Bilgisayar cevap vermedi. baslat.bat açık mı, paneldeki kod ' + code + ' mi?',
      ice: 'Bilgisayar bulundu ama doğrudan bağlantı kurulamadı. Telefon ve bilgisayar aynı Wi-Fi ağında mı? (Misafir ağı / VPN engelleyebilir)',
    }[this.stage]), 15000);
    const ws = this.sigWs = new WebSocket(`${SIG_URL}?key=${encodeURIComponent(SIG_KEY)}&id=${this.peer}&token=${rnd(10)}&version=1.5.4`);
    ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } this.onSig(m); };
    ws.onerror = () => {};
    ws.onclose = () => { clearInterval(this.hb); if (!this.ready && !this.dead && this.stage === 'sig') this.fail('Eşleşme sunucusuna bağlanılamadı. İnternet bağlantınızı kontrol edin.'); };
    this.hb = setInterval(() => { if (ws.readyState === 1) ws.send('{"type":"HEARTBEAT"}'); }, 5000);
  }
  signal(type, payload) { if (this.sigWs && this.sigWs.readyState === 1) this.sigWs.send(JSON.stringify({ type, dst: this.target, payload })); }
  async onSig(m) {
    try {
      if (m.type === 'OPEN') await this.offer();
      else if (m.type === 'ANSWER' && m.payload) {
        if (m.payload.error) return this.fail(m.payload.error);
        this.stage = 'ice'; setStatus('wait', 'Kuruluyor…');
        await this.pc.setRemoteDescription({ type: 'answer', sdp: m.payload.sdp });
      }
      else if (m.type === 'EXPIRE') this.fail('Bilgisayar çevrimdışı. baslat.bat açık mı, paneldeki kod ' + code + ' mi?');
      else if (m.type === 'ERROR' || m.type === 'ID-TAKEN' || m.type === 'INVALID-KEY') this.fail('Eşleşme hatası: ' + ((m.payload && m.payload.msg) || m.type));
    } catch (err) { this.fail('WebRTC hatası: ' + err.message); }
  }
  async offer() {
    this.stage = 'offer'; setStatus('wait', 'PC aranıyor…');
    const pc = this.pc = new RTCPeerConnection({ iceServers: ICE });
    const pad = this.dc = pc.createDataChannel('pad', { ordered: false, maxRetransmits: 0 });
    const ctl = this.ctl = pc.createDataChannel('ctl', { ordered: true });
    pad.binaryType = 'arraybuffer';
    pad.onmessage = (e) => { if (typeof e.data !== 'string') onBin(e.data); };
    ctl.onmessage = (e) => onCtl(e.data);
    let opened = 0;
    const op = () => { if (++opened === 2) { clearTimeout(this.timer); ctl.send(hello()); this.ready = true; this.cb.open(); try { this.sigWs.close(); } catch {} } };
    pad.onopen = op; ctl.onopen = op;
    pad.onclose = () => this.fail('Bağlantı koptu');
    pc.onconnectionstatechange = () => {
      const s = pc.connectionState;
      if (s === 'failed') this.fail('Doğrudan bağlantı kurulamadı. Telefon ve bilgisayar aynı Wi-Fi ağında mı?');
      else if (s === 'closed') this.fail('Bağlantı koptu');
      else if (s === 'disconnected') { this.dt = setTimeout(() => { if (pc.connectionState === 'disconnected') this.fail('Bağlantı koptu'); }, 2500); }
      else if (s === 'connected') clearTimeout(this.dt);
    };
    await pc.setLocalDescription(await pc.createOffer());
    await new Promise((res) => {
      if (pc.iceGatheringState === 'complete') return res();
      const t = setTimeout(res, 1200);
      pc.addEventListener('icegatheringstatechange', () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); res(); } });
    });
    this.signal('OFFER', { sdp: pc.localDescription.sdp, id: clientId, name: devName, v: VERSION });
  }
  send(b) { if (this.dc && this.dc.readyState === 'open') { try { this.dc.send(b); } catch {} } }
  sendText(t) { if (this.ctl && this.ctl.readyState === 'open') { try { this.ctl.send(t); } catch {} } }
  fail(why) {
    if (this.dead) return; this.dead = true; this.ready = false;
    clearTimeout(this.timer); clearTimeout(this.dt); clearInterval(this.hb);
    try { this.sigWs && this.sigWs.close(); } catch {}
    try { this.pc && this.pc.close(); } catch {}
    this.cb.close(why, this.manual);
  }
  close(manual) { this.manual = manual; if (this.ready) this.sendText('{"t":"bye"}'); this.fail('Kapatıldı'); }
}

let retry = 0, retryT = null;
function connect() {
  clearTimeout(retryT);
  if (link) { const l = link; link = null; l.close(true); }
  if (!LAN && !code) return toSetup();
  setStatus('wait', 'Bağlanıyor…');
  rttAvg = null;
  const cb = {
    open: () => { retry = 0; setStatus('ok', 'Bağlandı'); flush(); },
    close: (why, manual) => {
      if (link !== l) return;
      link = null; rttAvg = null; padKind = ''; Rumble.stop();
      if (manual) return;
      const wait = Math.min(1000 * 2 ** retry++, 8000);
      setStatus('bad', 'Yeniden deneniyor', why);
      retryT = setTimeout(() => { if (!document.hidden) connect(); }, wait);
    },
  };
  const l = link = LAN ? new LanLink(cb) : new RtcLink(cb);
}

// =====================================================================
// Ekranlar ve ayarlar
// =====================================================================
function toSetup(err) {
  if (link) { const l = link; link = null; l.close(true); }
  closeSettings();
  show('setup');
  $('#setup-err').textContent = err || '';
  $('#code-input').value = code || '';
  const standalone = navigator.standalone || matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches;
  $('#a2hs').hidden = !!standalone || !/iPhone|iPad/.test(ua);
}
function toPad() {
  show('pad'); applyStyle();
  requestAnimationFrame(placeAll);
  connect();
  wake();
}
$('#code-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const c = normCode($('#code-input').value);
  if (c.length !== 6) { $('#setup-err').textContent = 'Kod 6 karakter olmalı'; return; }
  code = c; store.set('code', c); $('#code-input').blur();
  toPad();
});
$('#code-input').addEventListener('input', (e) => { e.target.value = normCode(e.target.value); });

const settings = $('#settings');
function openSettings() { releaseAll(); settings.hidden = false; settings.scrollTop = 0; refreshSettings(); }
function closeSettings() { settings.hidden = true; }
function refreshSettings() {
  if (settings.hidden) return;
  const ready = link && link.ready;
  $('#s-conn').textContent = ready ? 'Bağlı · ' + (link.kind === 'lan' ? 'Wi-Fi doğrudan' : 'WebRTC (P2P)') : (link ? 'Bağlanıyor…' : 'Bağlı değil');
  if (!ready) $('#s-rtt').textContent = '—';
  $('#s-slot').textContent = padKind || '—';
  $('#s-code').textContent = LAN ? 'Wi-Fi' : (code || '—');
  $('#s-err').hidden = !lastErr; $('#s-err').textContent = lastErr;
  $('#s-ver').textContent = VERSION;
  $$('.seg').forEach((sg) => { const v = String(cfg[sg.dataset.opt] === true ? 1 : cfg[sg.dataset.opt] === false ? 0 : cfg[sg.dataset.opt]); sg.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.v === v)); });
  $('#o-dz').value = cfg.dz; $('#o-dz-v').textContent = '%' + cfg.dz;
  $('#o-op').value = cfg.op;
  $('#o-hgain').value = cfg.hgain; $('#o-hgain-v').textContent = '%' + cfg.hgain;
  $('#o-hgame').checked = cfg.hgame; $('#o-hbtn').checked = cfg.hbtn; $('#o-hcon').checked = cfg.hcon;
  $('#hap-note').textContent = Hap.vib
    ? 'Telefonunuz titreşim motorunu tam destekliyor.'
    : 'iPhone notu: Safari web sitelerine titreşim motoru erişimi vermez. iOS 18 ve üzerinde hafif "tık" geri bildirimleri kullanılır; güçlü titreşimde tıklar sıklaşır. Sessiz modda ve Düşük Güç Modu\'nda çalışmayabilir.';
}
$('#st-close').addEventListener('click', closeSettings);
$$('.seg').forEach((sg) => sg.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const k = sg.dataset.opt; let v = b.dataset.v;
  if (k === 'float') v = v === '1';
  setCfg(k, v);
  if (k === 'style') applyStyle();
  refreshSettings();
}));
$('#o-dz').addEventListener('input', (e) => { setCfg('dz', +e.target.value); refreshSettings(); });
$('#o-op').addEventListener('input', (e) => { setCfg('op', +e.target.value); applyStyle(); });
$('#o-hgain').addEventListener('input', (e) => { setCfg('hgain', +e.target.value); refreshSettings(); });
$('#o-hgame').addEventListener('change', (e) => { setCfg('hgame', e.target.checked); if (!e.target.checked) Rumble.stop(); });
$('#o-hbtn').addEventListener('change', (e) => setCfg('hbtn', e.target.checked));
$('#o-hcon').addEventListener('change', (e) => setCfg('hcon', e.target.checked));
$('#a-htest').addEventListener('click', () => {
  const prev = cfg.hgame; cfg.hgame = true;
  Rumble.set(255, 160); setTimeout(() => Rumble.set(90, 60), 500); setTimeout(() => { Rumble.stop(); cfg.hgame = prev; }, 1100);
});
$('#a-reconnect').addEventListener('click', () => { closeSettings(); retry = 0; connect(); });
$('#a-code').addEventListener('click', () => toSetup());
$('#a-code').hidden = LAN;
$('#a-edit').addEventListener('click', startEdit);
$('#a-reset').addEventListener('click', () => { layout = { _v: LAYOUT_VER }; saveLayout(); placeAll(); Hap.tap(); });

// Ekranı açık tut
let wl = null;
async function wake() { try { if ('wakeLock' in navigator && !wl) { wl = await navigator.wakeLock.request('screen'); wl.addEventListener('release', () => { wl = null; }); } } catch {} }

window.addEventListener('resize', () => requestAnimationFrame(placeAll));
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { releaseAll(); Rumble.stop(); }
  else if ($('#pad').hidden === false) { wake(); if (!link) { retry = 0; connect(); } }
});
window.addEventListener('pagehide', () => { releaseAll(); if (link) link.sendText('{"t":"bye"}'); });

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});

window.__pcr = { L, rectOf, overlaps, get layout() { return layout; } }; // test/tanılama
if (LAN || code) toPad(); else toSetup();
})();
