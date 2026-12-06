/* TactPad · Direksiyon seti modu (v7.1)
 *
 * Telefon bilgisayara 22 baytlık tip-4 paket gönderir (bkz. pc/pcremote.py → WHEEL):
 *   direksiyon (int16), gaz / fren / debriyaj / el freni (uint16, 0..65535), tuşlar (uint32), vites, vites modu, bayraklar.
 *
 * Yerleşim: her öğe (direksiyon, pedallar, vites, kulakçıklar, tek tek tuşlar) kendi kutusunda durur.
 *   Konum = kutunun merkezi (genişlik/yüksekliğe oranla), boyut = temel boyut × ölçek (yüksekliğe oranla).
 *   Varsayılan: direksiyon solda (sol başparmak), pedallar sağ altta, vites pedalların üstünde (sağ başparmak).
 * Direksiyon:  Kaydır  → parmağın yatay kayması tam dönüşe oranlanır (başparmakla en kolay yöntem).
 *              Döndür  → parmağın direksiyon merkezine göre açısal hareketi biriktirilir.
 *              Bırakınca yayla merkeze döner (ayarlanabilir).
 * Pedallar:    Seviyeli → parmağın pedal içindeki yüksekliği (alt 0 → üst 1), alt ölü bölge / üst doygunluk / eğri.
 *              Basılı   → dokununca hedef 1, ayarlanan sürede yumuşakça yükselir (rampa).
 */
'use strict';
(() => {
const C = window.TPC;
if (!C) return;
const $ = (s) => document.querySelector(s);
const $$ = (s) => document.querySelectorAll(s);
const clamp = (v, a, b) => Math.min(Math.max(v, a), b);
const wrap = (d) => ((d + 540) % 360) - 180;
const hap = (ms) => { if (C.cfg.hbtn) C.Hap.tap(ms); };

// ------------------------------------------------------------------ ayarlar
const DEF = {
  steer: 'touch', slideDist: 45, game: 'ets2', touchRange: 360, center: 'normal', dz: 2, lin: 100, disp: 270, logo: 'theme',
  gasMode: 'analog', brakeMode: 'analog', clutchMode: 'analog', gasCurve: 'lin', brakeCurve: 'soft', clutchCurve: 'lin',
  pedIn: 'abs', pedLo: 4, pedHi: 6, pedRamp: 120, speedSens: 30, autoGame: true,
  gearbox: 'manual', shift: 'h', gears: 6, clutch: true, hOut: 'buttons', autoPulse: true, gearHap: true,
  range: false, split: false, rgOut: 'tap',      // aktarmalı (range / splitter) — varsayılan kapalı
};
const W = Object.assign({}, DEF, C.store.get('wheel', {}));
if (W.steer !== 'slide' && W.steer !== 'touch') W.steer = 'touch';
if ((W._v || 0) < 72) { W.steer = 'touch'; W.game = W.game || 'ets2'; if (W.game === 'ets2') { W.autoPulse = true; W.hOut = 'seq'; } W._v = 72; C.store.set('wheel', W); }   // v7.2: gerçek direksiyon gibi döndürme varsayılan
// v8.1: ETS2'de H vitesi yeniden "vites düğmeleri" (oyunda H-shifter, debriyajla, her vites ayrı düğme)
if ((W._v || 0) < 81) { if (W.hOut === 'seq') W.hOut = 'buttons'; W._v = 81; C.store.set('wheel', W); }
const save = () => C.store.set('wheel', W);

// Sıra PC ile aynı (ACTION_NAMES): bit 2 + i
const I = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ACTIONS = [
  { id: 'hbrake', name: 'El freni', ic: I('<circle cx="12" cy="12" r="6.5"/><path d="M10 15V9h2.6a1.9 1.9 0 0 1 0 3.8H10"/><path d="M4.2 6.5a9.5 9.5 0 0 0 0 11M19.8 6.5a9.5 9.5 0 0 1 0 11"/>') },
  { id: 'horn', name: 'Korna', ic: I('<path d="M4 10.5h3l6-4v11l-6-4H4z" fill="currentColor" fill-opacity=".18"/><path d="M16 9.5c1.2 1.4 1.2 3.6 0 5M18.6 7.5c2.3 2.6 2.3 6.4 0 9"/>') },
  { id: 'lights', name: 'Farlar', ic: I('<path d="M12.5 6C8 6 6 8.7 6 12s2 6 6.5 6c1 0 1.5-.7 1.5-1.6V7.6C14 6.7 13.5 6 12.5 6z" fill="currentColor" fill-opacity=".18"/><path d="M17 8.5l3.5 1M17 12h4M17 15.5l3.5-1"/>') },
  { id: 'indL', name: 'Sol sinyal', short: 'Sinyal ◀', ic: I('<path d="M10.5 5.5L4 12l6.5 6.5V15H20V9h-9.5z" fill="currentColor" fill-opacity=".3"/>') },
  { id: 'indR', name: 'Sağ sinyal', short: 'Sinyal ▶', ic: I('<path d="M13.5 5.5L20 12l-6.5 6.5V15H4V9h9.5z" fill="currentColor" fill-opacity=".3"/>') },
  { id: 'hazard', name: 'Dörtlü', ic: I('<path d="M12 3.5l9 15.5H3z" fill="currentColor" fill-opacity=".15"/><path d="M12 9l4.2 7.3H7.8z"/>') },
  { id: 'engine', name: 'Kontak', ic: I('<circle cx="8" cy="12" r="4.2"/><path d="M12.2 12H21M17.5 12v3M20 12v2.2"/><circle cx="8" cy="12" r="1.2" fill="currentColor"/>') },
  { id: 'cam', name: 'Kamera', ic: I('<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>') },
  { id: 'wiper', name: 'Silecek', ic: I('<path d="M3.5 17.5c2.2-6.4 14.8-6.4 17 0"/><path d="M12 18L8 9.5"/><circle cx="12" cy="18" r="1.2" fill="currentColor"/><path d="M15 7.5v1.5M18 9v1.5M9 7.5v1.5"/>') },
  { id: 'cruise', name: 'Hız sabitleyici', ic: I('<path d="M4 17a8 8 0 1 1 16 0"/><path d="M12 17l4-5"/><circle cx="12" cy="17" r="1.4"/>') },
  { id: 'pause', name: 'Menü', ic: I('<rect x="4.5" y="5" width="15" height="14" rx="3"/><path d="M8 9.5h8M8 12h8M8 14.5h5"/>') },
  { id: 'ex1', name: 'Ekstra 1', ic: I('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M11 9l2-1.5V16"/>') },
  { id: 'ex2', name: 'Ekstra 2', ic: I('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9.5 10a2.5 2.5 0 1 1 4.3 1.8L9.5 16h5"/>') },
  { id: 'highbeam', name: 'Uzun far', short: 'Uzun far', ic: I('<path d="M12.5 6C8 6 6 8.7 6 12s2 6 6.5 6c1 0 1.5-.7 1.5-1.6V7.6C14 6.7 13.5 6 12.5 6z" fill="currentColor" fill-opacity=".25"/><path d="M16.5 8h4.5M16.5 10.7h4.5M16.5 13.3h4.5M16.5 16h4.5"/>') },
  { id: 'range', name: 'Aktarma (Range)', short: 'Range', ic: I('<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M12 7v4M10 9l2-2 2 2M12 17v-4M10 15l2 2 2-2"/>') },
  { id: 'split', name: 'Ara vites (Splitter)', short: 'Split', ic: I('<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M9.5 12h5M12 7.5v9"/>') },
];

// ------------------------------------------------------------------ yerleşim
const IC = {
  wheel: I('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.6"/><path d="M3.6 11h6M14.4 11h6M12 14.6v6"/>'),
  shift: I('<path d="M6 4v16M12 4v16M18 4v8M6 12h12"/>'),
  ped: I('<rect x="7" y="3" width="10" height="18" rx="3"/><path d="M9.5 8h5M9.5 12h5M9.5 16h5"/>'),
  dash: I('<rect x="3" y="6" width="18" height="12" rx="3"/><path d="M8 10v4M8 10h2.5"/>'),
  center: I('<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2"/>'),
  pad: I('<path d="M8 4c-3 3-3 13 0 16M16 4c3 3 3 13 0 16"/>'),
};
const ITEMS = {
  wheel: { name: 'Direksiyon', ic: IC.wheel, base: [.86, .86] },
  gas: { name: 'Gaz pedalı', ic: IC.ped, base: [.2, .47] },
  brake: { name: 'Fren pedalı', ic: IC.ped, base: [.19, .45] },
  clutch: { name: 'Debriyaj pedalı', ic: IC.ped, base: [.195, .43], sub: 'Yalnızca manuel viteste' },
  shift: { name: 'Vites kolu', ic: IC.shift, base: [.52, .42] },
  padL: { name: 'Kulakçık: vites düşür', ic: IC.pad, base: [.16, .24], sub: 'Sıralı viteste direksiyon yanına' },
  padR: { name: 'Kulakçık: vites yükselt', ic: IC.pad, base: [.16, .24], sub: 'Sıralı viteste direksiyon yanına' },
  dash: { name: 'Hız ve vites göstergesi', ic: IC.dash, base: [.7, .17] },
  center: { name: 'Ortala düğmesi', ic: IC.center, base: [.2, .12] },
};
ACTIONS.forEach((a, i) => { ITEMS['a:' + a.id] = { name: a.name, ic: a.ic, base: [.13, .13], act: i }; });
const P = (x, y, on = true, s = 1, beh) => ({ x, y, s, on, ...(beh ? { beh } : {}) });
const DEF_L = {
  wheel: P(.215, .565), dash: P(.5, 0), center: P(.275, .075),
  shift: P(.80, .25), padL: P(.445, .5, false), padR: P(.6, .5, false),
  clutch: P(.695, .775), brake: P(.81, .765), gas: P(.925, .755),
  'a:indL': P(.475, .275), 'a:indR': P(.575, .275), 'a:lights': P(.475, .47), 'a:horn': P(.575, .47),
  'a:cam': P(.475, .665), 'a:pause': P(.575, .665), 'a:engine': P(.475, .86, true, 1, 'tap'), 'a:hbrake': P(.575, .86, true, 1, 'tap'),
  'a:hazard': P(.5, .5, false), 'a:wiper': P(.5, .5, false), 'a:cruise': P(.5, .5, false, 1, 'hold'),
  'a:ex1': P(.5, .5, false), 'a:ex2': P(.5, .5, false), 'a:highbeam': P(.5, .5, false, 1, 'tap'),
  'a:range': P(.5, .5, false, 1, 'tap'), 'a:split': P(.5, .5, false, 1, 'tap'),
};
const copyL = (o) => JSON.parse(JSON.stringify(o));
let L = Object.assign(copyL(DEF_L), C.store.get('wlayout', {}));
for (const k of Object.keys(L)) if (!ITEMS[k]) delete L[k];
for (const k of Object.keys(L)) if (L[k].beh === 'toggle') L[k].beh = 'latch';
if (!C.store.get('wl823', false)) {       // v8.2.3: orta tuşlar arası biraz açıldı (başlıklar alttaki tuşa değmesin)
  const OLD = { 'a:indL': .30, 'a:indR': .30, 'a:lights': .48, 'a:horn': .48, 'a:cam': .66, 'a:pause': .66, 'a:engine': .85, 'a:hbrake': .85 };
  for (const k in OLD) if (L[k] && Math.abs(L[k].y - OLD[k]) < .005) L[k].y = DEF_L[k].y;
  C.store.set('wl823', true); C.store.set('wlayout', L);
}
if (!C.store.get('wl81', false)) {        // v8.1: küçük pedallar vitesle çakışmaz, üst orta gösterge
  for (const k of ['dash', 'center', 'shift', 'clutch', 'brake', 'gas']) L[k] = { ...copyL(DEF_L[k]), on: L[k] ? L[k].on : true };
  C.store.set('wl81', true); C.store.set('wlayout', L);
}
if (!C.store.get('wl80', false)) {        // v8: farlar aç-kapa (uzun basış = uzun far)
  if (L['a:lights']) L['a:lights'].beh = 'tap';
  if (!L['a:highbeam']) L['a:highbeam'] = P(.5, .5, false, 1, 'tap');
  C.store.set('wl80', true); C.store.set('wlayout', L);
}
if (!C.store.get('wl73', false)) {        // v7.3: sinyaller de aç-kapa (oyunda her basış aç/kapat; ışık yanıp söner)
  for (const k of ['a:indL', 'a:indR']) if (L[k] && !L[k].beh) L[k].beh = 'tap';
  C.store.set('wl73', true); C.store.set('wlayout', L);
}
if (!C.store.get('wl72', false)) {        // v7.2: kontak el freninin yanına, ikisi de "aç-kapa" (tık)
  L['a:engine'] = copyL(DEF_L['a:engine']); L['a:hbrake'] = copyL(DEF_L['a:hbrake']);
  C.store.set('wl72', true); C.store.set('wlayout', L);
}
const saveL = () => C.store.set('wlayout', L);

// ------------------------------------------------------------------ durum
const S = { steer: 0, hb: 0, btns: 0, gear: 0, auto: 0, latch: {}, vis: {}, range: 0, split: 0 };
const ped = {};
for (const k of ['gas', 'brake', 'clutch']) ped[k] = { el: null, v: 0, target: 0, pid: null, f0: 0 };
const touch = { deg: 0, pid: null, lastA: 0, x0: 0, d0: 0, lastLock: false };
let active = false, raf = 0, lastT = 0, editing = false;

const autoMode = () => W.gearbox === 'auto';
const gmode = () => (autoMode() ? 2 : W.shift === 'h' ? 1 : 0);
const clutchOn = () => !autoMode() && W.clutch && L.clutch.on;

// ------------------------------------------------------------------ paket
const buf = new ArrayBuffer(22), dv = new DataView(buf);
function packet(seq) {
  const flags = (W.autoPulse ? 1 : 0) | (W.hOut === 'seq' ? 2 : 0);
  dv.setUint8(0, 4); dv.setUint8(1, flags); dv.setUint16(2, seq, true);
  dv.setInt16(4, Math.round(clamp(S.steer, -1, 1) * 32767), true);
  dv.setUint16(6, Math.round(pedFall(ped.gas) * 65535), true);
  dv.setUint16(8, Math.round(pedFall(ped.brake) * 65535), true);
  dv.setUint16(10, clutchOn() ? Math.round(pedFall(ped.clutch) * 65535) : 0, true);
  dv.setUint16(12, S.hb ? 65535 : 0, true);
  dv.setUint32(14, (S.btns | rgBits()) >>> 0, true);
  dv.setInt8(18, autoMode() ? S.auto : S.gear);
  dv.setUint8(19, gmode());
  dv.setUint16(20, 0, true);
  return buf;
}
const flush = () => C.flush();

// ------------------------------------------------------------------ direksiyon
function shape(v) {
  const s = Math.sign(v);
  let a = Math.abs(v);
  const dz = W.dz / 100;
  a = a <= dz ? 0 : (a - dz) / (1 - dz);
  return s * Math.pow(Math.min(1, a), W.lin / 100);
}
function calibrate() { touch.deg = 0; S.steer = 0; hint('Direksiyon ortalandı'); hap(14); }
const wheelEl = $('#wh-wheel');
// dönme merkezi = logonun merkezi (logo yuvarlak olduğu için dönerken de sınır kutusunun merkezi sabittir)
const pivotEl = $('#wh-logo');
function pivot() { const r = pivotEl.getBoundingClientRect(), w = wheelEl.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, w.width / 2]; }
function radiusAt(e) {
  const [px, py, R] = pivot();
  return Math.hypot(e.clientX - px, e.clientY - py) / R;
}
function angleAt(e) {
  const [px, py] = pivot();
  return Math.atan2(e.clientY - py, e.clientX - px) * 180 / Math.PI;
}
function angleAtOld(e) {
  const r = wheelEl.getBoundingClientRect();
  return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
}
wheelEl.addEventListener('pointerdown', (e) => {
  e.preventDefault(); e.stopPropagation();
  if (touch.pid !== null) return;
  touch.pid = e.pointerId; touch.lastA = angleAt(e); touch.x0 = e.clientX; touch.d0 = touch.deg; touch.inDead = radiusAt(e) < .2;
  wheelEl.classList.add('grab');
  try { wheelEl.setPointerCapture(e.pointerId); } catch {}
}, { passive: false });
wheelEl.addEventListener('pointermove', (e) => {
  if (e.pointerId !== touch.pid) return;
  e.preventDefault(); e.stopPropagation();
  const half = W.touchRange / 2;
  if (W.steer === 'slide') {
    const span = Math.max(40, wheelEl.getBoundingClientRect().width * W.slideDist / 100);
    touch.deg = clamp(touch.d0 + (e.clientX - touch.x0) / span * half, -half, half);
  } else {
    // merkeze çok yakınken açı anlamsız sıçrar: o bölgede dönüş durur, çıkınca kaldığı yerden devam eder
    const a = angleAt(e), rr = radiusAt(e);
    if (rr < .2) { touch.inDead = true; return; }
    if (touch.inDead) { touch.inDead = false; touch.lastA = a; return; }
    const d = wrap(a - touch.lastA);
    touch.lastA = a;
    touch.deg = clamp(touch.deg + d, -half, half);
  }
}, { passive: false });
const wheelUp = (e) => { if (e.pointerId !== touch.pid) return; touch.pid = null; wheelEl.classList.remove('grab'); };
wheelEl.addEventListener('pointerup', wheelUp);
wheelEl.addEventListener('pointercancel', wheelUp);

// ------------------------------------------------------------------ pedallar
const CURVE = { soft: 1.8, lin: 1, hard: 0.6 };
function pedLevel(k, e) {
  const p = ped[k], r = p.el.getBoundingClientRect();
  let f = clamp((r.bottom - e.clientY) / r.height, 0, 1);       // alt 0 → üst 1
  if (W.pedIn === 'rel') f = clamp((f - p.f0) * 1.5, 0, 1);       // dokunulan yer 0, yukarı kaydırdıkça artar
  const lo = W.pedLo / 100, hi = W.pedHi / 100;
  f = clamp((f - lo) / Math.max(0.05, 1 - lo - hi), 0, 1);
  return Math.pow(f, CURVE[W[k + 'Curve']] || 1);
}
// yeniden tutma: parmak dokunduğu yerde pedalın o anki değeri; yukarısı [l0..1]→[base..1], aşağısı [0..l0]→[0..base]
function pedHeld(p, l) {
  const h = p.hold; if (!h) return l;
  if (l >= h.l0) return h.l0 >= 1 ? h.base : h.base + (l - h.l0) * (1 - h.base) / (1 - h.l0);
  return h.l0 <= 0 ? h.base : l * h.base / h.l0;
}
const PED_FALL = .5;                                 // 100 → 0 süresi (sn)
// bırakılan analog pedal: zamana bağlı iner (kare hızından bağımsız; paket de anlık değeri okur)
function pedFall(p) {
  if (p.pid !== null || !p.rel) return p.v;
  p.v = Math.max(0, p.rel.v - (performance.now() - p.rel.t) / 1000 / PED_FALL);
  if (!p.v) p.rel = null;
  return p.v;
}
for (const k of Object.keys(ped)) {
  const p = ped[k];
  p.el = $(`[data-ped="${k}"]`);
  p.el.addEventListener('pointerdown', (e) => {
    e.preventDefault(); e.stopPropagation();
    if (p.pid !== null) return;
    p.pid = e.pointerId;
    const r = p.el.getBoundingClientRect();
    p.f0 = clamp((r.bottom - e.clientY) / r.height, 0, 1);
    if (W[k + 'Mode'] === 'digital') p.target = 1;
    else {
      // bırakılmış pedal hâlâ iniyorsa: tutulduğu değerden devam et (zıplama yok)
      pedFall(p); p.rel = null;
      const l0 = pedLevel(k, e);
      p.hold = p.v > .02 ? { base: p.v, l0 } : null;
      p.v = pedHeld(p, l0);
    }
    p.el.classList.add('on');
    try { p.el.setPointerCapture(e.pointerId); } catch {}
    flush();
  }, { passive: false });
  p.el.addEventListener('pointermove', (e) => {
    if (e.pointerId !== p.pid) return;
    e.preventDefault(); e.stopPropagation();
    if (W[k + 'Mode'] !== 'digital') {
      const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
      p.v = pedHeld(p, pedLevel(k, evs && evs.length ? evs[evs.length - 1] : e));
    }
  }, { passive: false });
  const up = (e) => {
    if (e.pointerId !== p.pid) return;
    p.pid = null; p.target = 0;
    p.hold = null;                                   // analog: 1 sn'de yumuşakça 0'a iner
    if (W[k + 'Mode'] !== 'digital' && p.v > 0) p.rel = { t: performance.now(), v: p.v };
    p.el.classList.remove('on');
    flush();
  };
  p.el.addEventListener('pointerup', up);
  p.el.addEventListener('pointercancel', up);
}

// ------------------------------------------------------------------ eylem tuşları (tek tek öğeler)
const items = $('#wh-items');
const bitOf = (id) => 1 << (2 + ACTIONS.findIndex((a) => 'a:' + a.id === id));
// oyundaki bir aç-kapa işlevine tek kısa basış gönder (sinyal, dörtlü, far, uzun far ...)
function pulse(id, ms = 140) {
  const bit = bitOf(id); S.btns |= bit; flush();
  setTimeout(() => { S.btns &= ~bit; flush(); }, ms);
}
const elOf = (id) => items.querySelector(`[data-wid="${id}"]`);
function setVis(id, on) { S.vis[id] = on; const e = elOf(id); if (e) e.classList.toggle('latched', !!on); }
function hazardUi(on) {
  setVis('a:hazard', on);
  for (const k of ['a:indL', 'a:indR']) { const e = elOf(k); if (e) e.classList.toggle('hz', !!on); }
}
let sigTap = { t: 0, id: null }, lightHold = null;
function signalTap(id) {
  const now = performance.now(), T = TEL();
  if (S.vis['a:hazard']) {                         // dörtlü açıkken herhangi bir sinyal: dörtlüyü kapat
    pulse('a:hazard'); hazardUi(false); Blink.update(); sigTap = { t: 0, id: null }; return;
  }
  if (now - sigTap.t < 330) {                      // çift dokunuş → dörtlü (ilk dokunuşun sinyalini geri al)
    pulse(sigTap.id);
    setVis('a:indL', false); setVis('a:indR', false);
    setTimeout(() => pulse('a:hazard'), 170);
    hazardUi(true); Blink.update(); hap(18);
    sigTap = { t: 0, id: null }; return;
  }
  sigTap = { t: now, id };
  pulse(id);
  const other = id === 'a:indL' ? 'a:indR' : 'a:indL';
  if (!T) { setVis(id, !S.vis[id]); if (S.vis[id]) setVis(other, false); }
  Blink.update();
}
function lightsDown(b) {
  b.classList.add('on', 'holding');
  lightHold = { fired: false, t: setTimeout(() => {         // 3 sn basılı → uzun far açılır ve açık kalır
    lightHold.fired = true; b.classList.remove('holding');
    if (!S.vis['a:highbeam']) { pulse('a:highbeam'); if (!TEL()) setVis('a:highbeam', true); b.classList.add('hb'); hap(30); C.toastMsg('Uzun far açık · kapatmak için farlara dokunun', 1800); }
  }, 3000) };
}
function lightsUp(b) {
  b.classList.remove('on', 'holding');
  if (!lightHold) return;
  clearTimeout(lightHold.t);
  if (!lightHold.fired) {
    if (S.vis['a:highbeam']) { pulse('a:highbeam'); if (!TEL()) setVis('a:highbeam', false); b.classList.remove('hb'); }
    else { pulse('a:lights'); if (!TEL()) setVis('a:lights', !S.vis['a:lights']); }
  }
  lightHold = null;
}
function buildActs() {
  items.querySelectorAll('.wh-act').forEach((b) => b.remove());
  ACTIONS.forEach((a, i) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'wi wh-act'; b.dataset.wid = 'a:' + a.id; b.dataset.a = a.id; b.setAttribute('aria-label', a.name);
    b.innerHTML = `<i class="sw-led"></i>${a.ic}<span class="act-l">${a.short || a.name}</span>${a.id === 'lights' ? '<i class="hold-ring"></i>' : ''}`;
    const bit = 1 << (2 + i), id = 'a:' + a.id;
    const set = (on) => { if (on) S.btns |= bit; else S.btns &= ~bit; if (a.id === 'hbrake') S.hb = on ? 1 : 0; };
    b.addEventListener('pointerdown', (e) => {
      e.preventDefault(); e.stopPropagation();
      try { b.setPointerCapture(e.pointerId); } catch {}
      if (id === 'a:indL' || id === 'a:indR') { b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 140); signalTap(id); hap(9); return; }
      if (id === 'a:lights') { lightsDown(b); hap(9); return; }
      if (id === 'a:range' || id === 'a:split') { b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 140); rgToggle(a.id); return; }
      const beh = L[id].beh || 'hold';
      if (beh === 'latch') {
        S.latch[id] = !S.latch[id]; set(S.latch[id]); b.classList.toggle('latched', S.latch[id]);
      } else if (beh === 'tap') {
        // oyundaki aç-kapa işlevi (park freni, kontak): her dokunuşta kısa bir basış; ışık durumu gösterir
        S.vis[id] = !S.vis[id]; b.classList.toggle('latched', S.vis[id]);
        // sinyaller birbirini kapatır (oyunda da öyle)
        const other = id === 'a:indL' ? 'a:indR' : id === 'a:indR' ? 'a:indL' : null;
        if (other && S.vis[id] && S.vis[other]) { S.vis[other] = false; const o = items.querySelector(`[data-wid="${other}"]`); if (o) o.classList.remove('latched'); }
        if (/^a:(indL|indR|hazard)$/.test(id)) Blink.update();
        set(true); b.classList.add('on'); flush();
        setTimeout(() => { set(false); b.classList.remove('on'); flush(); }, 140);
      } else { set(true); b.classList.add('on'); }
      hap(9); flush();
      try { b.setPointerCapture(e.pointerId); } catch {}
    }, { passive: false });
    const up = (e) => {
      e.stopPropagation();
      if (id === 'a:lights') { lightsUp(b); return; }
      if (id === 'a:range' || id === 'a:split') return;
      if (id === 'a:indL' || id === 'a:indR') return;
      if ((L[id].beh || 'hold') === 'hold') { set(false); b.classList.remove('on'); flush(); }
    };
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
    items.appendChild(b);
  });
}

// ------------------------------------------------------------------ vites
const shiftEl = $('#wh-shift');
const gearTxt = (g) => (g < 0 ? 'R' : g === 0 ? 'N' : String(g));
// ---- aktarmalı şanzıman (ETS2/ATS: range = düşük/yüksek grup, splitter = her vitesin yarımı)
const rgUse = () => !autoMode() && W.shift === 'h' && (W.range || W.split);
// telefonda görünen vites: kalıp vitesi + yüksek grupta ileri vites sayısı, splitter'da L/H
function gearShow(g) {
  if (g <= 0 || autoMode() || W.shift !== 'h') return gearTxt(g);
  return String(g + (W.range && S.range ? +W.gears : 0)) + (W.split ? (S.split ? 'H' : 'L') : '');
}
// "Konum" modunda yüksek konumdaki anahtar oyuna basılı tutulur (gerçek kamyon anahtarı gibi)
function rgBits() {
  if (W.rgOut !== 'hold' || !rgUse()) return 0;
  return (W.range && S.range ? bitOf('a:range') : 0) | (W.split && S.split ? bitOf('a:split') : 0);
}
function rgToggle(k) {
  if (k === 'range' ? !W.range : !W.split) { C.toastMsg((k === 'range' ? 'Aktarmalı vites' : 'Splitter') + ' kapalı · Ayarlar → Vites', 1600); return; }
  S[k] = S[k] ? 0 : 1;
  if (W.rgOut !== 'hold') pulse('a:' + k);   // "Aç-kapa": her değişimde oyuna tek basış
  else flush();
  if (W.gearHap) C.Hap.tap(16);
  rgUi(); updateGearUi();
}
function rgUi() {
  rgEl.querySelectorAll('[data-rg]').forEach((b) => {
    const k = b.dataset.rg, on = !!S[k];
    b.classList.toggle('hi', on);
    b.querySelector('b').textContent = k === 'range' ? (on ? 'HI' : 'LO') : (on ? 'H' : 'L');
  });
  shiftEl.querySelectorAll('svg.gate .gl').forEach((x) => { const g = +x.dataset.g; if (g > 0) x.querySelector('text').textContent = String(g + (W.range && S.range ? +W.gears : 0)); });
  for (const k of ['range', 'split']) { const e = elOf('a:' + k); if (e) e.classList.toggle('latched', !!S[k]); }
}
function setGear(g) {
  if (autoMode()) { if (g === S.auto) return; S.auto = g; } else { if (g === S.gear) return; S.gear = g; }
  if (W.gearHap) C.Hap.tap(22);
  updateGearUi(); flush();
}
function stepGear(d) { setGear(clamp(S.gear + d, -1, +W.gears)); }
function updateGearUi() {
  const t = autoMode() ? 'PRND'[S.auto] : gearShow(S.gear);
  if (!TEL()) $('#wh-gear').textContent = t;
  $('#wh-gmode').innerHTML = autoMode() ? '<b>OTOMATİK</b><small>P · R · N · D</small>'
    : W.shift === 'h' ? `<b>MANUEL</b><small>${W.gears} İLERİ${W.range ? ' · RANGE' : ''}${W.split ? ' · SPLIT' : ''}</small>` : '<b>MANUEL</b><small>SIRALI + / −</small>';
  const sg = shiftEl.querySelector('.sq-gear'); if (sg) sg.textContent = t;
  shiftEl.querySelectorAll('svg.gate [data-g]').forEach((x) => x.classList.toggle('on', x.dataset.g === String(autoMode() ? S.auto : S.gear)));
  const kn = shiftEl.querySelector('.sh-knob'); if (kn) kn.textContent = t;
}
function hLayout(n) {
  if (n === 5) return [[1, 2], [3, 4], [5, -1]];
  if (n === 7) return [[1, 2], [3, 4], [5, 6], [7, -1]];
  return [[1, 2], [3, 4], [5, 6], [-1, null]];
}
function shiftBase() { return autoMode() ? [.52, .2] : W.shift === 'seq' ? [.46, .24] : [.52, .42]; }
// sıralı düğmeler ve kulakçıklar: aynı mantık (basılıyken düğme biti, vites ±1)
function bindSeq(b) {
  const d = +b.dataset.sq, bit = d > 0 ? 1 : 2;
  b.addEventListener('pointerdown', (e) => {
    e.preventDefault(); e.stopPropagation();
    if (autoMode() || W.shift !== 'seq') return;
    S.btns |= bit; b.classList.add('on'); stepGear(d);
  }, { passive: false });
  const up = (e) => { e.stopPropagation(); S.btns &= ~bit; b.classList.remove('on'); flush(); };
  b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
}
$$('.wh-paddle').forEach(bindSeq);
let H = null, A = null;
function renderShift() {
  shiftEl.className = 'wi wh-shift' + (L.shift.on ? '' : ' off');
  if (editing && sel === 'shift') shiftEl.classList.add('sel');
  shiftEl.innerHTML = '';
  H = null; A = null;
  if (autoMode()) return renderAuto();
  if (W.shift === 'seq') {
    shiftEl.classList.add('seq');
    shiftEl.innerHTML = '<button type="button" class="sq-btn" data-sq="-1">−</button><div class="sq-gear">N</div><button type="button" class="sq-btn" data-sq="1">+</button>';
    shiftEl.querySelectorAll('.sq-btn').forEach(bindSeq);
    updateGearUi();
    return;
  }
  renderH();
}
function gLabel(x, y, g) { return `<g class="gl" data-g="${g}"><circle cx="${x}" cy="${y}" r="8.5"/><text x="${x}" y="${y}">${gearTxt(g)}</text></g>`; }
function svgGate(w, h, body) { return `<svg class="gate" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${body}</svg>`; }
function renderH() {
  const w = shiftEl.clientWidth, h = shiftEl.clientHeight;
  if (!w || !h) return;
  const cols = hLayout(+W.gears), n = cols.length;
  const px = Math.min(30, w * .14), py = Math.max(24, Math.min(34, h * .25));   // uçlarda numara için yer
  const xs = cols.map((_, i) => px + i * (w - 2 * px) / (n - 1));
  const yT = py, yB = h - py, yM = h / 2;
  H = { xs, yT, yB, yM, cols, kx: xs[0], ky: yM, pid: null, eng: null };
  let d = `M${xs[0]} ${yM}H${xs[n - 1]}`;
  cols.forEach((c, i) => { const top = c[0] !== null ? yT : yM, bot = c[1] !== null ? yB : yM; d += `M${xs[i]} ${top}V${bot}`; });
  let body = `<path class="slot0" d="${d}"/><path class="slot" d="${d}"/><path class="slot2" d="${d}"/>`;
  cols.forEach((c, i) => {
    if (c[0] !== null) body += gLabel(xs[i], yT - 14, c[0]);   // kanalın üst ucunun hemen üstünde
    if (c[1] !== null) body += gLabel(xs[i], yB + 14, c[1]);   // alt ucunun hemen altında
  });
  shiftEl.innerHTML = svgGate(w, h, body) + '<i class="sh-knob snap"></i>';
  rgUi();
  const at = findSlot(S.gear);
  if (at) { H.kx = xs[at.i]; H.ky = at.top ? yT : yB; } else { H.kx = (xs[1] + xs[Math.max(1, n - 2)]) / 2; H.ky = yM; S.gear = 0; }
  placeKnob(); updateGearUi();
}
// Aktarma anahtarları: vites kutusuna DIŞARIDAN, sol kenarına takılı ayrı bir eklenti (kutunun içi değişmez)
const rgEl = document.createElement('div');
rgEl.className = 'wh-rg'; rgEl.hidden = true;
items.appendChild(rgEl);
function placeRg() {
  const on = rgUse() && L.shift.on && !editing;
  rgEl.hidden = !on;
  if (!on) return;
  const want = (W.range ? 'r' : '') + (W.split ? 's' : '');
  if (rgEl.dataset.k !== want) {
    rgEl.dataset.k = want;
    rgEl.innerHTML = (W.range ? '<button type="button" data-rg="range"><small>RANGE</small><b>LO</b><i></i></button>' : '')
      + (W.split ? '<button type="button" data-rg="split"><small>SPLIT</small><b>L</b><i></i></button>' : '');
    rgEl.querySelectorAll('[data-rg]').forEach((b) => b.addEventListener('pointerdown', (e) => {
      e.preventDefault(); e.stopPropagation(); b.classList.add('on'); setTimeout(() => b.classList.remove('on'), 160); rgToggle(b.dataset.rg);
    }, { passive: false }));
  }
  const r = rectOf('shift'), n = (W.range ? 1 : 0) + (W.split ? 1 : 0);
  const w = Math.min(54, r.w * .26), h = Math.min(r.h - 8, n * 52 + (n - 1) * 6);
  Object.assign(rgEl.style, { left: (r.l - w + 2) + 'px', top: (r.t + (r.h - h) / 2) + 'px', width: w + 'px', height: h + 'px' });
  rgUi();
}
function findSlot(g) {
  if (!H || g === 0) return null;
  for (let i = 0; i < H.cols.length; i++) { if (H.cols[i][0] === g) return { i, top: true }; if (H.cols[i][1] === g) return { i, top: false }; }
  return null;
}
function placeKnob() { const k = shiftEl.querySelector('.sh-knob'); if (k && H) k.style.transform = `translate(${H.kx}px,${H.ky}px)`; }
// Parmağı kılavuz çizgilerine iz düşür: topuz yalnızca kalıp içinde gezer
function projectH(lx, ly) {
  const { xs, yT, yB, yM, cols } = H;
  let best = { x: clamp(lx, xs[0], xs[xs.length - 1]), y: yM, d: Math.abs(ly - yM) + 0.0001 };
  cols.forEach((c, i) => {
    const top = c[0] !== null ? yT : yM, bot = c[1] !== null ? yB : yM;
    const y = clamp(ly, top, bot), d = Math.hypot(lx - xs[i], ly - y);
    if (d < best.d) best = { x: xs[i], y, d };
  });
  return best;
}
function hGearAt(x, y) {
  const { xs, yT, yB, yM, cols } = H;
  const i = xs.indexOf(x); if (i < 0) return 0;
  const tr = (yM - y) / (yM - yT), br = (y - yM) / (yB - yM);
  const need = H.eng !== null ? 0.38 : 0.55;           // içeri girmek zor, çıkmak kolay (titremeyi önler)
  if (tr > need && cols[i][0] !== null) return cols[i][0];
  if (br > need && cols[i][1] !== null) return cols[i][1];
  return 0;
}
function renderAuto() {
  shiftEl.classList.add('auto');
  const w = shiftEl.clientWidth || 200, h = shiftEl.clientHeight || 80;
  const px = Math.min(34, w * .12), xs = [0, 1, 2, 3].map((i) => px + i * (w - 2 * px) / 3), y = h * .62;
  A = { y, xs, kx: xs[S.auto], pid: null };
  const d = `M${xs[0]} ${y}H${xs[3]}`;
  let body = `<path class="slot0" d="${d}"/><path class="slot" d="${d}"/><path class="slot2" d="${d}"/>`;
  'PRND'.split('').forEach((Lt, i) => { body += `<g class="gl" data-g="${i}"><circle cx="${xs[i]}" cy="${h * .2}" r="9"/><text x="${xs[i]}" y="${h * .2}">${Lt}</text></g><circle cx="${xs[i]}" cy="${y}" r="2.2" fill="rgba(255,255,255,.3)"/>`; });
  shiftEl.innerHTML = svgGate(w, h, body) + '<i class="sh-knob snap"></i>';
  placeAuto(); updateGearUi();
}
function placeAuto() { const k = shiftEl.querySelector('.sh-knob'); if (k && A) k.style.transform = `translate(${A.kx}px,${A.y}px)`; }
function shiftLocal(e) { const r = shiftEl.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
// Topuz parmağı göreceli izler (dokunulan yere ATLAMAZ) ve yalnızca kanal içinde kayar:
// boş sırada yatay gezer, dikey hareket olunca en yakın sütuna mıknatıs gibi çekilip vitese girer.
function walkH(dx, dy) {
  const { xs, yT, yB, yM, cols } = H;
  const steps = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 2));
  const sx = dx / steps, sy = dy / steps;
  for (let k = 0; k < steps; k++) {
    const onRail = Math.abs(H.ky - yM) < .5;
    let ci = 0; xs.forEach((x, i) => { if (Math.abs(x - H.kx) < Math.abs(xs[ci] - H.kx)) ci = i; });
    const col = cols[ci], top = col[0] !== null ? yT : yM, bot = col[1] !== null ? yB : yM;
    if (onRail) {
      const dist = xs[ci] - H.kx;
      const vertical = Math.abs(sy) > Math.abs(sx) * .7 && ((sy < 0 && col[0] !== null) || (sy > 0 && col[1] !== null));
      if (vertical && Math.abs(dist) < 34) {
        if (Math.abs(dist) > .6) H.kx += Math.sign(dist) * Math.min(Math.abs(dist), Math.abs(sy) * 1.4 + .6);
        else { H.kx = xs[ci]; H.ky = clamp(H.ky + sy, top, bot); }
      } else {
        H.kx = clamp(H.kx + sx, xs[0], xs[xs.length - 1]); H.ky = yM;
      }
    } else {
      H.kx = xs[ci];
      const ny = clamp(H.ky + sy, top, bot);
      H.ky = (H.ky - yM) * (ny - yM) < 0 ? yM : ny;   // boş sırayı geçince orada durur
    }
  }
}
function moveShift(e) {
  const [lx, ly] = shiftLocal(e);
  const st = H || A;
  const dx = lx - (st.lx ?? lx), dy = ly - (st.ly ?? ly);
  st.lx = lx; st.ly = ly;
  if (H) {
    walkH(dx, dy);
    const g = Math.abs(H.ky - H.yM) < .5 ? 0 : hGearAt(H.kx, H.ky);
    H.eng = g || null;
    placeKnob();
    preGear(g);                                      // sürüklerken oyuna HİÇBİR ŞEY gitmez: yalnız hedef gösterilir
  } else if (A) {
    A.kx = clamp(A.kx + dx, A.xs[0], A.xs[3]);
    placeAuto();
    preGear(autoAt());
  }
}
function autoAt() { let bi = 0; A.xs.forEach((x, i) => { if (Math.abs(x - A.kx) < Math.abs(A.xs[bi] - A.kx)) bi = i; }); return bi; }
function preGear(g) {
  shiftEl.querySelectorAll('svg.gate [data-g]').forEach((x) => x.classList.toggle('pre', x.dataset.g === String(g) && String(g) !== String(autoMode() ? S.auto : S.gear)));
  shiftEl.classList.toggle('moving', true);
}
shiftEl.addEventListener('pointerdown', (e) => {
  const st = H || A; if (!st) return;
  e.preventDefault(); e.stopPropagation();
  const k = shiftEl.querySelector('.sh-knob'); if (k) { k.classList.remove('snap'); k.classList.add('drag'); }
  st.pid = e.pointerId;
  const [lx, ly] = shiftLocal(e); st.lx = lx; st.ly = ly;   // başlangıç: topuz yerinde kalır
  try { shiftEl.setPointerCapture(e.pointerId); } catch {}
}, { passive: false });
shiftEl.addEventListener('pointermove', (e) => {
  const st = H || A; if (!st || e.pointerId !== st.pid) return;
  e.preventDefault(); e.stopPropagation(); moveShift(e);
}, { passive: false });
const shiftUp = (e) => {
  const st = H || A; if (!st || e.pointerId !== st.pid) return;
  st.pid = null;
  const k = shiftEl.querySelector('.sh-knob'); if (k) { k.classList.remove('drag'); k.classList.add('snap'); }
  shiftEl.classList.remove('moving');
  shiftEl.querySelectorAll('svg.gate .pre').forEach((x) => x.classList.remove('pre'));
  // bırakılan nokta hedef vitestir: vites ancak şimdi (tek sefer) gönderilir
  if (H) setGear(Math.abs(H.ky - H.yM) < .5 ? 0 : hGearAt(H.kx, H.ky));
  else if (A) setGear(autoAt());
  if (H) {
    H.eng = null;
    const at = findSlot(S.gear);
    if (at) { H.kx = H.xs[at.i]; H.ky = at.top ? H.yT : H.yB; } else H.ky = H.yM;
    placeKnob();
  } else if (A) { A.kx = A.xs[S.auto]; placeAuto(); }
};
shiftEl.addEventListener('pointerup', shiftUp);
shiftEl.addEventListener('pointercancel', shiftUp);

// ------------------------------------------------------------------ yerleştirme
const ui = $('#wheelui');
function baseOf(id) { return id === 'shift' ? shiftBase() : ITEMS[id].base; }
function visible(id) {
  const l = L[id]; if (!l || !l.on) return false;
  if (id === 'clutch') return !autoMode() && W.clutch;
  if (id === 'padL' || id === 'padR') return !autoMode() && W.shift === 'seq';
  return true;
}
function rectOf(id, l = L[id]) {
  const cw = items.clientWidth, ch = items.clientHeight, b = baseOf(id);
  const w = b[0] * ch * l.s, h = b[1] * ch * l.s;
  const x = clamp(l.x * cw, w / 2, cw - w / 2), y = clamp(l.y * ch, h / 2, ch - h / 2);
  return { l: x - w / 2, t: y - h / 2, w, h, r: x + w / 2, b: y + h / 2 };
}
function overlaps(id, l) {
  const a = rectOf(id, l), pad = 3;
  for (const k of Object.keys(L)) {
    if (k === id || !visible(k)) continue;
    const b = rectOf(k);
    if (a.l < b.r - pad && a.r > b.l + pad && a.t < b.b - pad && a.b > b.t + pad) return true;
  }
  // ayarlar düğmesi (sol üst, sabit)
  const m = $('#wh-menu');
  if (m) { const mr = { r: m.offsetLeft + m.offsetWidth + 4, b: m.offsetTop + m.offsetHeight + 4 }; if (a.l < mr.r && a.t < mr.b) return true; }
  return false;
}
function findFree(id) {
  const l = L[id];
  for (let y = .12; y <= .92; y += .04) for (let x = .06; x <= .95; x += .025) { if (!overlaps(id, { ...l, x, y })) { l.x = +x.toFixed(3); l.y = +y.toFixed(3); return true; } }
  return false;
}
function place() {
  const ch = items.clientHeight;
  if (!ch) return;
  items.style.setProperty('--wu', (ch / 100).toFixed(2) + 'px');
  for (const id of Object.keys(L)) {
    const el = items.querySelector(`[data-wid="${id}"]`); if (!el) continue;
    const vis = visible(id);
    el.classList.toggle('off', !vis);
    if (!vis) continue;
    const r = rectOf(id);
    // gösterge üst kenardaysa ekranın en üstüne yapışır (her telefonda: üst boşluk ne olursa olsun)
    let pt = '';
    if (id === 'dash' && r.t < 2) { const off = Math.max(0, items.getBoundingClientRect().top); r.t -= off; r.h += off; pt = off + 'px'; }
    if (id === 'dash') el.style.paddingTop = pt;
    Object.assign(el.style, { left: r.l + 'px', top: r.t + 'px', width: r.w + 'px', height: r.h + 'px' });
    el.style.setProperty('--s', L[id].s);
  }
}
function layoutAll() { place(); renderShift(); placeRg(); }

// ------------------------------------------------------------------ düzenleyici
let sel = null, drag = null;
const wedit = $('#wedit');
function selectItem(id) {
  sel = id;
  items.querySelectorAll('.wi').forEach((e) => e.classList.toggle('sel', e.dataset.wid === id));
  $('#we-name').textContent = id ? ITEMS[id].name : 'Bir öğeye dokunun, sürükleyin';
  $('#we-pct').textContent = id ? Math.round(L[id].s * 100) + '%' : '—';
  if (id) { const r = rectOf(id); wedit.classList.toggle('low', r.t < 56 && r.b < items.clientHeight - 70); }
}
function startEdit() {
  C.closeSettings(); release(); editing = true; placeRg();
  ui.classList.add('editing'); wedit.hidden = false; selectItem(null);
}
function endEdit() {
  editing = false; ui.classList.remove('editing'); wedit.hidden = true;
  items.querySelectorAll('.wi').forEach((e) => e.classList.remove('sel', 'bad'));
  saveL(); layoutAll();
}
items.addEventListener('pointerdown', (e) => {
  if (!editing) return;
  e.preventDefault(); e.stopPropagation();
  const el = e.target.closest('.wi'); if (!el) { selectItem(null); return; }
  const id = el.dataset.wid; selectItem(id);
  const r = items.getBoundingClientRect();
  drag = { id, pid: e.pointerId, dx: e.clientX - r.left - L[id].x * items.clientWidth, dy: e.clientY - r.top - L[id].y * items.clientHeight, orig: { ...L[id] } };
  try { items.setPointerCapture(e.pointerId); } catch {}
}, { capture: true, passive: false });
items.addEventListener('pointermove', (e) => {
  if (!editing || !drag || e.pointerId !== drag.pid) return;
  e.preventDefault(); e.stopPropagation();
  const r = items.getBoundingClientRect(), id = drag.id;
  L[id].x = clamp((e.clientX - r.left - drag.dx) / items.clientWidth, 0, 1);
  L[id].y = clamp((e.clientY - r.top - drag.dy) / items.clientHeight, 0, 1);
  // kenara taşmayı engelle (görünen konumla eşitle)
  const rr = rectOf(id); L[id].x = (rr.l + rr.w / 2) / items.clientWidth; L[id].y = (rr.t + rr.h / 2) / items.clientHeight;
  place();
  items.querySelector(`[data-wid="${id}"]`).classList.toggle('bad', overlaps(id, L[id]));
}, { capture: true, passive: false });
const dragEnd = (e) => {
  if (!editing || !drag || e.pointerId !== drag.pid) return;
  e.stopPropagation();
  const id = drag.id;
  if (overlaps(id, L[id])) { L[id] = drag.orig; C.toastMsg('Öğeler üst üste binemez'); }
  items.querySelector(`[data-wid="${id}"]`).classList.remove('bad');
  drag = null; place(); if (id === 'shift') renderShift(); saveL(); selectItem(id);
};
items.addEventListener('pointerup', dragEnd, { capture: true });
items.addEventListener('pointercancel', dragEnd, { capture: true });
function resizeSel(d) {
  if (!sel) return;
  const l = L[sel], old = l.s;
  l.s = +clamp(l.s + d, .5, 1.8).toFixed(2);
  if (overlaps(sel, l)) { l.s = old; C.toastMsg('Bu boyutta başka bir öğeye çarpıyor: önce taşıyın'); }
  place(); if (sel === 'shift' || sel === 'wheel') renderShift(); saveL(); selectItem(sel);
}
const tapBtn = (id, fn) => { const b = $(id); b.addEventListener('pointerdown', (e) => e.stopPropagation()); b.addEventListener('pointerup', (e) => { e.stopPropagation(); fn(); }); };
tapBtn('#we-minus', () => resizeSel(-.1));
tapBtn('#we-plus', () => resizeSel(.1));
tapBtn('#we-hide', () => { if (!sel) return; L[sel].on = false; saveL(); selectItem(null); layoutAll(); C.toastMsg('Gizlendi · Ayarlar → Tuşlar’dan geri açabilirsiniz'); });
tapBtn('#we-reset', () => { L = copyL(DEF_L); saveL(); selectItem(null); layoutAll(); });
tapBtn('#we-done', endEdit);
function mirror() { for (const k of Object.keys(L)) L[k].x = +(1 - L[k].x).toFixed(3); saveL(); layoutAll(); }

// ------------------------------------------------------------------ görünüm
function applyLook() {
  document.body.classList.toggle('wh-auto', autoMode());
  document.body.classList.toggle('wh-noclutch', !W.clutch);
  for (const k of Object.keys(ped)) ped[k].el.classList.toggle('digital', W[k + 'Mode'] === 'digital');
  applyLogo();
}
function applyLogo() {
  let v = 'none';
  const tp = 'url("hub-logo.svg")';
  if (W.logo === 'tactpad') v = tp;
  else if (W.logo === 'custom') { const d = C.store.get('wlogo', null); v = d ? `url("${d}")` : tp; }
  else if (W.logo === 'theme') {
    const cs = getComputedStyle(document.body);
    const em = cs.getPropertyValue('--emblem').trim();
    v = em && em.includes('url(') ? 'var(--emblem)' : tp;
  }
  // marka direksiyon temasında göbek logosu temadan gelir (krom maske veya renkli logo)
  const brand = getComputedStyle(document.body).getPropertyValue('--wh-art').trim();
  ui.classList.toggle('wl-theme', W.logo === 'theme' && !!brand && brand !== 'none');
  ui.style.setProperty('--wlogo', v);
  applyAnchor(brand && brand !== 'none');
  const pv = $('#wlogo-prev'); const d = C.store.get('wlogo', null); if (pv) pv.style.setProperty('--wlogo-c', d ? `url("${d}")` : 'none');
}
// Dönme merkezi ve logo yuvası: tema listesindeki ölçülerle SATIR İÇİ uygulanır.
// (Telefonda eski bir tema paketi kalsa bile logo kendi yuvasına oturur.)
const TP_ANCH = { 'wr-x': '0%', 'wr-y': '1.41%', 'wr-k': '1.0281', 'wl-x': '0%', 'wl-y': '0%', 'wl-d': '26.44%', 'wl-size': '62%' };
function applyAnchor(brand) {
  const th = document.body.dataset.th;
  const a = (C.anchor && C.anchor(th)) || (th === 'tactpad' || !brand ? TP_ANCH : null);
  const logo = $('#wh-logo'), rb = $('#wh-rot');
  if (!a) { for (const e of [logo, rb]) e.removeAttribute('style'); return; }
  const n = (k) => parseFloat(a[k]) || 0, k = n('wr-k') || 1, d = n('wl-d');
  Object.assign(rb.style, { inset: 'auto', left: `${50 + n('wr-x') - k * 50}%`, top: `${50 + n('wr-y') - k * 50}%`, width: `${k * 100}%`, height: `${k * 100}%` });
  Object.assign(logo.style, { left: `${50 + n('wl-x')}%`, top: `${50 + n('wl-y')}%`, width: `${d}%`, height: `${d}%`, margin: `${-d / 2}% 0 0 ${-d / 2}%` });
  if (ui.classList.contains('wl-theme')) { logo.style.backgroundSize = a['wl-size']; logo.style.webkitMaskSize = a['wl-size']; logo.style.maskSize = a['wl-size']; }
  else { logo.style.backgroundSize = ''; logo.style.webkitMaskSize = ''; logo.style.maskSize = ''; }
}
new MutationObserver(() => applyLogo()).observe(document.body, { attributes: true, attributeFilter: ['data-th'] });
let hintT = null;
function hint(t) { const h = $('#wh-hint'); h.textContent = t; h.style.opacity = 1; clearTimeout(hintT); hintT = setTimeout(() => { h.style.opacity = 0; }, 2600); }

// ------------------------------------------------------------------ çizim döngüsü
const shadeIn = $('#wh-shade-in');
const rot = $('#wh-rot'), sbar = $('#wh-sbar'), sdeg = $('#wh-sdeg');
const pctEls = {}; for (const k of Object.keys(ped)) pctEls[k] = { fill: ped[k].el.querySelector('.wp-fill'), pct: ped[k].el.querySelector('.wp-pct'), last: -1 };
const dashEl = document.querySelector('[data-wid="dash"]');
const CENTER = { off: 0, slow: 2.2, normal: 5, fast: 10 };
function loop(t) {
  raf = 0;
  if (!active || C.mode !== 'wheel') return;
  const dt = Math.min(0.05, (t - (lastT || t)) / 1000); lastT = t;
  if (touch.pid === null && touch.deg !== 0) {
    const k = CENTER[W.center] || 0;
    if (k) { touch.deg *= Math.exp(-k * dt); if (Math.abs(touch.deg) < 0.3) touch.deg = 0; }
  }
  S.steer = shape(clamp(touch.deg / (W.touchRange / 2), -1, 1));
  // hız duyarlı direksiyon: oyundan gelen hıza göre (120 km/h'de en fazla) hassasiyet azalır
  const T = TEL();
  if (T && W.speedSens > 0) S.steer *= 1 - (W.speedSens / 100) * clamp((T.speed || 0) / 120, 0, 1);
  const lock = Math.abs(S.steer) > .985;
  if (lock && !touch.lastLock) hap(8);                 // tam dönüşte küçük tık (Android)
  touch.lastLock = lock;
  if (dashEl && dashEl.classList.contains('tel') && !TEL()) cluster(null);
  for (const k of Object.keys(ped)) {
    const p = ped[k];
    if (W[k + 'Mode'] === 'digital') {
      const step = W.pedRamp > 0 ? dt * 1000 / W.pedRamp : 1;
      const dn = W.pedRamp > 0 ? dt * 1000 / (W.pedRamp * .6) : 1;
      p.v = p.target > p.v ? Math.min(p.target, p.v + step) : Math.max(p.target, p.v - dn);
    } else pedFall(p);
    p.el.classList.toggle('fall', p.pid === null && p.v > 0);
    const e = pctEls[k], q = Math.round(p.v * 100);
    p.el.style.setProperty('--v', p.v.toFixed(3));
    if (q !== e.last) { e.last = q; e.pct.textContent = q; }
  }
  // Döndür: ekrandaki direksiyon parmağı birebir izler · Kaydır: ayarlanan görsel dönüş
  const vis = W.steer === 'touch' ? touch.deg : S.steer * W.disp / 2;
  rot.style.transform = `rotate(${vis.toFixed(2)}deg)`;
  shadeIn.style.transform = `rotate(${(-vis).toFixed(2)}deg)`;   // ışık sabit kalır, direksiyon döner
  const w = Math.abs(S.steer) * 50;
  sbar.style.left = S.steer < 0 ? (50 - w) + '%' : '50%'; sbar.style.width = w + '%';
  sdeg.textContent = Math.round(S.steer * 100) + '%';
  raf = requestAnimationFrame(loop);
}
function startLoop() { if (!raf) { lastT = 0; raf = requestAnimationFrame(loop); } }

// ------------------------------------------------------------------ yaşam döngüsü
function enter() {
  active = true;
  applyLook();
  requestAnimationFrame(() => { layoutAll(); updateGearUi(); });
  setTimeout(layoutAll, 350);
  hint(W.steer === 'slide' ? 'Parmağınızı direksiyon üstünde sağa-sola kaydırın' : 'Direksiyonu parmağınızla çevirin');
  startLoop();
}
function release() {
  for (const k of Object.keys(ped)) { const p = ped[k]; p.pid = null; p.v = 0; p.rel = null; p.hold = null; p.target = 0; p.el.classList.remove('on'); }
  // aç-kapa tuşları açık kalır, basılı tutulanlar bırakılır
  let keep = 0;
  ACTIONS.forEach((a, i) => { if (S.latch['a:' + a.id]) keep |= 1 << (2 + i); });
  S.btns = keep; S.hb = S.latch['a:hbrake'] ? 1 : 0; touch.pid = null;
  $$('#wheelui .on').forEach((e) => e.classList.remove('on'));
}
addEventListener('resize', () => { if (active && C.mode === 'wheel') setTimeout(layoutAll, 150); });
if ('ResizeObserver' in window) new ResizeObserver(() => { if (active && C.mode === 'wheel') layoutAll(); }).observe(items);
document.addEventListener('visibilitychange', () => { if (document.hidden) { release(); flush(); Blink.stop(); } else if (active) { startLoop(); Blink.update(); } });

// ------------------------------------------------------------------ sinyal: senkron yanıp sönme + röle sesi (tik-tak)
// Ses Web Audio ile sentezlenir (dosya yok): gerçek sinyal rölesi gibi iki farklı tıklama: "tik" (açılış) ve "tak" (kapanış).
const SFX = {
  ctx: null,
  ensure() {
    try {
      if (navigator.audioSession) navigator.audioSession.type = 'playback';   // iPhone: sessiz moddayken de çalsın
      if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
      if (this.ctx.state === 'suspended') this.ctx.resume();
    } catch {}
    return this.ctx;
  },
  click(kind) {
    if (!C.store.get('sfx', true)) return;
    const c = this.ensure(); if (!c) return;
    const t = c.currentTime + 0.005, vol = C.store.get('sfxVol', 70) / 100;
    const out = c.createGain(); out.gain.value = vol * (kind === 'tick' ? .9 : .7); out.connect(c.destination);
    // 1) metalik tık: kısa gürültü patlaması, bant geçiren filtre
    const len = Math.floor(c.sampleRate * .03), buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 6);
    const n = c.createBufferSource(); n.buffer = buf;
    const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = kind === 'tick' ? 3200 : 2100; bp.Q.value = 2.2;
    const hp = c.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 700;
    const ng = c.createGain(); ng.gain.setValueAtTime(1, t); ng.gain.exponentialRampToValueAtTime(.001, t + .028);
    n.connect(bp); bp.connect(hp); hp.connect(ng); ng.connect(out); n.start(t); n.stop(t + .04);
    // 2) rölenin gövdesi: kısa, alçak "tok"
    const o = c.createOscillator(); o.type = 'triangle';
    o.frequency.setValueAtTime(kind === 'tick' ? 1650 : 1180, t); o.frequency.exponentialRampToValueAtTime(kind === 'tick' ? 900 : 640, t + .02);
    const og = c.createGain(); og.gain.setValueAtTime(.0001, t); og.gain.exponentialRampToValueAtTime(.35, t + .002); og.gain.exponentialRampToValueAtTime(.0001, t + .035);
    o.connect(og); og.connect(out); o.start(t); o.stop(t + .05);
    const lo = c.createOscillator(); lo.type = 'sine'; lo.frequency.value = kind === 'tick' ? 190 : 150;
    const lg = c.createGain(); lg.gain.setValueAtTime(.0001, t); lg.gain.exponentialRampToValueAtTime(.45, t + .003); lg.gain.exponentialRampToValueAtTime(.0001, t + .05);
    lo.connect(lg); lg.connect(out); lo.start(t); lo.stop(t + .06);
  },
};
const Blink = {
  timer: null, on: false, period: 750,
  ids() { return ['a:indL', 'a:indR', 'a:hazard'].filter((k) => S.vis[k]); },
  els() { return this.ids().map((k) => items.querySelector(`[data-wid="${k}"]`)).filter(Boolean); },
  phase(on) {
    this.on = on;
    const hz = !!S.vis['a:hazard'];
    for (const k of ['a:indL', 'a:indR', 'a:hazard']) { const e = items.querySelector(`[data-wid="${k}"]`); if (e) e.classList.toggle('blink-on', on && (!!S.vis[k] || (hz && k !== 'a:hazard'))); }
    SFX.click(on ? 'tick' : 'tock');
  },
  ext: false,                                       // telemetri: oyunun sinyal ışığı ne zaman yanarsa o an
  external(on) { this.ext = true; clearInterval(this.timer); this.timer = null; if (on !== this.on) this.phase(on); },
  update() {
    if (this.ext && TEL()) return;
    if (!this.ids().length || C.mode !== 'wheel') return this.stop();
    if (this.timer) return;
    SFX.ensure();
    this.phase(true);
    let on = true;
    this.timer = setInterval(() => { if (!this.ids().length || C.mode !== 'wheel' || document.hidden) return this.stop(); on = !on; this.phase(on); }, this.period / 2);
  },
  stop() {
    clearInterval(this.timer); this.timer = null; this.on = false;
    items.querySelectorAll('.blink-on').forEach((e) => e.classList.remove('blink-on'));
  },
};
window.TPW_SFX = SFX;
// ayarlar: Performans → Ses efektleri
(() => {
  const sw = document.getElementById('o-sfx'), vol = document.getElementById('o-sfxvol'), v = document.getElementById('o-sfxvol-v'), tb = document.getElementById('o-sfxtest');
  if (!sw) return;
  const sync = () => { sw.checked = C.store.get('sfx', true); vol.value = C.store.get('sfxVol', 70); v.textContent = '%' + vol.value; vol.disabled = !sw.checked; };
  sync();
  sw.addEventListener('change', () => { C.store.set('sfx', sw.checked); sync(); if (sw.checked) SFX.click('tick'); });
  vol.addEventListener('input', () => { C.store.set('sfxVol', +vol.value); sync(); });
  vol.addEventListener('change', () => SFX.click('tick'));
  tb.addEventListener('click', () => { SFX.click('tick'); setTimeout(() => SFX.click('tock'), 375); setTimeout(() => SFX.click('tick'), 750); setTimeout(() => SFX.click('tock'), 1125); });
})();

// iPhone: kol ekranı dokunmaları "click"e çevirmez → pointerup kullanılır
tapBtn('#wh-menu', () => { if (!editing) C.openSettings(); });   // ayarlar en son kalınan sekmeden açılır
$('#wh-center').addEventListener('pointerdown', (e) => { if (!editing) { e.stopPropagation(); } });
$('#wh-center').addEventListener('pointerup', (e) => { if (!editing) { e.stopPropagation(); calibrate(); } });

// Bağlantı durumu: koldaki göstergeyi aynala
const stTxt = $('#status-txt'), menuBtn = $('#menu');
function status() {
  $('#wh-st').textContent = stTxt ? stTxt.textContent : '';
  const m = $('#wh-menu');
  m.classList.toggle('ok', !!(menuBtn && menuBtn.classList.contains('ok')));
  m.classList.toggle('bad', !!(menuBtn && menuBtn.classList.contains('bad')));
}
if (stTxt) new MutationObserver(status).observe(stTxt, { childList: true, characterData: true, subtree: true });
if (menuBtn) new MutationObserver(status).observe(menuBtn, { attributes: true, attributeFilter: ['class'] });

let lastBackend = '';
function onMode(m) {
  if (m.m !== 'wheel' || m.backend === lastBackend) return;
  lastBackend = m.backend;
  if (m.backend === 'vjoy') C.toastMsg('Bilgisayar direksiyon setini görüyor (vJoy)', 2600);
  else if (m.backend === 'x360') C.toastMsg('vJoy kurulu değil: direksiyon şimdilik Xbox kolu olarak çalışıyor. PC panelinden vJoy\'u kurun.', 6000);
  else C.toastMsg('Bilgisayarda sanal sürücü yok: PC panelinden vJoy\'u kurun', 6000);
}

// ------------------------------------------------------------------ canlı telemetri (PC → telefon) ve oyun algılama
let tel = null, telT = 0, game = null;
const TEL = () => (tel && performance.now() - telT < 1500 ? tel : null);
function onTel(m) {
  tel = m; telT = performance.now();
  // oyundaki gerçek durumları tuş ışıklarına uygula (telefon ile oyun hiç kopmaz)
  setVis('a:hbrake', !!m.pb); S.hb = 0;
  if ('eng' in m) setVis('a:engine', !!m.eng);
  if ('lo' in m) setVis('a:lights', !!(m.lo || m.park));
  if ('hi' in m) { setVis('a:highbeam', !!m.hi); const lb = elOf('a:lights'); if (lb) lb.classList.toggle('hb', !!m.hi); }
  if ('cc' in m) setVis('a:cruise', !!m.cc);
  if ('wip' in m) setVis('a:wiper', !!m.wip);
  if ('hz' in m) {
    hazardUi(!!m.hz);
    setVis('a:indL', !m.hz && !!m.bl); setVis('a:indR', !m.hz && !!m.br);
    const any = m.hz || m.bl || m.br;
    if (any) Blink.external(!!(m.blOn || m.brOn)); else { Blink.ext = false; Blink.stop(); }
  }
  // vites ve hız göstergesi
  const g = $('#wh-gear');
  if (g && 'gear' in m) { g.textContent = m.gear < 0 ? 'R' + (m.gear < -1 ? -m.gear : '') : m.gear === 0 ? 'N' : String(m.gear); g.classList.add('live'); }
  cluster(m);
}
// üst orta gösterge: oyundan gelen hız, devir, hız sınırı, sabitleyici, yakıt
const RPM_N = 16;
function cluster(m) {
  const d = elOf('dash'); if (!d) return;
  d.classList.toggle('tel', !!m);
  if (!m) return;
  const sp = $('#wh-speed b'); if (sp) sp.textContent = Math.round(m.speed || 0);
  const seg = $('#wh-rpmseg');
  if (seg && seg.children.length !== RPM_N) seg.innerHTML = '<i></i>'.repeat(RPM_N);
  const r = clamp((m.rpm || 0) / (m.rmax || 3000), 0, 1), lit = Math.round(r * RPM_N);
  if (seg && seg._lit !== lit) { seg._lit = lit; [...seg.children].forEach((x, i) => x.classList.toggle('on', i < lit)); seg.classList.toggle('redline', r > .9); }
  const rn = $('#wh-rpmn'); if (rn) rn.textContent = Math.round(m.rpm || 0);
  const lim = $('#wh-lim'); if (lim) { const v = m.limit || 0; lim.hidden = !(v > 0); lim.textContent = v; lim.classList.toggle('over', v > 0 && (m.speed || 0) > v + 2); }
  const cc = $('#wh-cc'); if (cc) { cc.hidden = !(m.cc && m.ccs > 0); cc.textContent = m.ccs || 0; }
  const fu = $('#wh-fuel');
  if (fu) { const f = m.fuel; fu.hidden = f == null; if (f != null) { fu.querySelector('i').style.setProperty('--f', f / 100); fu.querySelector('span').textContent = f + '%'; fu.classList.toggle('low', f < 15); } }
}
function onGame(m) {
  game = m.id ? m : null;
  const st = $('#wgame-live');
  if (st) st.innerHTML = game ? `<b>${game.name}</b> çalışıyor · ${m.tel ? '<span class="ok">canlı veri akıyor</span>' : '<span>canlı veri bekleniyor</span>'}` : 'Oyun algılanmadı';
  if (!game) { tel = null; cluster(null); const g = $('#wh-gear'); if (g) g.classList.remove('live'); updateGearUi(); return; }
  if (!W.autoGame) return;
  const prof = { ets2: 'ets2', ats: 'ets2', ac: 'ac', acc: 'ac' }[game.id];
  if (prof && W.game !== prof) { W.game = prof; Object.assign(W, (GAME[prof] || {}).set || {}); save(); applyLook(); refresh(); }
}

// ------------------------------------------------------------------ ayarlar sayfası
const FMT = {
  slideDist: (v) => '%' + v, speedSens: (v) => (v ? '%' + v : 'kapalı'), touchRange: (v) => v + '°', dz: (v) => '%' + v, lin: (v) => '%' + v, disp: (v) => v + '°',
  pedLo: (v) => '%' + v, pedHi: (v) => '%' + v, pedRamp: (v) => v + ' ms',
};
// ------------------------------------------------------------------ oyun profili ve bağlama yardımcısı
const GAME = {
  ets2: { set: { autoPulse: true, hOut: 'buttons' }, tip: () => autoMode()
    ? `ETS2 otomatik şanzımanda <b>D</b> ve <b>R</b>, oyuna <span class="k">Vites yükselt</span> / <span class="k">Vites düşür</span> olarak gider. Oyunda <b>Seçenekler → Kontroller</b>'de bu ikisini <b>Oyuna bağla</b> sayfasından bağlayın (Düğme 1 ve 2). Oyunda şanzıman: <b>Otomatik</b>.`
    : W.shift === 'h' && W.hOut === 'seq'
      ? `H kolunu çektikçe oyuna gereken kadar <span class="k">Vites yükselt</span> / <span class="k">Vites düşür</span> gider. Oyunda şanzıman <b>Sıralı</b>, Düğme 1 ve 2'yi bağlayın.`
      : W.shift === 'h' ? `Oyunda şanzımanı <b>H-Shifter</b> yapın ve her vitesi <b>Oyuna bağla</b> sayfasından bağlayın (Düğme 3–10). Topuzu bıraktığınız an vites oyuna gider; debriyajı <b>X Rot</b> ekseni olarak bağlayın.` + (W.range || W.split ? `<br><b>Aktarmalı:</b> oyunda H-shifter düzenini <b>aktarmalı</b> (range/splitter) seçin; ${W.range ? '<span class="k">Range</span> = Düğme 29' : ''}${W.range && W.split ? ', ' : ''}${W.split ? '<span class="k">Splitter</span> = Düğme 30' : ''}.` : '')
        : `Oyunda şanzıman <b>Sıralı</b>; <span class="k">+</span> ve <span class="k">−</span> için Düğme 1 ve 2'yi bağlayın.` },
  ac: { set: { autoPulse: false, hOut: 'buttons', gearbox: 'manual' }, tip: () => W.shift === 'h'
    ? `Assetto Corsa'da <b>Kontroller → Shifter</b> bölümünde her vitesi <b>Oyuna bağla</b> sayfasından bağlayın (Düğme 3–10). Debriyajı <b>X Rot</b> ekseni olarak bağlayın.`
    : `Assetto Corsa'da <b>Gear up / Gear down</b> için Düğme 1 ve 2'yi bağlayın.` },
  other: { set: {}, tip: () => `Oyunun kontrol ayarlarında her işlevi <b>Oyuna bağla</b> sayfasından tek tek bağlayın.` },
};
function gameTip() {
  const el = $('#wgame-tip'); if (!el) return;
  const g = GAME[W.game] || GAME.other;
  const ptxt = autoMode() ? `<br>Telefondaki <b>P R N D</b> oyunda: ${W.autoPulse ? 'N→D = vites yükselt, N→R = vites düşür' : 'yalnızca Düğme 11–14 (oyunun desteklemesi gerekir)'}.` : '';
  el.innerHTML = g.tip() + ptxt + `<br><button type="button" class="btn-ghost sm" id="wgo-bind">Oyuna bağla sayfasını aç</button>`;
  const b = $('#wgo-bind'); if (b) b.addEventListener('click', () => C.openSettings('wbind'));
}
const BIND = [
  { h: 'Eksenler', rows: [['X', 'Direksiyon', 'Sağa-sola tam çevirir', { k: 'axis', a: 'x' }], ['Y', 'Gaz', 'Sonuna kadar basar', { k: 'axis', a: 'y' }], ['Z', 'Fren', 'Sonuna kadar basar', { k: 'axis', a: 'z' }], ['XR', 'Debriyaj', 'X Rot ekseni', { k: 'axis', a: 'rx' }], ['YR', 'El freni ekseni', 'Y Rot ekseni', { k: 'axis', a: 'ry' }]] },
  { h: 'Vites', rows: [['1', 'Vites yükselt', '+ / D', { k: 'btn', n: 1 }], ['2', 'Vites düşür', '− / R', { k: 'btn', n: 2 }],
    ...[1, 2, 3, 4, 5, 6, 7].map((g) => [String(g + 2), g + '. vites', 'H kalıbı', { k: 'btn', n: g + 2 }]), ['10', 'Geri vites', 'H kalıbı', { k: 'btn', n: 10 }],
    ...['P', 'R', 'N', 'D'].map((x, i) => [String(11 + i), 'Otomatik ' + x, 'P R N D', { k: 'btn', n: 11 + i }])] },
  { h: 'Tuşlar', rows: ACTIONS.map((a, i) => [String(15 + i), a.name, '', { k: 'btn', n: 15 + i }]) },
];
function renderBind() {
  const box = $('#bind-list'); if (!box) return;
  box.innerHTML = BIND.map((g) => `<div class="bind-g"><h3>${g.h}</h3><div class="group">` + g.rows.map((r, i) =>
    `<div class="brow"><span class="bk">${r[0]}</span><div><b>${r[1]}</b><small>${r[2] || ('Düğme ' + r[3].n)}</small></div><button type="button" data-bind='${JSON.stringify(r[3])}'>Gönder</button></div>`).join('') + '</div></div>').join('');
}
const bl = $('#bind-list');
if (bl) bl.addEventListener('click', (e) => {
  const b = e.target.closest('[data-bind]'); if (!b) return;
  const l = C.link;
  if (!(l && l.ready)) { C.toastMsg('Önce bilgisayara bağlanın'); return; }
  l.sendText(JSON.stringify({ t: 'wtest', ...JSON.parse(b.dataset.bind) }));
  b.classList.remove('sent'); void b.offsetWidth; b.classList.add('sent'); b.textContent = 'Gönderildi';
  setTimeout(() => { b.textContent = 'Gönder'; }, 1200);
});

const ORDER = ['wheel', 'gas', 'brake', 'clutch', 'shift', 'padL', 'padR', 'dash', 'center', ...ACTIONS.map((a) => 'a:' + a.id)];
function renderItems() {
  const box = $('#witems'); if (!box) return;
  box.innerHTML = ORDER.map((id) => {
    const it = ITEMS[id], l = L[id];
    const bv = l.beh || 'hold';
    const beh = it.act !== undefined ? `<div class="wseg wbeh" data-beh="${id}" title="Basılı: tutunca basılı · Aç-kapa: her dokunuş bir basış, ışık durumu gösterir · Kilitli: tekrar dokunana kadar basılı"><button data-v="hold" class="${bv === 'hold' ? 'on' : ''}">Basılı</button><button data-v="tap" class="${bv === 'tap' ? 'on' : ''}">Aç-kapa</button><button data-v="latch" class="${bv === 'latch' ? 'on' : ''}">Kilitli</button></div>` : '';
    return `<div class="wit ${l.on ? '' : 'dim'}" data-it="${id}"><span class="wic">${it.ic}</span>
      <div><b>${it.name}</b><small>${it.act !== undefined ? 'PC düğmesi ' + (15 + it.act) : (it.sub || '')}</small></div>
      <div class="wctl">${beh}<input type="range" min="50" max="180" step="5" value="${Math.round(l.s * 100)}" data-sz="${id}" ${l.on ? '' : 'disabled'}><span class="wsz">%${Math.round(l.s * 100)}</span><input type="checkbox" class="sw" data-on="${id}" ${l.on ? 'checked' : ''}></div></div>`;
  }).join('');
}
function renderSlots() {
  const box = $('#wslots'); if (!box) return;
  const sl = C.store.get('wslots', [null, null, null]);
  box.innerHTML = [0, 1, 2].map((i) => `<div class="wslot"><span>Düzen ${i + 1} <small>${sl[i] ? 'kayıtlı' : 'boş'}</small></span><div><button type="button" data-save="${i}">Kaydet</button><button type="button" class="go" data-load="${i}" ${sl[i] ? '' : 'disabled'}>Yükle</button></div></div>`).join('');
}
const witems = $('#witems');
if (witems) {
  witems.addEventListener('input', (e) => {
    const id = e.target.dataset.sz; if (!id) return;
    const old = L[id].s; L[id].s = +e.target.value / 100;
    if (visible(id) && overlaps(id, L[id]) && !findFreeKeep(id)) { L[id].s = old; e.target.value = Math.round(old * 100); }
    e.target.nextElementSibling.textContent = '%' + Math.round(L[id].s * 100);
    saveL(); layoutAll();
  });
  witems.addEventListener('change', (e) => {
    const id = e.target.dataset.on; if (!id) return;
    L[id].on = e.target.checked;
    if (L[id].on && visible(id) && overlaps(id, L[id]) && !findFree(id)) { L[id].on = false; C.toastMsg('Boş yer yok: önce bir öğeyi küçültün veya gizleyin'); }
    saveL(); layoutAll(); renderItems();
  });
  witems.addEventListener('click', (e) => {
    const b = e.target.closest('.wbeh button'); if (!b) return;
    const id = b.closest('.wbeh').dataset.beh; L[id].beh = b.dataset.v;
    if (b.dataset.v !== 'tap') { S.vis[id] = false; }
    if (b.dataset.v !== 'latch' && S.latch[id]) { S.latch[id] = false; const i = ITEMS[id].act; S.btns &= ~(1 << (2 + i)); if (id === 'a:hbrake') S.hb = 0; const el = items.querySelector(`[data-wid="${id}"]`); if (el) el.classList.remove('latched'); }
    saveL(); renderItems();
  });
}
function findFreeKeep(id) { const o = { ...L[id] }; if (findFree(id)) return true; L[id] = o; return false; }
const wsl = $('#wslots');
if (wsl) wsl.addEventListener('click', (e) => {
  const sl = C.store.get('wslots', [null, null, null]);
  const s = e.target.dataset.save, l = e.target.dataset.load;
  if (s !== undefined) { sl[+s] = { L: copyL(L), W: { ...W } }; C.store.set('wslots', sl); C.toastMsg(`Düzen ${+s + 1} kaydedildi`); renderSlots(); }
  else if (l !== undefined && sl[+l]) { L = Object.assign(copyL(DEF_L), copyL(sl[+l].L)); Object.assign(W, sl[+l].W || {}); save(); saveL(); applyLook(); layoutAll(); refresh(); C.toastMsg(`Düzen ${+l + 1} yüklendi`); }
});
const bind = (id, fn) => { const b = $(id); if (b) b.addEventListener('click', fn); };
bind('#w-edit', startEdit);
bind('#w-mirror', () => { mirror(); C.toastMsg('Düzen aynalandı'); });
bind('#w-reset', () => { L = copyL(DEF_L); saveL(); layoutAll(); renderItems(); C.toastMsg('Varsayılan düzen'); });

function refresh() {
  $$('.wseg[data-w]').forEach((sg) => { const v = String(W[sg.dataset.w]); sg.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.v === v)); });
  $$('input[data-w]').forEach((i) => { if (i.type === 'checkbox') i.checked = !!W[i.dataset.w]; else i.value = W[i.dataset.w]; });
  $$('[data-wv]').forEach((s) => { const k = s.dataset.wv; s.textContent = FMT[k] ? FMT[k](W[k]) : W[k]; });
  renderItems(); renderSlots(); applyLogo(); gameTip(); renderBind();
}
function changed(k) {
  if (k === 'game') Object.assign(W, (GAME[W.game] || GAME.other).set);
  save(); applyLook();
  if (['gearbox', 'shift', 'gears', 'clutch', 'game'].includes(k)) { S.gear = 0; if (autoMode()) S.auto = 0; layoutAll(); updateGearUi(); flush(); }
  if (k === 'range' || k === 'split') { S[k] = 0; layoutAll(); updateGearUi(); flush(); }
  refresh();
}
$$('.wseg[data-w]').forEach((sg) => sg.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const k = sg.dataset.w; W[k] = k === 'gears' ? +b.dataset.v : b.dataset.v; changed(k);
}));
$$('input[data-w]').forEach((i) => i.addEventListener(i.type === 'checkbox' ? 'change' : 'input', () => {
  const k = i.dataset.w; W[k] = i.type === 'checkbox' ? i.checked : +i.value; changed(k);
}));
const lf = $('#wlogo-file');
if (lf) lf.addEventListener('change', () => {
  const f = lf.files && lf.files[0]; if (!f) return;
  const img = new Image(), url = URL.createObjectURL(f);
  img.onload = () => {
    const n = 256, cv = document.createElement('canvas'); cv.width = cv.height = n;
    const g = cv.getContext('2d'), s = Math.min(n / img.width, n / img.height);
    g.drawImage(img, (n - img.width * s) / 2, (n - img.height * s) / 2, img.width * s, img.height * s);
    try { C.store.set('wlogo', cv.toDataURL('image/png')); W.logo = 'custom'; changed('logo'); C.toastMsg('Direksiyon logosu kaydedildi'); }
    catch { C.toastMsg('Logo kaydedilemedi'); }
    URL.revokeObjectURL(url);
  };
  img.src = url; lf.value = '';
});

buildActs();
window.TPW = { onTel, onGame, packet, enter, release, refresh, status, onMode, askMotion() {}, calibrate, startEdit, get state() { return { ...S, gas: ped.gas.v, brake: ped.brake.v, clutch: ped.clutch.v }; }, get L() { return L; }, W };
applyLook();
})();
