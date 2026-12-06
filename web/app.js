/* TactPad · PC Remote — telefon tarafı
 * Taşıma: WebRTC DataChannel (sırasız, yeniden göndermesiz = en düşük gecikme)
 *         veya aynı ağda doğrudan WebSocket (bilgisayar uygulaması sayfayı sunduğunda).
 * Her paket kolun TAM durumunu taşır; kaybolan paket bir sonrakiyle telafi edilir.
 * Tüm dokunma hesapları "sahne" koordinatında yapılır; arayüz dikeyde 90° döndürülse de doğru çalışır.
 */
'use strict';
(() => {
const VERSION = '8.2.7';
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);
const qs = new URLSearchParams(location.search);
const hs = new URLSearchParams(location.hash.slice(1));

const SIG_URL = qs.get('sig') || 'wss://0.peerjs.com/peerjs';
const SIG_KEY = qs.get('key') || 'peerjs';
// STUN: doğrudan yol (en düşük gecikme). TURN: doğrudan yol kurulamazsa (mobil veri, modem geri dönüş desteği yok) aracı.
// Kendi TURN sunucunuz varsa bağlantı adresine ?turn=turn:host:port&tu=kullanıcı&tp=şifre ekleyin.
const ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] },
  { urls: ['turn:openrelay.metered.ca:80', 'turn:openrelay.metered.ca:443', 'turn:openrelay.metered.ca:443?transport=tcp'], username: 'openrelayproject', credential: 'openrelayproject' }];
if (qs.get('turn')) ICE.unshift({ urls: qs.get('turn'), username: qs.get('tu') || '', credential: qs.get('tp') || '' });
let lanFallback = '';
const LAN = (window.PCR_LAN === true && qs.get('mode') !== 'rtc');
const THEMES = window.TACTPAD_THEMES || [{ id: 'tactpad', name: 'TactPad Original', tag: '', color: '#05060d' }];

// ---------------- Ayarlar ----------------
const store = {
  get(k, d) { try { const v = localStorage.getItem('pcr.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('pcr.' + k, JSON.stringify(v)); } catch {} },
};
const cfg = {
  theme: store.get('theme', 'tactpad'),
  style: store.get('style', 'ps'),
  float: store.get('float', true),
  curve: store.get('curve', 'lin'),
  dz: store.get('dz', 8),
  op: store.get('op', 100),
  anim: store.get('anim', true),
  sweep: store.get('sweep', false),
  hgame: store.get('hgame', true),
  hfx: store.get('hfx', true),
  hprof: store.get('hprof', 'fifa'),
  hgain: store.get('hgain', 100),
  hbtn: store.get('hbtn', true),
  hcon: store.get('hcon', true),
  hz: store.get('hz', '125'),
  tp: store.get('tp', 'mouse'),
  dpi: store.get('dpi', 1200),
  nat: store.get('nat', true),
};
function setCfg(k, v) { cfg[k] = v; store.set(k, v); if ((k === 'wtheme' || k === 'theme') && typeof sendLook === 'function') sendLook(); }
let MODE = 'pad';                 // 'pad' = oyun kolu · 'wheel' = direksiyon seti
cfg.wtheme = store.get('wtheme', 'tactpad');   // direksiyon modunun ayrı teması
let clientId = store.get('cid', null);
if (!clientId) { clientId = rnd(12); store.set('cid', clientId); }
const ua = navigator.userAgent;
const IOS = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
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

// Kendi logon: yalnızca bu telefonda (localStorage) saklanır
function applyLogo() {
  const d = store.get('logo', null);
  document.body.classList.toggle('has-logo', !!d);
  if (d) document.body.style.setProperty('--custom-logo', `url("${d}")`); else document.body.style.removeProperty('--custom-logo');
}
const MOUNTED = new Set(['tactpad']); // stil dosyası belleğe yüklenmiş temalar
function applyTheme() {
  const want = MODE === 'wheel' ? cfg.wtheme : cfg.theme;
  const th = MOUNTED.has(want) && THEMES.some((x) => x.id === want) ? want : 'tactpad';
  document.body.dataset.th = th;
  const t = THEMES.find((x) => x.id === th) || THEMES[0];
  const m = document.querySelector('meta[name=theme-color]'); if (m) m.content = t.color;
  document.body.classList.toggle('noanim', !cfg.anim);
  document.body.classList.toggle('sweep-on', !!cfg.sweep);
  applyWord();
  if (window.FX) FX.start(th);
}
// Temanın gerçek yazı logosu tema paketinde varsa touchpad'de "TACTPAD" yerine onu göster
function applyWord() {
  const t = THEMES.find((x) => x.id === cfg.theme) || THEMES[0];
  const ok = !!(t.word && document.body.classList.contains('pk-' + t.word));
  document.body.classList.toggle('word-on', ok);
  if (ok) document.body.style.setProperty('--tp-word', `var(--pk-${t.word})`); else document.body.style.removeProperty('--tp-word');
}
applyTheme(); applyLogo();

function show(id) {
  $('#desktop').hidden = id !== 'desktop'; $('#setup').hidden = id !== 'setup'; $('#land').hidden = id !== 'pad'; $('#home').hidden = id !== 'home';
  orient();
}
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
// Her zaman yatay: telefon dik tutulursa kök kapsayıcı 90° döndürülür
// =====================================================================
const land = $('#land'), stage = $('#stage'), pad = $('#pad');
let ROT = false;
function orient() {
  ROT = false; // dikey tutulunca arayüz döndürülmez; "yan çevirin" ekranı gösterilir
  document.body.classList.toggle('pad-on', !land.hidden);
  document.body.classList.toggle('rot', ROT);
  // çentik/Dynamic Island hangi yanda: yalnız o yana boşluk bırakılır, diğer yan ekranı kullanır
  let ang = (screen.orientation && typeof screen.orientation.angle === 'number') ? screen.orientation.angle : (typeof window.orientation === 'number' ? window.orientation : null);
  if (ang !== null) ang = ((ang % 360) + 360) % 360;
  document.body.classList.toggle('isl-l', ang === 90);
  document.body.classList.toggle('isl-r', ang === 270);
  document.documentElement.style.setProperty('--lw', innerHeight + 'px');
  document.documentElement.style.setProperty('--lh', innerWidth + 'px');
}
// Ekran koordinatını sahne (stage) koordinatına çevir
function toStage(cx, cy) {
  const px = ROT ? cy : cx, py = ROT ? innerWidth - cx : cy;
  return { x: px - stage.offsetLeft, y: py - stage.offsetTop };
}

// =====================================================================
// Dokunsal geri bildirim
// Android: Vibration API.  iPhone: Safari titreşim API'si sunmaz; iOS 18–26.4'te
// "switch" kutusunun dokunsal tıkı kullanılabilir (yalnızca dokunuş anında).
// Apple iOS 26.5'te bu yolu kapattı → ekranda titreşim efekti devreye girer.
// =====================================================================
function iosVersion() {
  const v = ua.match(/Version\/(\d+)\.(\d+)/) || ua.match(/OS (\d+)_(\d+)/);
  return v ? [+v[1], +v[2]] : null;
}
const IOSV = IOS ? iosVersion() : null;
const IOS_BLOCKED = !!(IOSV && (IOSV[0] > 26 || (IOSV[0] === 26 && IOSV[1] >= 5)));
const Hap = {
  vib: typeof navigator.vibrate === 'function',
  pending: 0,
  fire() { // iOS: geçici switch kutusunu tıkla (ios-haptics yöntemi)
    try {
      const l = document.createElement('label'); l.setAttribute('aria-hidden', 'true'); l.style.display = 'none';
      const i = document.createElement('input'); i.type = 'checkbox'; i.setAttribute('switch', '');
      l.appendChild(i); document.head.appendChild(l); l.click(); l.remove();
    } catch {}
  },
  tap(ms = 12) {
    if (this.vib) { try { navigator.vibrate(ms); } catch {} }
    else if (IOS) this.pending++; // bir sonraki touchstart/touchend (kullanıcı hareketi) içinde çalınır
  },
  flush() { if (this.pending) { this.pending = 0; this.fire(); } },
  connect() {
    if (!cfg.hcon) return;
    if (this.vib) navigator.vibrate([30, 70, 45]);
    flashFx(0.8, 380);
  },
};
document.addEventListener('touchstart', () => { Hap.flush(); if (Rumble.lvl > 0 && IOS) Hap.fire(); }, { capture: true, passive: true });
document.addEventListener('touchend', () => { Hap.flush(); if (Rumble.lvl > 0 && IOS) Hap.fire(); }, { capture: true, passive: true });

const PROFILES = {
  fifa: { low: 1.0, high: 0.85, th: 0.10, gain: 1.2, maxMs: 900 }, // şut/müdahale/gol: kısa, net
  gen: { low: 1.0, high: 0.7, th: 0.05, gain: 1.0, maxMs: 3000 },
  max: { low: 1.0, high: 1.0, th: 0.03, gain: 1.6, maxMs: 3000 },
};
function fx(level) {
  if (level > 0 && cfg.hfx) { pad.style.setProperty('--rmb', level.toFixed(2)); pad.classList.add('rumbling'); }
  else pad.classList.remove('rumbling');
}
let fxT = null;
function flashFx(level, ms) { if (!cfg.hfx) return; fx(level); clearTimeout(fxT); fxT = setTimeout(() => { if (Rumble.lvl <= 0) fx(0); }, ms); }
const Rumble = {
  lvl: 0, stopT: null, timer: null,
  set(l, r, force) {
    if (!cfg.hgame && !force) { this.stop(); return; }
    const p = PROFILES[cfg.hprof] || PROFILES.fifa;
    const i = clamp(Math.max(l * p.low, r * p.high) / 255 * p.gain * (cfg.hgain / 100), 0, 1);
    if (i < p.th) { this.stop(); return; }
    this.lvl = i;
    clearTimeout(this.stopT);
    this.stopT = setTimeout(() => this.stop(), p.maxMs); // takılı kalmasın
    fx(i);
    if (Hap.vib) {
      if (i > 0.85) navigator.vibrate(p.maxMs);
      else {
        const on = Math.round(10 + 45 * i), off = Math.max(8, 60 - on), pat = [];
        for (let t = 0; t < p.maxMs; t += on + off) pat.push(on, off);
        navigator.vibrate(pat);
      }
    } else if (IOS && !IOS_BLOCKED && !this.timer) this.loop();
  },
  loop() { // iOS 18–26.4: güce göre sıklaşan tıklar
    if (this.lvl <= 0) { this.timer = null; return; }
    Hap.fire();
    this.timer = setTimeout(() => this.loop(), Math.round(150 - 112 * this.lvl));
  },
  stop() {
    this.lvl = 0; clearTimeout(this.stopT); clearTimeout(this.timer); this.timer = null; fx(0);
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
  if (MODE === 'wheel' && window.TPW) { seq = (seq + 1) & 0xffff; return window.TPW.packet(seq); }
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
// Sürekli akış: seçilen hızda tam durum gönderilir. Hem kayıp paketi telafi eder hem de
// telefonun Wi-Fi radyosunu uyanık tutar (uyuyan radyo gecikmeyi artırır).
let streamT = null;
function startStream() {
  clearInterval(streamT);
  const period = 1000 / (+cfg.hz || 125);
  streamT = setInterval(() => { if (performance.now() - lastSent >= period - 1) flush(); }, Math.max(4, period / 2));
}
startStream();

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
const BASE = {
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
  // ekran oranı değişse bile öğe sahnenin dışına taşmasın
  const cx = clamp(p.x * SW, w / 2, Math.max(w / 2, SW - w / 2)), cy = clamp(p.y * SH, h / 2, Math.max(h / 2, SH - h / 2));
  return { l: cx - w / 2, t: cy - h / 2, r: cx + w / 2, b: cy + h / 2, w, h, cx, cy };
}
function placeAll() {
  const w = stage.clientWidth, h = stage.clientHeight;
  if (!w || !h || w < h) return; // sahne henüz yatay boyutuna gelmedi
  SW = w; SH = h;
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
const zones = { l: null, r: null };
function placeZone(side) {
  const r = rectOf(side === 'l' ? 'STICK_L' : 'STICK_R'), z = $('#z-' + side);
  const zw = Math.min(r.w * 2.3, SW * 0.45), zh = Math.min(r.h * 2.3, SH);
  const l = clamp(r.cx - zw / 2, 0, SW - zw), t = clamp(r.cy - zh / 2, 0, SH - zh);
  zones[side] = { l, t, r: l + zw, b: t + zh };
  Object.assign(z.style, { left: l + 'px', top: t + 'px', width: zw + 'px', height: zh + 'px' });
}
function overlaps(id, p) {
  const w = BASE[id][0] * U * p.s, h = BASE[id][1] * U * p.s, cx = p.x * SW, cy = p.y * SH, m = 2;
  const a = { l: cx - w / 2, t: cy - h / 2, r: cx + w / 2, b: cy + h / 2 };
  if (a.l < -1 || a.t < -1 || a.r > SW + 1 || a.b > SH + 1) return 'edge';
  for (const o of IDS) {
    if (o === id) continue;
    const b = rectOf(o);
    if (a.l < b.r + m && a.r > b.l - m && a.t < b.b + m && a.b > b.t - m) return o;
  }
  return null;
}
function saveLayout() { store.set('layout', layout); }
// Döndürme / boyut değişiminde yeniden yerleştir (iOS boyutları geç bildirir, birkaç kez dene)
function relayout() { orient(); placeAll(); for (const t of [60, 200, 450, 900]) setTimeout(() => { orient(); placeAll(); }, t); }
if ('ResizeObserver' in window) new ResizeObserver(() => placeAll()).observe(stage);
addEventListener('resize', relayout);
addEventListener('orientationchange', relayout);
if (window.visualViewport) visualViewport.addEventListener('resize', relayout);

// =====================================================================
// Analog çubuklar (sahne koordinatında)
// =====================================================================
class Stick {
  constructor(side) {
    this.side = side; this.id = side === 'l' ? 'STICK_L' : 'STICK_R';
    this.base = els[this.id]; this.knob = $('#knob-' + side);
    this.pid = null; this.ox = 0; this.oy = 0; this.R = 50;
  }
  down(pid, x, y) {
    this.pid = pid;
    const r = rectOf(this.id), z = zones[this.side];
    this.R = r.w * 0.42;
    let cx = r.cx, cy = r.cy;
    if (cfg.float && z) { const m = r.w * 0.3; cx = clamp(x, z.l + m, z.r - m); cy = clamp(y, z.t + m, z.b - m); }
    this.ox = cx; this.oy = cy;
    this.base.classList.add('live');
    this.base.style.transform = `translate(${cx - r.cx}px,${cy - r.cy}px)`;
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
      if (cfg.curve === 'soft') s = Math.pow(s, 1.7);
      const dd = Math.min(d, R);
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
function dpadBits(p) {
  const r = rectOf('DPAD');
  const dx = p.x - r.cx, dy = p.y - r.cy;
  if (Math.hypot(dx, dy) < r.w * 0.12) return [];
  const a = Math.atan2(dy, dx) * 180 / Math.PI;
  const sector = Math.round(((a + 360) % 360) / 45) % 8;
  return [['RIGHT'], ['RIGHT', 'DOWN'], ['DOWN'], ['DOWN', 'LEFT'], ['LEFT'], ['LEFT', 'UP'], ['UP'], ['UP', 'RIGHT']][sector].map((k) => BIT[k]);
}
function setBits(rec, bits) {
  for (const b of bits) if (!rec.bits.includes(b)) press(b);
  for (const b of rec.bits) if (!bits.includes(b)) release(b);
  rec.bits = bits;
}
function ctlAt(cx, cy) { // ekran koordinatı (dönüşümü tarayıcı hesaba katar)
  let el = document.elementFromPoint(cx, cy);
  while (el && el !== stage) { if (el.dataset && el.dataset.ctl) return el; el = el.parentElement; }
  return null;
}
function idAt(p) {
  let best = null, ba = Infinity;
  for (const id of IDS) { const r = rectOf(id); if (p.x >= r.l && p.x <= r.r && p.y >= r.t && p.y <= r.b && r.w * r.h < ba) { best = id; ba = r.w * r.h; } }
  return best;
}

const ptrs = new Map();
let editing = false;

pad.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  const p = toStage(e.clientX, e.clientY);
  if (editing) { editDown(e, p); return; }
  const el = ctlAt(e.clientX, e.clientY);
  if (!el) return;
  let kind = el.dataset.ctl;
  if (kind === 'btn' && el.dataset.bit === 'TOUCH' && cfg.tp === 'mouse') kind = 'tpad';
  const rec = { kind, el, bits: [] };
  if (kind === 'tpad') { if (TP.host) { TP.pts.clear(); TP.host = null; } TP.down(e.pointerId, p); el.classList.add('on'); }
  else if (kind === 'btn') setBits(rec, [BIT[el.dataset.bit]]);
  else if (kind === 'dpad') setBits(rec, dpadBits(p));
  else if (kind === 'menu') el.classList.add('on');
  else if (kind === 'stick') {
    const s = sticks[el.dataset.stick];
    if (s.pid !== null) return;
    rec.stick = s; s.down(e.pointerId, p.x, p.y);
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
  const q = evs && evs.length ? evs[evs.length - 1] : e;
  const p = toStage(q.clientX, q.clientY);
  if (rec.kind === 'stick') rec.stick.move(p.x, p.y);
  else if (rec.kind === 'tpad') TP.move(e.pointerId, p);
  else if (rec.kind === 'dpad') setBits(rec, dpadBits(p));
  else if (rec.kind === 'btn' && rec.el.dataset.slide) {
    const el = ctlAt(q.clientX, q.clientY);
    if (el && el !== rec.el && el.dataset.slide === rec.el.dataset.slide) { rec.el = el; setBits(rec, [BIT[el.dataset.bit]]); }
  }
}, { passive: false });

function end(e) {
  if (editing) { editUp(e); return; }
  const rec = ptrs.get(e.pointerId);
  if (!rec) return;
  ptrs.delete(e.pointerId);
  if (rec.kind === 'stick') rec.stick.up();
  else if (rec.kind === 'tpad') { TP.up(e.pointerId, e.type === 'pointercancel'); if (!TP.pts.size) rec.el.classList.remove('on'); }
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

// =====================================================================
// Touchpad = bilgisayar faresi: tek parmak gezdir = imleç, tek dokun = sol tık,
// iki parmak dokun = sağ tık, üç parmak dokun = orta tık, iki parmak kaydır = tekerlek
// =====================================================================
const TP = {
  pts: new Map(), t0: 0, maxPts: 0, moved: 0, px: 0, py: 0, dots: new Map(),
  host: null,                                   // null: koldaki touchpad · eleman: ayarlardaki geniş yüzey
  el() { return this.host || els.TOUCH; },
  rel(p) {
    if (this.host) { const r = this.host.getBoundingClientRect(); return [p.cx - r.left, p.cy - r.top]; }
    const r = rectOf('TOUCH'); return [p.x - r.l, p.y - r.t];
  },
  send(o) { if (link && link.ready) link.sendText(JSON.stringify(o)); },
  dot(id, p, on) {
    let d = this.dots.get(id);
    if (on && !d) { d = document.createElement('i'); d.className = 'tp-dot'; this.el().appendChild(d); this.dots.set(id, d); }
    if (!d) return;
    if (!on) { d.classList.add('off'); setTimeout(() => d.remove(), 260); this.dots.delete(id); return; }
    const [x, y] = this.rel(p);
    d.style.transform = `translate(${x}px,${y}px)`;
  },
  ripple(p, cls) {
    const [x, y] = this.rel(p), d = document.createElement('i');
    d.className = 'tp-ripple ' + (cls || ''); d.style.left = x + 'px'; d.style.top = y + 'px';
    this.el().appendChild(d); setTimeout(() => d.remove(), 520);
  },
  down(id, p) {
    if (!this.pts.size) { this.t0 = performance.now(); this.maxPts = 0; this.moved = 0; }
    this.pts.set(id, { x: p.x, y: p.y, cx: p.cx, cy: p.cy, lt: performance.now() });
    this.maxPts = Math.max(this.maxPts, this.pts.size);
    this.dot(id, p, true);
  },
  move(id, p) {
    const q = this.pts.get(id); if (!q) return;
    const dx = p.x - q.x, dy = p.y - q.y, now = performance.now();
    const dt = Math.max(1, now - q.lt);
    q.x = p.x; q.y = p.y; q.cx = p.cx; q.cy = p.cy; q.lt = now;
    this.moved += Math.hypot(dx, dy);
    this.dot(id, p, true);
    if (this.pts.size === 1) {
      const v = Math.min(Math.hypot(dx, dy) / dt, 3);          // px/ms
      const k = (cfg.dpi / 800) * (1 + v * 0.7);                 // DPI + hızlanma
      this.px += dx * k; this.py += dy * k;
      if (Math.abs(this.px) >= .5 || Math.abs(this.py) >= .5) { this.send({ t: 'm', x: +this.px.toFixed(2), y: +this.py.toFixed(2) }); this.px = this.py = 0; }
    } else if (this.pts.size === 2) {
      const n = cfg.nat ? 1 : -1;
      this.send({ t: 'ms', y: +(dy * 2.4 * n).toFixed(1), x: +(-dx * 2.4 * n).toFixed(1) });
    }
  },
  up(id, cancel) {
    const q = this.pts.get(id);
    this.pts.delete(id); this.dot(id, null, false);
    if (this.pts.size || cancel) return;
    const dur = performance.now() - this.t0;
    if (this.moved < 14 && dur < 300) {
      const b = this.maxPts >= 3 ? 'm' : this.maxPts === 2 ? 'r' : 'l';
      this.send({ t: 'mb', b, a: 'click' });
      if (q) this.ripple(q, b === 'l' ? '' : 'alt');
      if (cfg.hbtn) Hap.tap(10);
    }
  },
};

// Ayarlar → Touchpad: temaya göre giydirilmiş geniş fare yüzeyi (kol touchpad'iyle aynı hareketler ve DPI)
(() => {
  const S = $('#tp-surf');
  if (!S) return;
  const ids = new Set();
  // yüzeydeki hareket, koldaki touchpad ile aynı hızda olsun: ekran pikselini sahne birimine çevir
  const P = (e) => { const a = toStage(e.clientX, e.clientY); return { x: a.x, y: a.y, cx: e.clientX, cy: e.clientY }; };
  S.addEventListener('pointerdown', (e) => {
    if (e.target.closest('.tps-btns')) return;
    e.preventDefault();
    if (TP.host !== S) { for (const [id] of TP.pts) TP.dot(id, null, false); TP.pts.clear(); TP.host = S; }
    ids.add(e.pointerId); TP.down(e.pointerId, P(e)); S.classList.add('on');
    try { S.setPointerCapture(e.pointerId); } catch {}
  }, { passive: false });
  S.addEventListener('pointermove', (e) => {
    if (!ids.has(e.pointerId)) return;
    e.preventDefault();
    const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
    TP.move(e.pointerId, P(evs && evs.length ? evs[evs.length - 1] : e));
  }, { passive: false });
  const up = (e) => {
    if (!ids.delete(e.pointerId)) return;
    TP.up(e.pointerId, e.type === 'pointercancel');
    if (!ids.size) { S.classList.remove('on'); TP.host = null; }
  };
  S.addEventListener('pointerup', up); S.addEventListener('pointercancel', up);
  for (const t of ['touchstart', 'touchmove', 'gesturestart', 'contextmenu']) S.addEventListener(t, (e) => { if (!e.target.closest('.tps-btns')) e.preventDefault(); }, { passive: false });
  for (const b of S.querySelectorAll('[data-mb]')) b.addEventListener('click', () => { TP.send({ t: 'mb', b: b.dataset.mb, a: 'click' }); if (cfg.hbtn) Hap.tap(10); });
})();
function tpsStatus() { const st = $('#tps-st'); if (st) st.textContent = link && link.ready ? 'Hazır · DPI ' + cfg.dpi : 'Bilgisayara bağlanınca çalışır'; }

// =====================================================================
// Tema paketi: gerçek logolar / görseller bilgisayardan gelir, telefonda (IndexedDB) saklanır
// =====================================================================
const IDB = {
  db: null,
  open() {
    return (this.db ||= new Promise((res, rej) => {
      const r = indexedDB.open('tactpad', 2);
      r.onupgradeneeded = () => { for (const n of ['pack', 'themes']) if (!r.result.objectStoreNames.contains(n)) r.result.createObjectStore(n); };
      r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
    }));
  },
  async put(k, v, st = 'pack') { const db = await this.open(); await new Promise((res, rej) => { const tx = db.transaction(st, 'readwrite'); tx.objectStore(st).put(v, k); tx.oncomplete = res; tx.onerror = () => rej(tx.error || new Error('Telefon hafızasına yazılamadı')); tx.onabort = () => rej(tx.error || new Error('Telefon hafızasına yazılamadı')); }); },
  async get(k, st = 'pack') { try { const db = await this.open(); return await new Promise((res) => { const rq = db.transaction(st).objectStore(st).get(k); rq.onsuccess = () => res(rq.result); rq.onerror = () => res(undefined); }); } catch { return undefined; } },
  async del(k, st = 'pack') { try { const db = await this.open(); await new Promise((res) => { const tx = db.transaction(st, 'readwrite'); tx.objectStore(st).delete(k); tx.oncomplete = res; tx.onerror = res; }); } catch {} },
  async all(st = 'pack') {
    try {
      const db = await this.open();
      return await new Promise((res) => { const out = {}; const rq = db.transaction(st).objectStore(st).openCursor(); rq.onsuccess = () => { const c = rq.result; if (c) { out[c.key] = c.value; c.continue(); } else res(out); }; rq.onerror = () => res(out); });
    } catch { return {}; }
  },
};
const PK = {
  parts: {}, got: 0,
  apply(k, blob) {
    const url = URL.createObjectURL(blob);
    document.documentElement.style.setProperty('--pk-' + k, `url("${url}")`);
    document.body.classList.add('has-pack', 'pk-' + k);
    applyWord();
  },
  async boot() { const all = await IDB.all(); for (const k in all) { const v = all[k]; this.apply(k, v instanceof Blob ? v : new Blob([v.b], { type: v.t })); } },
  recv(m) {
    (this.parts[m.k] ||= [])[m.i] = m.d;
    if (this.parts[m.k].filter((x) => x !== undefined).length === m.n) {
      const bin = atob(this.parts[m.k].join('')); const u8 = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      const blob = new Blob([u8], { type: m.m });
      delete this.parts[m.k]; this.got++;
      IDB.put(m.k, { t: m.m, b: u8.buffer }).catch(() => {}); this.apply(m.k, blob);
    }
  },
  // Bilgisayardaki paketle karşılaştır, yalnızca eksik/değişen görselleri iste
  sync(items) {
    const have = store.get('packh', {}), need = TS.packKeys();
    const keys = Object.keys(items).filter((k) => need.has(k) && have[k] !== items[k]);
    if (keys.length && link && link.ready) link.sendText(JSON.stringify({ t: 'packreq', keys }));
  },
  // Tema kurulurken: gereken logoları iste ve gelene kadar bekle
  request(keys, timeout = 25000) {
    return new Promise((res, rej) => {
      if (!(link && link.ready)) return rej(new Error('Bu temanın logoları bilgisayardaki TactPad uygulamasından gelir. Önce bilgisayara bağlanın.'));
      link.sendText(JSON.stringify({ t: 'packreq', keys }));
      const t0 = performance.now();
      const iv = setInterval(() => {
        if (keys.every((k) => document.body.classList.contains('pk-' + k))) { clearInterval(iv); res(); }
        else if (performance.now() - t0 > timeout) { clearInterval(iv); rej(new Error('Logolar bilgisayardan alınamadı. Paneldeki "Tema paketi" hazır mı?')); }
      }, 150);
    });
  },
  done(v, items) {
    if (items) store.set('packh', Object.assign(store.get('packh', {}), items));
    store.set('packv', v);
    if (this.got) toastMsg(`Tema paketi güncellendi (${this.got} görsel)`);
    this.got = 0;
  },
};
PK.boot();

// =====================================================================
// Tema mağazası: TactPad Original gömülü gelir; diğer temalar tek tek indirilir.
// Stil + dokular siteden, gerçek logolar bilgisayardan gelir; hepsi inmeden tema uygulanmaz.
// =====================================================================
const TS = {
  index: null, inst: store.get('thinst', {}), busy: {}, urls: {},
  packKeys() { const s = new Set(); for (const id in this.inst) for (const k of (this.inst[id].pack || [])) s.add(k); return s; },
  installed(id) { return id === 'tactpad' || !!this.inst[id]; },
  async loadIndex() {
    if (this.index) return this.index;
    try { this.index = await (await fetch('themes/index.json', { cache: 'no-cache' })).json(); } catch { this.index = null; }
    return this.index || {};
  },
  mount(id, rec) {
    for (const u of this.urls[id] || []) URL.revokeObjectURL(u);
    const map = {}; this.urls[id] = [];
    for (const f in rec.files) { const v = rec.files[f]; const u = URL.createObjectURL(v instanceof Blob ? v : new Blob([v.b], { type: v.t })); map[f] = u; this.urls[id].push(u); }
    let el = document.getElementById('th-' + id);
    if (!el) { el = document.createElement('style'); el.id = 'th-' + id; document.head.appendChild(el); }
    el.textContent = rec.css.replace(/@T\/([\w.-]+)/g, (m, f) => map[f] || '');
    MOUNTED.add(id);
  },
  async boot() {
    const all = await IDB.all('themes');
    for (const id in all) if (this.inst[id]) this.mount(id, all[id]);
    for (const id of Object.keys(this.inst)) if (!all[id]) delete this.inst[id];
    store.set('thinst', this.inst);
    if (!MOUNTED.has(cfg.theme)) setCfg('theme', 'tactpad');
    applyTheme();
    // liste gelince: direksiyonun logo yuvası değerleri uygulanır, eski paketler sessizce güncellenir
    this.loadIndex().then(() => { if (window.TPW) window.TPW.refresh(); this.autoUpdate(); });
  },
  anchor(id) { return this.index && this.index[id] && this.index[id].w || null; },
  async autoUpdate() {
    const idx = this.index || {};
    for (const id of Object.keys(this.inst)) {
      const e = idx[id];
      if (!e || e.v === this.inst[id].v || this.busy[id] !== undefined) continue;
      if ((e.pack || []).some((k) => !document.body.classList.contains('pk-' + k))) continue;   // logolar bilgisayardan; bağlanınca
      try { this.busy[id] = 0; await this.install(id, () => {}); } catch {} finally { delete this.busy[id]; }
    }
    applyTheme(); if (window.TPW) window.TPW.refresh();
  },
  async install(id, onp) {
    const idx = await this.loadIndex(), e = idx[id];
    if (!e) throw new Error('Tema listesi alınamadı. İnternet bağlantınızı kontrol edin.');
    const missing = (e.pack || []).filter((k) => !document.body.classList.contains('pk-' + k));
    if (missing.length && !(link && link.ready)) throw new Error('Bu temanın logoları bilgisayardaki TactPad uygulamasından gelir. Önce bilgisayara bağlanın.');
    const steps = 1 + e.files.length + (missing.length ? 2 : 0); let done = 0;
    const tick = () => onp(Math.min(1, ++done / steps));
    const get = async (u, type) => { const r = await fetch(u, { cache: 'no-cache' }); if (!r.ok) throw new Error('İndirme hatası (' + r.status + ')'); return type === 'text' ? r.text() : r.blob(); };
    const css = await get(`themes/${e.css}?v=${e.v}`, 'text'); tick();
    const files = {};
    await Promise.all(e.files.map(async (f) => { const bl = await get(`themes/${id}/${f}`, 'blob'); files[f] = { t: (bl.type && bl.type !== 'application/octet-stream') ? bl.type : (/\.webp$/.test(f) ? 'image/webp' : /\.png$/.test(f) ? 'image/png' : 'image/svg+xml'), b: await bl.arrayBuffer() }; tick(); }));
    if (missing.length) { tick(); await PK.request(missing); tick(); }
    const rec = { css, files, v: e.v };
    await IDB.put(id, rec, 'themes');
    this.inst[id] = { v: e.v, pack: e.pack || [] }; store.set('thinst', this.inst);
    this.mount(id, rec);
  },
  async remove(id) {
    await IDB.del(id, 'themes'); delete this.inst[id]; store.set('thinst', this.inst);
    MOUNTED.delete(id); const el = document.getElementById('th-' + id); if (el) el.remove();
    for (const u of this.urls[id] || []) URL.revokeObjectURL(u); delete this.urls[id];
    if (cfg.theme === id) { setCfg('theme', 'tactpad'); applyTheme(); }
  },
};
TS.boot();

// =====================================================================
// Canlı vektör efektleri: Hulk gama damarları, Thor şimşekleri (her seferinde yeni desen)
// =====================================================================
const FX = window.FX = {
  timer: null, svg: null, flash: null, theme: '',
  ensure() {
    const deco = document.getElementById('deco'); if (!deco) return false;
    if (!this.svg) {
      this.svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); this.svg.id = 'fxsvg';
      this.svg.innerHTML = '<defs><filter id="fxg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs><g id="fxg1"></g>';
      this.flash = document.createElement('i'); this.flash.id = 'fxflash';
      deco.appendChild(this.flash); deco.appendChild(this.svg);
    }
    return true;
  },
  stop() { clearTimeout(this.timer); this.timer = null; if (this.svg) this.svg.querySelector('#fxg1').innerHTML = ''; document.body.classList.remove('fx-on'); },
  start(theme) {
    this.stop(); this.theme = theme;
    if (!cfg.anim || (theme !== 'hulk' && theme !== 'thor') || !this.ensure()) return;
    document.body.classList.add('fx-on');
    const loop = () => { if (this.theme !== theme || land.hidden) return; theme === 'hulk' ? this.veins() : this.bolt(); this.timer = setTimeout(loop, theme === 'hulk' ? 2600 + Math.random() * 1400 : 1500 + Math.random() * 2600); };
    this.timer = setTimeout(loop, 500);
  },
  size() { const r = document.getElementById('pad').getBoundingClientRect(); const w = ROT ? r.height : r.width, h = ROT ? r.width : r.height; this.svg.setAttribute('viewBox', `0 0 ${w} ${h}`); return [w, h]; },
  draw(d, stroke, width, delay, dur, glow) {
    const g = this.svg.querySelector('#fxg1'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    p.setAttribute('d', d); p.setAttribute('stroke', stroke); p.setAttribute('stroke-width', width); if (glow) p.setAttribute('filter', 'url(#fxg)');
    g.appendChild(p);
    const L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
    p.animate([{ strokeDashoffset: L }, { strokeDashoffset: 0 }], { duration: dur, delay, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'forwards' });
    p.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 900, delay: delay + dur + 350, fill: 'forwards' }).onfinish = () => p.remove();
  },
  jag(x, y, ang, len, steps, spread) {
    let d = `M${x.toFixed(1)} ${y.toFixed(1)}`; const pts = [[x, y]];
    for (let i = 0; i < steps; i++) { ang += (Math.random() - .5) * spread; x += Math.cos(ang) * len * (.6 + Math.random() * .8); y += Math.sin(ang) * len * (.6 + Math.random() * .8); d += `L${x.toFixed(1)} ${y.toFixed(1)}`; pts.push([x, y]); }
    return [d, pts, ang];
  },
  veins() { // tek bir noktadan doğup dallanarak uçlara çarpan gama damarları
    const [w, h] = this.size();
    const ox = w * (.3 + Math.random() * .4), oy = h * (.55 + Math.random() * .35);
    const grow = (x, y, ang, depth, delay) => {
      const [d, pts, a2] = this.jag(x, y, ang, h * (.07 - depth * .012), 6 - depth, .9);
      this.draw(d, depth ? '#9dff4a' : '#c6ff7a', 3.2 - depth * .8, delay, 380, true);
      if (depth < 2) for (let k = 0; k < 2 + (Math.random() < .5); k++) { const q = pts[2 + Math.floor(Math.random() * (pts.length - 2))]; grow(q[0], q[1], a2 + (Math.random() - .5) * 1.8, depth + 1, delay + 180 + k * 60); }
    };
    for (let i = 0; i < 6; i++) grow(ox, oy, (i / 6) * Math.PI * 2 + Math.random() * .5, 0, i * 40);
  },
  bolt() { // yukarıdan inen, her seferinde farklı şimşek
    const [w, h] = this.size();
    const x0 = w * (.1 + Math.random() * .8), ang = Math.PI / 2 + (Math.random() - .5) * .6;
    const [d, pts] = this.jag(x0, -10, ang, h * .09, 10, .9);
    this.draw(d, '#a8d6ff', 9, 0, 140, true); this.draw(d, '#f4fbff', 2.4, 0, 140, false);
    for (let k = 0; k < 2; k++) { const q = pts[3 + Math.floor(Math.random() * 5)]; const [bd] = this.jag(q[0], q[1], ang + (Math.random() < .5 ? -1 : 1) * (.5 + Math.random() * .5), h * .06, 4, .8); this.draw(bd, '#cfe8ff', 1.6, 90, 120, true); }
    this.flash.animate([{ opacity: 0 }, { opacity: 1, offset: .1 }, { opacity: .2, offset: .3 }, { opacity: .8, offset: .45 }, { opacity: 0 }], { duration: 650 });
    const em = document.querySelector('#deco .em'); if (em) em.animate([{ opacity: .55 }, { opacity: getComputedStyle(em).opacity }], { duration: 700 });
  },
};

function releaseAll() {
  if (MODE === 'wheel' && window.TPW) window.TPW.release();
  for (const [, rec] of ptrs) { if (rec.kind === 'stick') rec.stick.up(); else if (rec.bits) setBits(rec, []); }
  ptrs.clear(); counts.fill(0);
  for (const [id] of TP.pts) TP.dot(id, null, false); TP.pts.clear();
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
function editDown(e, p) {
  const id = idAt(p);
  select(id);
  if (!id) return;
  const r = rectOf(id);
  drag = { pid: e.pointerId, id, dx: r.cx - p.x, dy: r.cy - p.y };
  try { pad.setPointerCapture(e.pointerId); } catch {}
}
function editMove(e) {
  if (!drag || drag.pid !== e.pointerId) return;
  e.preventDefault();
  const id = drag.id, p = toStage(e.clientX, e.clientY), cur = L(id), r = rectOf(id);
  let nx = clamp(p.x + drag.dx, r.w / 2, SW - r.w / 2) / SW, ny = clamp(p.y + drag.dy, r.h / 2, SH - r.h / 2) / SH;
  // Çakışırsa tek eksende kaydırmayı dene (öğe diğerinin kenarı boyunca kayar)
  for (const c of [{ x: nx, y: ny }, { x: nx, y: cur.y }, { x: cur.x, y: ny }]) {
    const q = { ...cur, ...c };
    if (!overlaps(id, q)) { layout[id] = q; place(id); return; }
  }
}
function editUp(e) { if (drag && drag.pid === e.pointerId) { drag = null; saveLayout(); if (sel) eb.bar.classList.toggle('low', L(sel).y < 0.5); } }
eb.size.addEventListener('input', () => {
  if (!sel) return;
  const cur = L(sel), s = eb.size.value / 100, p = { ...cur, s };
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

// ---------------- Düzen slotları (3 adet) ----------------
function getSlots() { const s = store.get('slots', null); return Array.isArray(s) && s.length === 3 ? s : [null, null, null]; }
function renderSlots() {
  const slots = getSlots(), box = $('#slots');
  box.innerHTML = slots.map((s, i) => {
    const mini = s ? IDS.map((id) => {
      const d = DEF[id], v = s.layout[id] || { x: d[0], y: d[1], s: 1 };
      const w = BASE[id][0] * v.s / 2.05, h = BASE[id][1] * v.s;
      return `<i style="left:${(v.x * 100 - w / 2).toFixed(1)}%;top:${(v.y * 100 - h / 2).toFixed(1)}%;width:${w.toFixed(1)}%;height:${h.toFixed(1)}%;${/STICK|FACE|HOME|LS|RS/.test(id) ? 'border-radius:50%' : ''}"></i>`;
    }).join('') : '';
    const when = s ? new Date(s.t).toLocaleString('tr-TR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'Boş';
    return `<div class="slot ${s ? 'full' : ''}"><div class="sn"><i>${i + 1}</i><div><b>Düzen ${i + 1}</b><small>${when}</small></div></div>
      <div class="mini">${mini}</div>
      <div class="sb"><button class="btn-ghost" data-save="${i}">Kaydet</button>${s ? `<button class="btn-primary" data-load="${i}">Kullan</button>` : ''}</div></div>`;
  }).join('');
}
$('#slots').addEventListener('click', (e) => {
  const sv = e.target.closest('[data-save]'), ld = e.target.closest('[data-load]');
  const slots = getSlots();
  if (sv) {
    const i = +sv.dataset.save;
    if (slots[i] && !confirm(`Düzen ${i + 1} üzerine kaydedilsin mi?`)) return;
    slots[i] = { layout: JSON.parse(JSON.stringify(layout)), t: Date.now() };
    store.set('slots', slots); renderSlots(); Hap.tap();
  } else if (ld) {
    const s = slots[+ld.dataset.load]; if (!s) return;
    layout = JSON.parse(JSON.stringify(s.layout)); layout._v = LAYOUT_VER; saveLayout(); placeAll(); Hap.tap();
    toastMsg(`Düzen ${+ld.dataset.load + 1} yüklendi`); closeSettings();
  }
});

// =====================================================================
// Bağlantı katmanı
// =====================================================================
let link = null, rttAvg = null, lastErr = '', padKind = '';
const menu = $('#menu'), toast = $('#toast');
let toastT = null;
function toastMsg(t, ms = 1600) { toast.textContent = t; toast.hidden = false; toast.classList.add('info'); clearTimeout(toastT); toastT = setTimeout(() => { toast.classList.remove('info'); toast.hidden = !lastErr || (link && link.ready); if (!toast.hidden) toast.textContent = lastErr; }, ms); }
function setStatus(kind, text, detail) {
  menu.classList.toggle('ok', kind === 'ok'); menu.classList.toggle('bad', kind === 'bad');
  $('#status-txt').textContent = text;
  if (kind === 'bad' && detail) lastErr = detail;
  if (kind === 'ok') lastErr = '';
  if (!toast.classList.contains('info')) { toast.hidden = kind === 'ok' || !lastErr || editing; if (!toast.hidden) toast.textContent = lastErr; }
  refreshSettings(); homeStatus();
  if (window.TPW) window.TPW.status(kind, text);
}

function onCtl(msg) {
  let m; try { m = JSON.parse(msg); } catch { return; }
  if (m.t === 'pack') return PK.recv(m);
  if (m.t === 'modeok') { if (window.TPW) window.TPW.onMode(m); return; }
  if (m.t === 'tel') { if (window.TPW && MODE === 'wheel') window.TPW.onTel(m); return; }
  if (m.t === 'game') { onGameDetected(m); if (window.TPW) window.TPW.onGame(m); return; }
  if (m.t === 'packdone') return PK.done(m.v, m.items);
  if ((m.t === 'welcome' || m.t === 'packinfo') && m.items) PK.sync(m.items);
  if (m.t === 'welcome' && m.v && m.v !== VERSION && verNum(m.v) < verNum(VERSION)) setTimeout(() => toastMsg('Bilgisayardaki TactPad eski (v' + m.v + '). PC\'de guncelle.bat çalıştırın.', 6000), 1500);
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
    setStatus('ok', (rttAvg < 9.95 ? rttAvg.toFixed(1) : Math.round(rttAvg)) + ' ms');
    menu.classList.toggle('mid', rttAvg >= 12 && rttAvg < 25); menu.classList.toggle('hi', rttAvg >= 25);
    $('#s-rtt').textContent = rtt.toFixed(1) + ' ms · ort. ' + rttAvg.toFixed(1) + ' ms';
  }
}
const pingBuf = new ArrayBuffer(12), pingV = new DataView(pingBuf);
let pingId = 0;
setInterval(() => {
  if (!link || !link.ready) return;
  pingV.setUint8(0, 2); pingV.setUint8(1, 0); pingV.setUint16(2, (pingId = (pingId + 1) & 0xffff), true);
  pingV.setFloat64(4, performance.now(), true);
  link.send(pingBuf);
}, 500);
setInterval(() => { if (link && link.ready && rttAvg !== null) link.sendText(JSON.stringify({ t: 'rtt', v: Math.round(rttAvg * 10) / 10, hz: +cfg.hz })); }, 1000);

function verNum(v) { return String(v).split('.').reduce((a, x) => a * 1000 + (parseInt(x, 10) || 0), 0); }
function hello() { return JSON.stringify({ t: 'hello', id: clientId, name: devName, code, v: VERSION }); }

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

class RtcLink {
  constructor(cb) {
    this.kind = 'rtc'; this.cb = cb; this.ready = false; this.dead = false; this.stage = 'sig';
    this.peer = 'pcr-' + rnd(10); this.target = 'pcremote-' + code.toLowerCase();
    this.timer = setTimeout(() => this.fail({
      sig: 'Eşleşme sunucusuna ulaşılamadı. Telefonun internet bağlantısını kontrol edin.',
      offer: 'Bilgisayar cevap vermedi. Bilgisayarda TactPad açık mı, paneldeki kod ' + code + ' mi?',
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
        if (m.payload.lan) { lanFallback = m.payload.lan; store.set('lanurl', lanFallback); }
        this.stage = 'ice'; setStatus('wait', 'Kuruluyor…');
        await this.pc.setRemoteDescription({ type: 'answer', sdp: m.payload.sdp });
      }
      else if (m.type === 'EXPIRE') this.fail('Bilgisayar çevrimdışı. Bilgisayarda TactPad açık mı, paneldeki kod ' + code + ' mi?');
      else if (m.type === 'ERROR' || m.type === 'ID-TAKEN' || m.type === 'INVALID-KEY') this.fail('Eşleşme hatası: ' + ((m.payload && m.payload.msg) || m.type));
    } catch (err) { this.fail('WebRTC hatası: ' + err.message); }
  }
  async offer() {
    this.stage = 'offer'; setStatus('wait', 'PC aranıyor…');
    const pc = this.pc = new RTCPeerConnection({ iceServers: ICE });
    const dc = this.dc = pc.createDataChannel('pad', { ordered: false, maxRetransmits: 0 });
    const ctl = this.ctl = pc.createDataChannel('ctl', { ordered: true });
    dc.binaryType = 'arraybuffer';
    dc.onmessage = (e) => { if (typeof e.data !== 'string') onBin(e.data); };
    ctl.onmessage = (e) => onCtl(e.data);
    let opened = 0;
    const op = () => { if (++opened === 2) { clearTimeout(this.timer); ctl.send(hello()); this.ready = true; this.cb.open(); try { this.sigWs.close(); } catch {} } };
    dc.onopen = op; ctl.onopen = op;
    dc.onclose = () => this.fail('Bağlantı koptu');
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
      const t = setTimeout(res, 2200);
      pc.addEventListener('icegatheringstatechange', () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); res(); } });
    });
    this.signal('OFFER', { sdp: pc.localDescription.sdp, id: clientId, name: devName, v: VERSION });
  }
  send(b) { if (this.dc && this.dc.readyState === 'open') { try { this.dc.send(b); } catch {} } }
  sendText(t) { if (this.ctl && this.ctl.readyState === 'open') { try { this.ctl.send(t); } catch {} } }
  fail(why) {
    if (this.dead) return;
    if (this.stage === 'ice' && !this.ready) showLanFallback();
    this.dead = true; this.ready = false;
    clearTimeout(this.timer); clearTimeout(this.dt); clearInterval(this.hb);
    try { this.sigWs && this.sigWs.close(); } catch {}
    try { this.pc && this.pc.close(); } catch {}
    this.cb.close(why, this.manual);
  }
  close(manual) { this.manual = manual; if (this.ready) this.sendText('{"t":"bye"}'); this.fail('Kapatıldı'); }
}

// İnternet yolu kurulamadıysa: bilgisayarın Wi-Fi adresine tek dokunuşla geç (aynı ağdaysanız en düşük gecikme)
function showLanFallback() {
  if (!lanFallback || LAN) return;
  let el = document.getElementById('lan-fb');
  if (!el) {
    el = document.createElement('a'); el.id = 'lan-fb';
    el.innerHTML = '<b>İnternetten bağlanılamadı</b><span>Aynı Wi-Fi ağındaysanız buradan bağlanın ›</span>';
    document.body.appendChild(el);
  }
  el.href = lanFallback; el.hidden = false;
}
try { lanFallback = store.get('lanurl', ''); } catch {}
let retry = 0, retryT = null;
function connect() {
  clearTimeout(retryT);
  if (link) { const l = link; link = null; l.close(true); }
  if (!LAN && !code) return toSetup();
  setStatus('wait', 'Bağlanıyor…');
  rttAvg = null;
  const cb = {
    open: () => { retry = 0; setStatus('ok', 'Bağlandı'); sendMode(); flush(); const f = document.getElementById('lan-fb'); if (f) f.hidden = true; },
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
  $('#a2hs').hidden = !!standalone || !IOS;
}
function setMode(m) {
  if (MODE !== m) { releaseAll(); if (window.TPW) window.TPW.release(); }
  MODE = m; store.set('lastMode', m); applyTheme();
  document.body.classList.toggle('mode-wheel', m === 'wheel');
  $('#st-close span').textContent = m === 'wheel' ? 'Direksiyona dön' : 'Kola dön';
  sendMode();
}
// Görünüm tanısı: tarayıcının stil dosyasından gerçekten yüklediği kuralları kaynakla karşılaştırır.
// (Bazı iPhone Safari sürümlerinde dosyanın bir bölümü uygulanmıyordu; hangi satırlar olduğunu bulur.)
let DIAG = null, DIAG_HEAL = '';
async function cssDiag() {
  try {
    const norm = (t) => t.replace(/["']/g, '').replace(/\s+/g, '').toLowerCase();
    const have = new Set();
    const walk = (rules) => { for (const r of rules) { if (r.selectorText) r.selectorText.split(',').forEach((x) => have.add(norm(x))); if (r.cssRules) walk(r.cssRules); } };
    const files = [...document.styleSheets].filter((x) => x.href && /\/style2?\.css/.test(x.href));
    if (!files.length) return (DIAG = 'stil dosyası bulunamadı');
    for (const sh of files) walk(sh.cssRules);
    const parts = [], heals = [];
    let total = 0;
    for (const sh of files) {
      const name = sh.href.split('/').pop().split('?')[0];
      const txt = await (await fetch(sh.href, { cache: 'no-store' })).text();
      if (localStorage.getItem('pcr.diagtest') && name === 'style2.css') { const i = [...sh.cssRules].findIndex((r) => r.selectorText === '.brow'); for (let k = 0; k < 60 && i >= 0; k++) sh.deleteRule(i); have.clear(); for (const f of files) walk(f.cssRules); }   // test: hatayı taklit et
      // kaynaktaki en üst düzey kuralların seçicileri ve satırları
      const src = txt.replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, ' '));
      let depth = 0, start = 0, line = 1, sline = 1; const miss = [];
      for (let i = 0; i < src.length; i++) {
        const ch = src[i];
        if (ch === '\n') line++;
        if (ch === '{') {
          if (depth === 0) { const pre = src.slice(start, i).trim(); if (pre && pre[0] !== '@' && !/^(from|to|\d)/.test(pre) && !pre.split(',').some((x) => have.has(norm(x)))) miss.push(sline); }
          depth++;
        } else if (ch === '}') { depth--; if (depth === 0) { start = i + 1; sline = line; } }
        else if (depth === 0 && !src.slice(start, i).trim()) sline = line;
      }
      total += sh.cssRules.length;
      if (!miss.length) continue;
      const rng = []; for (const n of miss) { const l = rng[rng.length - 1]; if (l && n - l[1] <= 6) l[1] = n; else rng.push([n, n]); }
      parts.push(`${name}: ${miss.length} kural uygulanmadı (satır ${rng.map((r) => r[0] === r[1] ? r[0] : r[0] + '–' + r[1]).join(', ')})`);
      // Otomatik onarım: ilk eksik kuraldan dosya sonuna kadar olan bölüm ayrı bir stil olarak hemen ardından yeniden yüklenir (sıra korunur)
      const id = 'css-heal-' + name.replace('.', '-');
      if (!document.getElementById(id)) {
        const lines = txt.split('\n'); const st = document.createElement('style'); st.id = id;
        st.textContent = lines.slice(miss[0] - 1).join('\n');
        sh.ownerNode.parentNode.insertBefore(st, sh.ownerNode.nextSibling);
        walk(st.sheet ? st.sheet.cssRules : []);
        const still = miss.filter((n) => !(lines[n - 1] || '').split('{')[0].split(',').some((x) => have.has(norm(x))));
        heals.push(still.length ? `onarım: ${still.length} kural hâlâ eksik` : 'otomatik onarıldı ✓');
      }
    }
    const ua = navigator.userAgent, ios = (ua.match(/Version\/(\d+(?:\.\d+)?)/) || [])[1] || (ua.match(/OS (\d+)_(\d+)/) || []).slice(1).join('.');   // Safari sürümü = iOS sürümü (UA'daki OS 18_7 sabitlenmiş olabilir)
    DIAG = (parts.length ? parts.join(' · ') + (heals.length ? ' · ' + heals.join(' · ') : '') : 'Tüm stil kuralları yüklü ✓') + ` · ${total} kural · iOS ${ios || '?'} · v${VERSION}`;
    DIAG += ' || ' + cssWho();
  } catch (e) { DIAG = 'tanı hatası: ' + (e && e.message); }
  const el = document.getElementById('s-diag');
  if (el) { const short = DIAG.split(' || ')[0]; el.textContent = short + ' · ayrıntı için dokunun'; el.onclick = () => { el.textContent = el.textContent.startsWith(short + ' · ayrıntı') ? DIAG : short + ' · ayrıntı için dokunun'; }; }
  sendDiag();
}
// Bir öğenin bir özelliğini hangi stil kuralının verdiğini bulur (son eşleşen kural + kaynağı)
function cssWho() {
  const out = [];
  const sheets = [...document.styleSheets];
  out.push('sayfalar: ' + sheets.map((x) => (x.href ? x.href.split('/').pop().split('?')[0] : (x.ownerNode && x.ownerNode.id) || 'style') + ':' + (() => { try { return x.cssRules.length; } catch { return '?'; } })()).join(' '));
  const probe = (el, prop, tag) => {
    if (!el) { out.push(tag + ': öğe yok'); return; }
    const hits = [];
    for (const sh of sheets) {
      let rules; try { rules = sh.cssRules; } catch { continue; }
      const src = sh.href ? sh.href.split('/').pop().split('?')[0] : (sh.ownerNode && sh.ownerNode.id) || 'style';
      const walk = (rs) => { for (const r of rs) { if (r.cssRules && !r.selectorText) { walk(r.cssRules); continue; } if (!r.selectorText || !r.style) continue; const v = r.style.getPropertyValue(prop); if (!v) continue; try { if (el.matches(r.selectorText)) hits.push(src + ' «' + r.selectorText.slice(0, 50) + '»=' + v.slice(0, 30)); } catch {} } };
      walk(rules);
    }
    out.push(`${tag} ${prop}=${getComputedStyle(el).getPropertyValue(prop).slice(0, 40)} ← ${hits.slice(-2).join(' | ') || 'kural yok'}`);
  };
  const b = document.querySelector('.wh-act[data-a=indL]');
  probe(b && b.querySelector('.act-l'), 'transform', 'etiket');
  probe(b && b.querySelector('.act-l'), 'top', 'etiket');
  probe(b, 'background-image', 'tuş');
  probe(b && b.querySelector('.sw-led'), 'width', 'ışık');
  probe(document.querySelector('.wh-wheelbox .wh-logo'), 'width', 'logo');
  return out.join(' || ');
}
function sendDiag() { if (DIAG && link && link.ready) link.sendText(JSON.stringify({ t: 'diag', v: DIAG, ua: navigator.userAgent.slice(0, 160) })); }
setTimeout(cssDiag, 2500);
function sendMode() { if (link && link.ready) { link.sendText(JSON.stringify({ t: 'mode', m: MODE })); sendLook(); sendDiag(); } }
// PC paneli telefonun hangi direksiyonu/temayı kullandığını gösterir
function sendLook() { if (link && link.ready) link.sendText(JSON.stringify({ t: 'look', wt: cfg.wtheme || 'tactpad', th: cfg.theme || 'tactpad' })); }
function toPad() {
  setMode('pad');
  show('pad'); applyStyle(); setTimeout(() => FX.start(document.body.dataset.th), 300);
  relayout();
  if (!link) connect();
  wake();
}
function toWheel() {
  setMode('wheel');
  show('pad'); applyStyle(); setTimeout(() => FX.start(document.body.dataset.th), 300);
  if (window.TPW) window.TPW.enter();
  if (!link) connect();
  wake();
}
// Ana menü: kol, direksiyon, klavye, touchpad (şimdilik yalnızca kol)
function toHome() {
  releaseAll(); closeSettings(); FX.stop();
  show('home');
  $('#hm-ver').textContent = VERSION;
  $('#hm-code-t').textContent = code || (LAN ? 'Wi-Fi' : '—');
  const lm = store.get('lastMode', '');
  $('#m-pad').classList.toggle('last', lm === 'pad'); $('#m-wheel').classList.toggle('last', lm === 'wheel');
  homeStatus();
  if (!link && (LAN || code)) connect();
}
// Oyun algılandı: ana menüde tek dokunuşla doğru moda geç
let detected = null;
function onGameDetected(m) {
  detected = m.id ? m : null;
  const bn = $('#hm-game');
  if (!bn) return;
  bn.hidden = !detected;
  if (!detected) return;
  bn.querySelector('b').textContent = detected.name;
  bn.querySelector('small').textContent = detected.mode === 'wheel' ? 'Direksiyon seti hazır · dokun ve sür' : 'Gamepad hazır · dokun ve oyna';
  bn.dataset.mode = detected.mode;
  if (!$('#home').hidden) toastMsg(detected.name + ' algılandı', 1800);
}
function homeStatus() {
  const b = $('#hm-conn'); if (!b) return;
  const ready = link && link.ready;
  b.classList.toggle('ok', !!ready); b.classList.toggle('bad', !ready && !!lastErr);
  $('#hm-conn-t').textContent = ready ? 'Bilgisayara bağlı' : (link ? 'Bağlanıyor…' : 'Bağlı değil');
}
$('#m-pad').addEventListener('click', () => { if (cfg.hbtn) Hap.tap(12); toPad(); });
$('#m-wheel').addEventListener('click', () => {
  if (cfg.hbtn) Hap.tap(12);
  toWheel();
});
for (const c of document.querySelectorAll('.hm-card.soon')) c.addEventListener('click', () => { c.classList.remove('nudge'); void c.offsetWidth; c.classList.add('nudge'); });
$('#hm-code').addEventListener('click', () => toSetup());
$('#hm-game').addEventListener('click', () => { if (!detected) return; if (detected.mode === 'wheel') $('#m-wheel').click(); else $('#m-pad').click(); });
$('#hm-conn').addEventListener('click', () => { if (!(link && link.ready)) connect(); homeStatus(); });
$('#code-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const c = normCode($('#code-input').value);
  if (c.length !== 6) { $('#setup-err').textContent = 'Kod 6 karakter olmalı'; return; }
  code = c; store.set('code', c); $('#code-input').blur();
  if (link) { const l = link; link = null; l.close(true); }
  toHome();
});
$('#code-input').addEventListener('input', (e) => { e.target.value = normCode(e.target.value); });

const settings = $('#settings');
function openSettings(tab) {
  if (tab === 'theme') { themeSec = null; $('#th-secs').hidden = false; $('#th-head').hidden = true; $('#themes').hidden = true; }
  releaseAll(); if (window.TPW) window.TPW.release();
  if (settings.hidden && UIS) UIS.play('open');
  settings.hidden = false;
  const cur = $('.st-nav [data-tab].on');
  if (!tab && cur && cur.classList.contains(MODE === 'wheel' ? 'ponly' : 'wonly')) tab = MODE === 'wheel' ? 'wsteer' : 'conn';
  if (tab) showTab(tab);
  renderThemes(); renderSlots(); refreshSettings(); if (window.TPW) window.TPW.refresh();
}
function closeSettings() { if (!settings.hidden && UIS) UIS.play('close'); settings.hidden = true; }
// =====================================================================
// Ayar sesleri: Web Audio ile sentezlenir (dosya yok, gecikmesiz). Her öğe türünün kendi sesi var.
//   menü (kenar çubuğu) · düğme · anahtar aç / kapa · seçim (segment, kart) · kaydırıcı · kapanış
// Hepsi kısa, yumuşak, hafif yankılı; sert "bip" yok. Ses seviyesi: Performans → Ses seviyesi.
// =====================================================================
var UIS = {
  ctx: null, out: null, wet: null, lastTick: 0,
  on() { return store.get('uisfx', true); },
  ensure() {
    try {
      if (navigator.audioSession) navigator.audioSession.type = 'playback';
      if (!this.ctx) {
        const c = this.ctx = new (window.AudioContext || window.webkitAudioContext)();
        // ana çıkış: hafif sıkıştırıcı (tepe sesleri yumuşatır) + kısa oda yankısı
        const comp = c.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3; comp.attack.value = .002; comp.release.value = .12;
        comp.connect(c.destination);
        this.out = c.createGain(); this.out.connect(comp);
        const len = Math.floor(c.sampleRate * .45), ir = c.createBuffer(2, len, c.sampleRate);
        for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.2) * .5; }
        const conv = c.createConvolver(); conv.buffer = ir;
        const damp = c.createBiquadFilter(); damp.type = 'lowpass'; damp.frequency.value = 4200;
        this.wet = c.createGain(); this.wet.gain.value = .14;
        this.wet.connect(conv); conv.connect(damp); damp.connect(comp);
      }
      if (this.ctx.state === 'suspended') this.ctx.resume();
    } catch {}
    return this.ctx;
  },
  // tek ses katmanı: sinüs/üçgen + perde kayması + üstel sönüm
  tone(t, f, f2, dur, g, type = 'sine', wet = 1) {
    const c = this.ctx, o = c.createOscillator(), v = c.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur * .8);
    v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g, t + .004); v.gain.exponentialRampToValueAtTime(.0001, t + dur);
    o.connect(v); v.connect(this.out); if (wet) v.connect(this.wet);
    o.start(t); o.stop(t + dur + .02);
  },
  // dokunsal "tık": filtrelenmiş kısa gürültü
  tap(t, freq, q, dur, g) {
    const c = this.ctx, len = Math.floor(c.sampleRate * dur), b = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 5);
    const n = c.createBufferSource(); n.buffer = b;
    const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = freq; bp.Q.value = q;
    const v = c.createGain(); v.gain.value = g;
    n.connect(bp); bp.connect(v); v.connect(this.out); n.start(t);
  },
  play(kind, x = 0) {
    if (!this.on()) return;
    const c = this.ensure(); if (!c || !this.out) return;
    this.out.gain.value = .55 * (store.get('sfxVol', 70) / 100);
    const t = c.currentTime + .003;
    switch (kind) {
      case 'nav':      // kenar çubuğu: cam gibi yumuşak "tink"
        this.tone(t, 1568, 1480, .16, .22); this.tone(t, 3136, 2960, .09, .05); this.tap(t, 5200, 1.4, .012, .10); break;
      case 'click':    // düğme: tok, dokunsal tuş
        this.tap(t, 2300, 1.1, .018, .38); this.tone(t, 210, 120, .06, .30, 'sine', 0); this.tone(t, 1180, 1050, .05, .05); break;
      case 'on':       // anahtar açık: yükselen iki nota (yumuşak "tıng-tıng")
        this.tap(t, 3000, 1.2, .010, .14); this.tone(t, 988, 0, .12, .16); this.tone(t + .055, 1319, 0, .18, .17); this.tone(t + .055, 2638, 0, .08, .03); break;
      case 'off':      // anahtar kapalı: alçalan, daha kısık
        this.tap(t, 2200, 1.2, .010, .12); this.tone(t, 1175, 0, .10, .13); this.tone(t + .05, 784, 0, .16, .12); break;
      case 'select':   // seçim: marimba vuruşu
        this.tone(t, 1047, 0, .20, .20); this.tone(t, 4188, 0, .05, .04, 'sine', 0); this.tone(t, 523, 0, .12, .06); this.tap(t, 3800, 1.6, .008, .08); break;
      case 'tick': {   // kaydırıcı: değere göre perdesi değişen ince tık (sık çalmaz)
        const now = performance.now(); if (now - this.lastTick < 38) return; this.lastTick = now;
        this.tone(t, 1400 + x * 1400, 0, .025, .07, 'triangle', 0); break;
      }
      case 'close':    // ayarlardan çıkış: yumuşak aşağı süpürme
        this.tone(t, 880, 520, .16, .14); this.tone(t + .02, 1320, 780, .12, .05); break;
      case 'open':     // ayarlar açılış: yukarı süpürme
        this.tone(t, 520, 880, .16, .13); this.tone(t + .02, 780, 1320, .12, .05); break;
    }
  },
};
// Ayarlar ekranındaki etkileşimleri türüne göre seslendir (tek dinleyici)
settings.addEventListener('click', (e) => {
  const el = e.target.closest('button, .th-card, [data-pick], [data-dl], label'); if (!el || el.disabled) return;
  if (el.matches('.st-nav button')) { if (!el.matches('.back, .home-btn')) UIS.play('nav'); return; }   // çıkış sesi closeSettings'te
  if (el.closest('.seg, .wseg, .wcards, .wbeh') || el.matches('.th-card, [data-pick], [data-dl], [data-sec], [data-v]')) return UIS.play('select');
  if (el.tagName === 'BUTTON') return UIS.play('click');
}, true);
settings.addEventListener('change', (e) => { const i = e.target; if (i.matches('input[type=checkbox]')) UIS.play(i.checked ? 'on' : 'off'); }, true);
(() => {
  const sw = $('#o-uisfx'), tb = $('#o-uisfxtest'); if (!sw) return;
  sw.checked = store.get('uisfx', true);
  sw.addEventListener('change', () => { store.set('uisfx', sw.checked); if (sw.checked) UIS.play('on'); });
  if (tb) tb.addEventListener('click', (e) => { e.stopPropagation(); ['nav', 'click', 'on', 'off', 'select', 'open', 'close'].forEach((k, i) => setTimeout(() => UIS.play(k), i * 420)); for (let i = 0; i < 8; i++) setTimeout(() => UIS.play('tick', i / 7), 3000 + i * 60); });
})();
settings.addEventListener('input', (e) => { const i = e.target; if (i.matches('input[type=range]')) UIS.play('tick', (i.value - (i.min || 0)) / ((i.max || 100) - (i.min || 0))); }, true);
function showTab(t) {
  $$('.st-nav [data-tab]').forEach((b) => b.classList.toggle('on', b.dataset.tab === t));
  $$('.pane').forEach((p) => p.classList.toggle('on', p.dataset.pane === t));
  $('.st-body').scrollTop = 0;
}
$$('.st-nav [data-tab]').forEach((b) => b.addEventListener('click', () => showTab(b.dataset.tab)));

function fmtKB(b) { return b > 1024 * 1024 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB'; }
// Tema kapağındaki direksiyon: temanın kendi görseli + göbek logosu, telefondaki gibi yuvasına oturur
const TP_W = { 'wr-x': '0%', 'wr-y': '1.41%', 'wr-k': '1.0281', 'wl-x': '0%', 'wl-y': '0%', 'wl-d': '26.44%', 'wl-size': '62%', lmode: 'tp' };
function wheelPrev(id, idx) {
  const w = id === 'tactpad' ? TP_W : (idx[id] && idx[id].w);
  if (!w) return '<i class="wp-art"></i>';
  const n = (k) => parseFloat(w[k]) || 0, k = n('wr-k') || 1, d = n('wl-d'), ls = w['wl-size'] || '62%', key = w.logo;
  const art = id === 'tactpad' ? 'url("wheel-tactpad.webp")' : 'var(--wh-art)';
  let lg = '';
  if (w.lmode === 'tp') lg = `background:url("hub-logo.svg") center/${ls} no-repeat`;
  else if (w.lmode === 'chrome') lg = `background:linear-gradient(160deg,#fff,#c9ced6 35%,#7a808a 55%,#eef1f4 70%,#8a9099);-webkit-mask:var(--pk-${key}) center/${ls} no-repeat;mask:var(--pk-${key}) center/${ls} no-repeat`;
  else if (w.lmode === 'ferrari') lg = `background:#ffcc00 var(--pk-${key}) 50% 44%/${ls} no-repeat`;
  else lg = `background:var(--pk-${key}) center/${ls} no-repeat${w.lmode === 'mono' ? ';filter:grayscale(1) brightness(1.25)' : ''}`;
  return `<i class="wp-art"><i class="wp-rot" style="left:${50 + n('wr-x') - k * 50}%;top:${50 + n('wr-y') - k * 50}%;width:${k * 100}%;height:${k * 100}%;background-image:${art}"><i class="wp-logo" style="left:${50 + n('wl-x')}%;top:${50 + n('wl-y')}%;width:${d}%;height:${d}%;margin:${-d / 2}% 0 0 ${-d / 2}%;${lg}"></i></i></i>`;
}
async function renderThemes() {
  const idx = await TS.loadIndex();
  const wheelSec = themeSec === 'wheel', cur = wheelSec ? cfg.wtheme : cfg.theme;
  $('#ts-wheel-n').textContent = THEMES.filter((t) => t.kind === 'wheel').length + ' tema';
  $('#ts-pad-n').textContent = THEMES.filter((t) => t.kind !== 'wheel').length + ' tema';
  const list = THEMES.filter((t) => t.id === 'tactpad' || (wheelSec ? t.kind === 'wheel' : t.kind !== 'wheel')).sort((x, y) => (y.id === 'tactpad') - (x.id === 'tactpad'));
  $('#themes').classList.toggle('wheel-sec', wheelSec);
  $('#themes').innerHTML = list.map((t) => {
    if (TS.installed(t.id)) {
      const upd = t.id !== 'tactpad' && idx[t.id] && TS.inst[t.id] && idx[t.id].v !== TS.inst[t.id].v;
      if (wheelSec) return `<div class="th-card wcard ${t.id === cur ? 'on' : ''}" data-th="${t.id}" data-pick="${t.id}" role="button">
    <span class="chk">✓</span>${t.badge ? `<span class="th-badge">${t.badge}</span>` : ''}${t.id !== 'tactpad' ? `<button class="th-del" data-del="${t.id}" aria-label="Temayı kaldır">✕</button>` : ''}
    <div class="th-prev wprev"><div class="d" style="background:var(--bg)"></div><div class="d" style="background:var(--deco1,none);opacity:.6"></div><div class="d" style="background:var(--deco2,none)"></div><div class="d wp-vig"></div>${wheelPrev(t.id, idx)}</div>
    <div class="th-meta"><b>${t.name}</b><small>${upd ? '<span class="th-upd">Güncelleme var · dokun</span>' : (t.tag || 'Varsayılan direksiyon')}</small></div></div>`;
      return `<div class="th-card ${t.id === cur ? 'on' : ''}" data-th="${t.id}" data-pick="${t.id}" role="button">
    <span class="chk">✓</span>${t.badge ? `<span class="th-badge">${t.badge}</span>` : ''}${t.id !== 'tactpad' ? `<button class="th-del" data-del="${t.id}" aria-label="Temayı kaldır">✕</button>` : ''}
    <div class="th-prev"><div class="d" style="background:var(--deco1,none)"></div><div class="d" style="background:var(--deco2,none)"></div><div class="d" style="background:var(--deco3,none)"></div>
      <span class="th-em"></span><span class="shm" style="left:6px"></span><span class="shm" style="right:6px"></span><span class="tpm">TactPad</span>
      <span class="mk ring" style="background:var(--ring);border:1px solid var(--ring-bd)"><span class="mk knob" style="background:var(--knob);border:1px solid var(--knob-bd,rgba(255,255,255,.2))"></span></span>
      <span class="fbm" style="right:30px;top:42px;color:var(--fy)"></span><span class="fbm" style="right:30px;top:72px;color:var(--fa)"></span>
      <span class="fbm" style="right:46px;top:57px;color:var(--fx)"></span><span class="fbm" style="right:14px;top:57px;color:var(--fbb)"></span>
    </div>
    <div class="th-meta"><b>${t.name}</b><small>${upd ? '<span class="th-upd">Güncelleme var · dokun</span>' : t.tag}</small></div></div>`;
    }
    const e = idx[t.id], busy = TS.busy[t.id];
    return `<div class="th-card dl ${busy ? 'busy' : ''}" data-dl="${t.id}" role="button" style="--tc:${t.color}">${t.badge ? `<span class="th-badge">${t.badge}</span>` : ''}
    <div class="th-dlbox"><span class="th-dlic"><svg viewBox="0 0 24 24"><path d="M12 4v11m0 0l-4.5-4.5M12 15l4.5-4.5M5 19h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      <b class="th-dlname">${t.name}</b><small>${busy ? 'İndiriliyor…' : (e ? 'İndir · ' + fmtKB(e.bytes) + ((e.pack || []).length ? ' + logolar' : '') : 'İndir')}</small>
      <i class="th-bar"><i style="width:${Math.round((busy || 0) * 100)}%"></i></i></div>
    <div class="th-meta"><b>${t.name}</b><small>${t.tag}</small></div></div>`;
  }).join('');
}
async function installTheme(id) {
  if (TS.busy[id] !== undefined) return;
  TS.busy[id] = 0.02; renderThemes();
  const setP = (v) => { TS.busy[id] = v; const c = document.querySelector(`[data-dl="${id}"]`); if (c) { c.querySelector('.th-bar i').style.width = Math.round(v * 100) + '%'; c.querySelector('small').textContent = `İndiriliyor… %${Math.round(v * 100)}`; } };
  try {
    await TS.install(id, setP);
    setP(1); await new Promise((r) => setTimeout(r, 250));
    delete TS.busy[id];
    const go = () => { pickTheme(id); };
    if (document.startViewTransition && cfg.anim) document.startViewTransition(go); else go();
    toastMsg((THEMES.find((t) => t.id === id) || {}).name + ' yüklendi'); Hap.tap();
  } catch (err) {
    delete TS.busy[id]; renderThemes(); toastMsg((err && err.message) || 'Tema indirilemedi', 3200);
  }
}
$('#themes').addEventListener('click', (e) => {
  const del = e.target.closest('[data-del]');
  if (del) { e.stopPropagation(); if (confirm('Bu tema telefondan kaldırılsın mı? İstediğiniz zaman yeniden indirebilirsiniz.')) TS.remove(del.dataset.del).then(renderThemes); return; }
  const dl = e.target.closest('[data-dl]'); if (dl) { installTheme(dl.dataset.dl); return; }
  const c = e.target.closest('[data-pick]'); if (!c) return;
  const id = c.dataset.pick;
  if (id !== 'tactpad' && TS.index && TS.index[id] && TS.inst[id] && TS.index[id].v !== TS.inst[id].v) { delete TS.inst[id]; installTheme(id); return; }
  const go = () => pickTheme(id);
  if (document.startViewTransition && cfg.anim) document.startViewTransition(go); else go();
  Hap.tap();
});
// Temalar: iki bölüm (direksiyon / gamepad); seçilen bölümün teması ilgili moda uygulanır
let themeSec = null;
function pickTheme(id) {
  const t = THEMES.find((x) => x.id === id) || {};
  if (themeSec === 'wheel' || t.kind === 'wheel') setCfg('wtheme', id); else setCfg('theme', id);
  applyTheme(); renderThemes();
}
function showSec(sec) {
  themeSec = sec;
  $('#th-secs').hidden = !!sec; $('#th-head').hidden = !sec; $('#themes').hidden = !sec;
  if (sec) $('#th-title').textContent = sec === 'wheel' ? 'Direksiyon Temaları' : 'Gamepad Temaları';
  renderThemes();
}
$$('#th-secs [data-sec]').forEach((b) => b.addEventListener('click', () => showSec(b.dataset.sec)));
$('#th-back').addEventListener('click', () => showSec(null));

function hapStatus() {
  const box = $('#hap-status');
  const icon = '<svg viewBox="0 0 24 24"><use href="#i-vib"/></svg>';
  if (Hap.vib) { box.className = 'hap-status ok'; box.innerHTML = icon + '<div><b>Titreşim motoru hazır</b>Telefonunuz oyundan gelen titreşimi gerçek motorla verir.</div>'; }
  else if (IOS && IOS_BLOCKED) { box.className = 'hap-status warn'; box.innerHTML = icon + `<div><b>iPhone, web sitelerinin titreşim motorunu kullanmasına izin vermiyor</b>Apple, iOS 26.5 ile web sayfalarının titreşim vermesini tamamen kapattı; açılabilecek bir izin ya da ayar yok. Bu yüzden titreşim anında <b>ekranda titreşim efekti</b> (kol sarsılır, kenarlar parlar) kullanılır. Gerçek motor titreşimi için yerel bir iOS uygulaması gerekir.</div>`; }
  else if (IOS) { box.className = 'hap-status'; box.innerHTML = icon + '<div><b>Hafif dokunsal tıklar</b>iPhone\'da web sayfaları yalnızca hafif "tık" verebilir ve bunu ancak ekrana dokunduğunuz anda yapabilir. Güçlü titreşimler için ekranda titreşim efekti de açık kalsın. Sessiz modda ve Düşük Güç Modu\'nda tık hissedilmeyebilir.</div>'; }
  else { box.className = 'hap-status warn'; box.innerHTML = icon + '<div><b>Bu tarayıcı titreşimi desteklemiyor</b>Ekranda titreşim efekti kullanılır.</div>'; }
}
function refreshSettings() {
  if (settings.hidden) return;
  const ready = link && link.ready;
  $('#s-conn').textContent = ready ? 'Bağlı' : (link ? 'Bağlanıyor…' : 'Bağlı değil');
  $('#s-path').textContent = ready ? (link.kind === 'lan' ? 'Wi-Fi doğrudan' : 'WebRTC · P2P') : '—';
  if (!ready) $('#s-rtt').textContent = '—';
  $('#s-slot').textContent = padKind || '—';
  $('#s-code').textContent = code || (LAN ? 'Wi-Fi' : '—');
  $('#s-err').hidden = !lastErr; $('#s-err').textContent = lastErr;
  $('#s-ver').textContent = VERSION;
  $$('.seg').forEach((sg) => { const v = String(cfg[sg.dataset.opt] === true ? 1 : cfg[sg.dataset.opt] === false ? 0 : cfg[sg.dataset.opt]); sg.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.v === v)); });
  $('#o-dpi').value = cfg.dpi; $('#o-dpi-v').textContent = cfg.dpi + ' DPI'; $('#o-nat').checked = cfg.nat; tpsStatus();
  $('#o-dz').value = cfg.dz; $('#o-dz-v').textContent = '%' + cfg.dz;
  $('#o-op').value = cfg.op; $('#o-anim').checked = cfg.anim; $('#o-sweep').checked = !!cfg.sweep;
  $('#o-hgain').value = cfg.hgain; $('#o-hgain-v').textContent = '%' + cfg.hgain;
  $('#o-hgame').checked = cfg.hgame; $('#o-hfx').checked = cfg.hfx; $('#o-hbtn').checked = cfg.hbtn; $('#o-hcon').checked = cfg.hcon;
  hapStatus();
}
$('#st-close').addEventListener('click', closeSettings);
$('#st-home').addEventListener('click', () => toHome());
$$('.seg').forEach((sg) => sg.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const k = sg.dataset.opt; let v = b.dataset.v;
  if (k === 'float') v = v === '1';
  setCfg(k, v);
  if (k === 'style') applyStyle();
  if (k === 'hz') startStream();
  refreshSettings();
}));
$('#o-dpi').addEventListener('input', (e) => { setCfg('dpi', +e.target.value); refreshSettings(); });
$('#o-nat').addEventListener('change', (e) => setCfg('nat', e.target.checked));
$('#o-dz').addEventListener('input', (e) => { setCfg('dz', +e.target.value); refreshSettings(); });
$('#o-op').addEventListener('input', (e) => { setCfg('op', +e.target.value); applyStyle(); });
$('#o-anim').addEventListener('change', (e) => { setCfg('anim', e.target.checked); applyTheme(); });
$('#o-sweep').addEventListener('change', (e) => { setCfg('sweep', e.target.checked); applyTheme(); });
$('#o-hgain').addEventListener('input', (e) => { setCfg('hgain', +e.target.value); refreshSettings(); });
$('#o-hgame').addEventListener('change', (e) => { setCfg('hgame', e.target.checked); if (!e.target.checked) Rumble.stop(); });
$('#o-hfx').addEventListener('change', (e) => { setCfg('hfx', e.target.checked); if (!e.target.checked) fx(0); });
$('#o-hbtn').addEventListener('change', (e) => setCfg('hbtn', e.target.checked));
$('#o-hcon').addEventListener('change', (e) => setCfg('hcon', e.target.checked));
$('#a-htest').addEventListener('click', () => {
  if (IOS && !Hap.vib) Hap.fire(); // tıklama anında: iOS'un izin verdiği tek an
  closeSettings();
  Rumble.set(255, 160, true); setTimeout(() => Rumble.set(90, 60, true), 450); setTimeout(() => Rumble.set(230, 230, true), 800); setTimeout(() => Rumble.stop(), 1300);
});
$('#logo-file').addEventListener('change', (e) => {
  const f = e.target.files && e.target.files[0]; if (!f) return;
  const img = new Image(), url = URL.createObjectURL(f);
  img.onload = () => {
    const k = Math.min(1, 320 / Math.max(img.width, img.height));
    const c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    try { store.set('logo', c.toDataURL('image/png')); } catch {}
    URL.revokeObjectURL(url); applyLogo(); Hap.tap(); toastMsg('Logo eklendi');
  };
  img.src = url; e.target.value = '';
});
$('#logo-del').addEventListener('click', () => { try { localStorage.removeItem('pcr.logo'); } catch {} applyLogo(); });
$('#a-reconnect').addEventListener('click', () => { closeSettings(); retry = 0; connect(); });
$('#a-code').addEventListener('click', () => toSetup());
$('#a-code').hidden = LAN;
$('#a-edit').addEventListener('click', startEdit);
$('#a-reset').addEventListener('click', () => { layout = { _v: LAYOUT_VER }; saveLayout(); placeAll(); Hap.tap(); toastMsg('Varsayılan düzen'); });

// Ekranı açık tut
let wl = null;
async function wake() { try { if ('wakeLock' in navigator && !wl) { wl = await navigator.wakeLock.request('screen'); wl.addEventListener('release', () => { wl = null; }); } } catch {} }

document.addEventListener('visibilitychange', () => {
  if (document.hidden) { releaseAll(); Rumble.stop(); }
  else if (!land.hidden) { wake(); relayout(); if (!link) { retry = 0; connect(); } }
});
window.addEventListener('pagehide', () => { releaseAll(); if (link) link.sendText('{"t":"bye"}'); });

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then((r) => r.update()).catch(() => {});
// Güncelleme koruması: sitede daha yeni sürüm varsa eski önbelleği temizleyip bir kez yeniden yükle
(async () => {
  try {
    const r = await fetch('version.json?ts=' + Date.now(), { cache: 'no-store' });
    if (!r.ok) return;
    const j = await r.json();
    if (!j.v || j.v === VERSION || sessionStorage.getItem('pcr.upd') === j.v) return;
    sessionStorage.setItem('pcr.upd', j.v);
    if (window.caches) for (const k of await caches.keys()) await caches.delete(k);
    if (navigator.serviceWorker) for (const g of await navigator.serviceWorker.getRegistrations()) await g.unregister();
    location.reload();
  } catch (e) { /* çevrimdışı: önbellekteki sürümle devam */ }
})();

window.TPC = { cfg, store, flush, Hap, toastMsg: (t, ms) => toastMsg(t, ms), openSettings, closeSettings, toHome: () => toHome(), get link() { return link; }, get mode() { return MODE; }, applyTheme: () => applyTheme(), THEMES, anchor: (id) => TS.anchor(id), get wtheme() { return cfg.wtheme; } };
window.__pcr = { L, rectOf, overlaps, toStage, setTheme: (t) => { setCfg('theme', t); applyTheme(); }, get layout() { return layout; }, get rot() { return ROT; } };
if (LAN || code) toHome(); else toSetup();
})();
