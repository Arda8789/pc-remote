/* TactPad · Direksiyon seti modu
 *
 * Telefon bilgisayara 22 baytlık tip-4 paket gönderir (bkz. pc/pcremote.py → WHEEL):
 *   direksiyon (int16), gaz / fren / debriyaj / el freni (uint16, 0..65535), tuşlar (uint32), vites, vites modu, bayraklar.
 *
 * Direksiyon:  Eğme  → yerçekimi vektörünün ekran düzlemindeki açısı (atan2), kalibrasyon açısına göre fark.
 *                       Telefon ekran düzleminde döndükçe bu açı aynı oranda değişir; eksen işaret farkları
 *                       (iOS/Android) farkı etkilemez.
 *              Dokunmatik → parmağın direksiyon merkezine göre açısal hareketi biriktirilir; bırakınca yay ile merkeze döner.
 * Pedallar:    Seviyeli → parmağın pedal içindeki yüksekliği (alt 0 → üst 1), alt ölü bölge / üst doygunluk / eğri uygulanır.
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

// ------------------------------------------------------------------ ayarlar
const DEF = {
  steer: 'tilt', tiltLock: 30, touchRange: 360, center: 'normal', dz: 2, lin: 100, smooth: 30, inv: false, disp: 270, logo: 'theme',
  gasMode: 'analog', brakeMode: 'analog', clutchMode: 'analog', gasCurve: 'lin', brakeCurve: 'soft', clutchCurve: 'lin',
  pedIn: 'abs', pedLo: 4, pedHi: 6, pedRamp: 120,
  gearbox: 'manual', shift: 'h', gears: 6, clutch: true, hOut: 'buttons', autoPulse: true, gearHap: true,
  acts: ['hbrake', 'horn', 'lights', 'indL', 'indR', 'cam', 'pause'],
  szWheel: 100, szPed: 100, szShift: 100, szBtn: 100, swap: false,
};
const W = Object.assign({}, DEF, C.store.get('wheel', {}));
const save = () => C.store.set('wheel', W);

// Sıra PC ile aynı (ACTION_NAMES): bit 2 + i
const I = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ACTIONS = [
  { id: 'hbrake', name: 'El freni', ic: I('<circle cx="12" cy="12" r="6.5"/><path d="M10 15V9h2.6a1.9 1.9 0 0 1 0 3.8H10"/><path d="M4.2 6.5a9.5 9.5 0 0 0 0 11M19.8 6.5a9.5 9.5 0 0 1 0 11"/>') },
  { id: 'horn', name: 'Korna', ic: I('<path d="M3 10v4h3l7 4V6L6 10z"/><path d="M16.5 9a4 4 0 0 1 0 6M19 6.5a7.5 7.5 0 0 1 0 11"/>') },
  { id: 'lights', name: 'Farlar', ic: I('<path d="M11 6C6 6 4 9 4 12s2 6 7 6z"/><path d="M14 8h6M14 12h6M14 16h6"/>') },
  { id: 'indL', name: 'Sol sinyal', ic: I('<path d="M11 5l-7 7 7 7v-4h8V9h-8z"/>') },
  { id: 'indR', name: 'Sağ sinyal', ic: I('<path d="M13 5l7 7-7 7v-4H5V9h8z"/>') },
  { id: 'hazard', name: 'Dörtlü', ic: I('<path d="M12 3.5l9 16H3z"/><path d="M12 9.5l3.6 6.5H8.4z"/>') },
  { id: 'engine', name: 'Motor', ic: I('<path d="M12 3v8"/><path d="M6.4 6.6a8 8 0 1 0 11.2 0"/>') },
  { id: 'cam', name: 'Kamera', ic: I('<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>') },
  { id: 'wiper', name: 'Silecek', ic: I('<path d="M3 18a9 9 0 0 1 18 0"/><path d="M12 18L6.5 9.5"/>') },
  { id: 'cruise', name: 'Hız sabitleyici', ic: I('<path d="M4 17a8 8 0 1 1 16 0"/><path d="M12 17l4-5"/><circle cx="12" cy="17" r="1.4"/>') },
  { id: 'pause', name: 'Menü', ic: I('<path d="M5 7h14M5 12h14M5 17h14"/>') },
  { id: 'ex1', name: 'Ekstra 1', ic: I('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M11 9l2-1.5V16"/>') },
  { id: 'ex2', name: 'Ekstra 2', ic: I('<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M9.5 10a2.5 2.5 0 1 1 4.3 1.8L9.5 16h5"/>') },
];

// ------------------------------------------------------------------ durum
const S = { steer: 0, hb: 0, btns: 0, gear: 0, auto: 0 };
const ped = {};
for (const k of ['gas', 'brake', 'clutch']) ped[k] = { el: null, v: 0, target: 0, pid: null, f0: 0 };
const tilt = { gx: 0, gy: 0, have: false, phi: 0, phi0: null, seen: 0, granted: false, listening: false };
const touch = { deg: 0, pid: null, lastA: 0, lastTap: 0 };
let active = false, raf = 0, lastT = 0;

const autoMode = () => W.gearbox === 'auto';
const gmode = () => (autoMode() ? 2 : W.shift === 'h' ? 1 : 0);
const clutchOn = () => !autoMode() && W.clutch;

// ------------------------------------------------------------------ paket
const buf = new ArrayBuffer(22), dv = new DataView(buf);
function packet(seq) {
  const flags = (W.autoPulse ? 1 : 0) | (W.hOut === 'seq' ? 2 : 0);
  dv.setUint8(0, 4); dv.setUint8(1, flags); dv.setUint16(2, seq, true);
  dv.setInt16(4, Math.round(clamp(S.steer, -1, 1) * 32767), true);
  dv.setUint16(6, Math.round(ped.gas.v * 65535), true);
  dv.setUint16(8, Math.round(ped.brake.v * 65535), true);
  dv.setUint16(10, clutchOn() ? Math.round(ped.clutch.v * 65535) : 0, true);
  dv.setUint16(12, S.hb ? 65535 : 0, true);
  dv.setUint32(14, S.btns >>> 0, true);
  dv.setInt8(18, autoMode() ? S.auto : S.gear);
  dv.setUint8(19, gmode());
  dv.setUint16(20, 0, true);
  return buf;
}
const flush = () => C.flush();

// ------------------------------------------------------------------ direksiyon: şekillendirme
function shape(v) {
  const s = Math.sign(v);
  let a = Math.abs(v);
  const dz = W.dz / 100;
  a = a <= dz ? 0 : (a - dz) / (1 - dz);
  a = Math.pow(Math.min(1, a), W.lin / 100);
  return s * a;
}

// Eğme: devicemotion (yerçekimi dahil ivme). 60 Hz civarı gelir.
function onMotion(e) {
  const a = e.accelerationIncludingGravity;
  if (!a || a.x == null || a.y == null) return;
  const k = 1 - clamp(W.smooth, 0, 90) / 100;
  if (!tilt.have) { tilt.gx = a.x; tilt.gy = a.y; tilt.have = true; }
  tilt.gx += k * (a.x - tilt.gx); tilt.gy += k * (a.y - tilt.gy);
  if (Math.hypot(tilt.gx, tilt.gy) < 2.2) return;     // telefon neredeyse düz: açı güvenilmez, son değer korunur
  tilt.phi = Math.atan2(tilt.gy, tilt.gx) * 180 / Math.PI;
  tilt.seen = performance.now();
  if (tilt.phi0 === null) tilt.phi0 = tilt.phi;
  if (W.steer === 'tilt' && active) {
    const deg = wrap(tilt.phi - tilt.phi0) * (W.inv ? -1 : 1);
    S.steer = shape(clamp(deg / W.tiltLock, -1, 1));
  }
}
function listenMotion() {
  if (tilt.listening) return;
  tilt.listening = true;
  addEventListener('devicemotion', onMotion);
}
function askMotion() {
  try {
    if (typeof DeviceMotionEvent !== 'undefined' && typeof DeviceMotionEvent.requestPermission === 'function') {
      DeviceMotionEvent.requestPermission().then((r) => {
        tilt.granted = r === 'granted';
        if (tilt.granted) { listenMotion(); $('#wh-perm').hidden = true; } else if (W.steer === 'tilt') $('#wh-perm').hidden = false;
      }).catch(() => { if (W.steer === 'tilt') $('#wh-perm').hidden = false; });
      return;
    }
  } catch {}
  tilt.granted = true; listenMotion();
}
function calibrate() {
  tilt.phi0 = tilt.have ? tilt.phi : null;
  touch.deg = 0; S.steer = 0;
  hint('Direksiyon ortalandı');
  if (C.cfg.hbtn) C.Hap.tap(14);
}

// Dokunmatik direksiyon
const wheelEl = $('#wh-wheel');
function angleAt(e) {
  const r = wheelEl.getBoundingClientRect();
  return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) * 180 / Math.PI;
}
wheelEl.addEventListener('pointerdown', (e) => {
  e.preventDefault(); e.stopPropagation();
  const now = performance.now();
  if (W.steer === 'tilt') {
    if (now - touch.lastTap < 320) calibrate();      // çift dokunuş = ortala
    touch.lastTap = now;
    return;
  }
  if (touch.pid !== null) return;
  touch.pid = e.pointerId; touch.lastA = angleAt(e);
  wheelEl.classList.add('grab');
  try { wheelEl.setPointerCapture(e.pointerId); } catch {}
}, { passive: false });
wheelEl.addEventListener('pointermove', (e) => {
  if (e.pointerId !== touch.pid) return;
  e.preventDefault(); e.stopPropagation();
  const a = angleAt(e), d = wrap(a - touch.lastA);
  touch.lastA = a;
  const half = W.touchRange / 2;
  touch.deg = clamp(touch.deg + d, -half, half);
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
for (const k of Object.keys(ped)) {
  const p = ped[k];
  p.el = $(`[data-ped="${k}"]`);
  p.el.addEventListener('pointerdown', (e) => {
    e.preventDefault(); e.stopPropagation();
    if (p.pid !== null) return;
    p.pid = e.pointerId;
    const r = p.el.getBoundingClientRect();
    p.f0 = clamp((r.bottom - e.clientY) / r.height, 0, 1);
    if (W[k + 'Mode'] === 'digital') p.target = 1; else p.v = pedLevel(k, e);
    p.el.classList.add('on');
    try { p.el.setPointerCapture(e.pointerId); } catch {}
    flush();
  }, { passive: false });
  p.el.addEventListener('pointermove', (e) => {
    if (e.pointerId !== p.pid) return;
    e.preventDefault(); e.stopPropagation();
    if (W[k + 'Mode'] !== 'digital') {
      const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : null;
      p.v = pedLevel(k, evs && evs.length ? evs[evs.length - 1] : e);
    }
  }, { passive: false });
  const up = (e) => {
    if (e.pointerId !== p.pid) return;
    p.pid = null; p.target = 0;
    if (W[k + 'Mode'] !== 'digital') p.v = 0;
    p.el.classList.remove('on');
    flush();
  };
  p.el.addEventListener('pointerup', up);
  p.el.addEventListener('pointercancel', up);
}

// ------------------------------------------------------------------ eylem tuşları
function renderActs() {
  const box = $('#wh-acts');
  box.innerHTML = ACTIONS.map((a, i) => (W.acts.includes(a.id) ? `<button type="button" class="wh-act" data-a="${a.id}" data-i="${i}" aria-label="${a.name}">${a.ic}</button>` : '')).join('');
  for (const b of box.querySelectorAll('.wh-act')) {
    const bit = 1 << (2 + +b.dataset.i);
    const down = (e) => {
      e.preventDefault(); e.stopPropagation();
      S.btns |= bit; if (b.dataset.a === 'hbrake') S.hb = 1;
      b.classList.add('on'); if (C.cfg.hbtn) C.Hap.tap(9); flush();
      try { b.setPointerCapture(e.pointerId); } catch {}
    };
    const up = (e) => { e.stopPropagation(); S.btns &= ~bit; if (b.dataset.a === 'hbrake') S.hb = 0; b.classList.remove('on'); flush(); };
    b.addEventListener('pointerdown', down, { passive: false });
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
  }
}

// ------------------------------------------------------------------ vites
const shiftEl = $('#wh-shift');
const gearTxt = (g) => (g < 0 ? 'R' : g === 0 ? 'N' : String(g));
function setGear(g) {
  if (autoMode()) { if (g === S.auto) return; S.auto = g; } else { if (g === S.gear) return; S.gear = g; }
  if (W.gearHap) C.Hap.tap(22);
  updateGearUi(); flush();
}
function updateGearUi() {
  const t = autoMode() ? 'PRND'[S.auto] : gearTxt(S.gear);
  $('#wh-gear').textContent = t;
  $('#wh-gmode').textContent = autoMode() ? 'OTOMATİK' : W.shift === 'h' ? `MANUEL · ${W.gears} İLERİ` : 'MANUEL · SIRALI';
  const sg = shiftEl.querySelector('.sq-gear'); if (sg) sg.textContent = t;
  shiftEl.querySelectorAll('svg.gate text').forEach((x) => x.classList.toggle('on', x.dataset.g === String(autoMode() ? S.auto : S.gear)));
  const kn = shiftEl.querySelector('.sh-knob'); if (kn) kn.textContent = t;
}
function hLayout(n) {
  if (n === 5) return [[1, 2], [3, 4], [5, -1]];
  if (n === 7) return [[1, 2], [3, 4], [5, 6], [7, -1]];
  return [[1, 2], [3, 4], [5, 6], [-1, null]];
}
let H = null;   // H kalıbı geometrisi
function renderShift() {
  shiftEl.className = 'wh-shift';
  shiftEl.innerHTML = '';
  H = null;
  if (autoMode()) return renderAuto();
  if (W.shift === 'seq') {
    shiftEl.classList.add('seq');
    shiftEl.innerHTML = '<button type="button" class="sq-btn" data-sq="1">+</button><div class="sq-gear">N</div><button type="button" class="sq-btn" data-sq="-1">−</button>';
    for (const b of shiftEl.querySelectorAll('.sq-btn')) {
      const d = +b.dataset.sq, bit = d > 0 ? 1 : 2;
      b.addEventListener('pointerdown', (e) => {
        e.preventDefault(); e.stopPropagation();
        S.btns |= bit; b.classList.add('on');
        S.gear = clamp(S.gear + d, -1, W.gears);
        if (W.gearHap) C.Hap.tap(22);
        updateGearUi(); flush();
      }, { passive: false });
      const up = (e) => { e.stopPropagation(); S.btns &= ~bit; b.classList.remove('on'); flush(); };
      b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
    }
    updateGearUi();
    return;
  }
  renderH();
}
function svgGate(w, h, body) { return `<svg class="gate" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">${body}</svg>`; }
function renderH() {
  const w = shiftEl.clientWidth, h = shiftEl.clientHeight;
  if (!w || !h) return;
  const cols = hLayout(+W.gears), n = cols.length;
  const px = Math.min(30, w * .16), py = Math.min(34, h * .14);
  const xs = cols.map((_, i) => px + i * (w - 2 * px) / (n - 1));
  const yT = py, yB = h - py, yM = h / 2;
  H = { xs, yT, yB, yM, cols, kx: xs[1] !== undefined ? (xs[0] + xs[n - 1]) / 2 : xs[0], ky: yM, pid: null, eng: null };
  let body = `<path class="slot" d="M${xs[0]} ${yM}H${xs[n - 1]}"/><path class="slot2" d="M${xs[0]} ${yM}H${xs[n - 1]}"/>`;
  cols.forEach((c, i) => {
    const top = c[0] !== null ? yT : yM, bot = c[1] !== null ? yB : yM;
    body += `<path class="slot" d="M${xs[i]} ${top}V${bot}"/><path class="slot2" d="M${xs[i]} ${top}V${bot}"/>`;
    if (c[0] !== null) body += `<text x="${xs[i]}" y="${yT - 16 < 10 ? yT + 0 : yT - 16}" data-g="${c[0]}">${gearTxt(c[0])}</text>`;
    if (c[1] !== null) body += `<text x="${xs[i]}" y="${yB + 16 > h - 8 ? yB : yB + 16}" data-g="${c[1]}">${gearTxt(c[1])}</text>`;
  });
  shiftEl.innerHTML = svgGate(w, h, body) + '<i class="sh-knob snap"></i>';
  // mevcut viteste başla
  const at = findSlot(S.gear);
  if (at) { H.kx = xs[at.i]; H.ky = at.top ? yT : yB; } else { H.kx = xs[Math.floor((n - 1) / 2)] + (n % 2 ? 0 : (xs[1] - xs[0]) / 2); H.ky = yM; S.gear = 0; }
  placeKnob();
  updateGearUi();
}
function findSlot(g) {
  if (!H || g === 0) return null;
  for (let i = 0; i < H.cols.length; i++) { if (H.cols[i][0] === g) return { i, top: true }; if (H.cols[i][1] === g) return { i, top: false }; }
  return null;
}
function placeKnob() {
  const k = shiftEl.querySelector('.sh-knob');
  if (k && H) k.style.transform = `translate(${H.kx}px,${H.ky}px)`;
}
// Parmağı kılavuz çizgilerine (boş sıra + vites sütunları) iz düşür: topuz yalnızca kalıp içinde gezer
function projectH(lx, ly) {
  const { xs, yT, yB, yM, cols } = H;
  let best = { x: clamp(lx, xs[0], xs[xs.length - 1]), y: yM, d: Math.abs(ly - yM) + 0.0001 };
  cols.forEach((c, i) => {
    const top = c[0] !== null ? yT : yM, bot = c[1] !== null ? yB : yM;
    const y = clamp(ly, top, bot), d = Math.hypot(lx - xs[i], ly - y);
    if (d < best.d) best = { x: xs[i], y, d, i };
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
function shiftLocal(e) { const r = shiftEl.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
shiftEl.addEventListener('pointerdown', (e) => {
  if (!H && !A) return;
  e.preventDefault(); e.stopPropagation();
  const k = shiftEl.querySelector('.sh-knob'); if (k) { k.classList.remove('snap'); k.classList.add('drag'); }
  const st = H || A; st.pid = e.pointerId;
  try { shiftEl.setPointerCapture(e.pointerId); } catch {}
  moveShift(e);
}, { passive: false });
shiftEl.addEventListener('pointermove', (e) => {
  const st = H || A; if (!st || e.pointerId !== st.pid) return;
  e.preventDefault(); e.stopPropagation(); moveShift(e);
}, { passive: false });
const shiftUp = (e) => {
  const st = H || A; if (!st || e.pointerId !== st.pid) return;
  st.pid = null;
  const k = shiftEl.querySelector('.sh-knob'); if (k) { k.classList.remove('drag'); k.classList.add('snap'); }
  if (H) {
    const at = findSlot(S.gear);
    if (at) { H.kx = H.xs[at.i]; H.ky = at.top ? H.yT : H.yB; } else H.ky = H.yM;
    placeKnob();
  } else if (A) { A.ky = A.ys[S.auto]; placeAuto(); }
};
shiftEl.addEventListener('pointerup', shiftUp);
shiftEl.addEventListener('pointercancel', shiftUp);
function moveShift(e) {
  const [lx, ly] = shiftLocal(e);
  if (H) {
    const p = projectH(lx, ly);
    H.kx = p.x; H.ky = p.y;
    const g = hGearAt(p.x, p.y);
    H.eng = g || null;
    placeKnob();
    if (g !== S.gear) setGear(g);
  } else if (A) {
    A.ky = clamp(ly, A.ys[0], A.ys[3]);
    let bi = 0; A.ys.forEach((y, i) => { if (Math.abs(y - A.ky) < Math.abs(A.ys[bi] - A.ky)) bi = i; });
    placeAuto();
    if (bi !== S.auto) setGear(bi);
  }
}
// Otomatik: P R N D dikey kılavuz
let A = null;
function renderAuto() {
  shiftEl.classList.add('auto');
  const w = shiftEl.clientWidth || 90, h = shiftEl.clientHeight || 260;
  const py = Math.min(36, h * .14), ys = [0, 1, 2, 3].map((i) => py + i * (h - 2 * py) / 3), x = w * .62;
  A = { x, ys, ky: ys[S.auto], pid: null };
  let body = `<path class="slot" d="M${x} ${ys[0]}V${ys[3]}"/><path class="slot2" d="M${x} ${ys[0]}V${ys[3]}"/>`;
  'PRND'.split('').forEach((L, i) => { body += `<text x="${w * .22}" y="${ys[i]}" data-g="${i}">${L}</text><circle cx="${x}" cy="${ys[i]}" r="3" fill="rgba(255,255,255,.35)"/>`; });
  shiftEl.innerHTML = svgGate(w, h, body) + '<i class="sh-knob snap"></i>';
  placeAuto(); updateGearUi();
}
function placeAuto() { const k = shiftEl.querySelector('.sh-knob'); if (k && A) k.style.transform = `translate(${A.x}px,${A.ky}px)`; }

// ------------------------------------------------------------------ görünüm
const ui = $('#wheelui');
function applyLook() {
  ui.style.setProperty('--wwh', W.szWheel / 100);
  ui.style.setProperty('--wped', W.szPed / 100);
  ui.style.setProperty('--wsh', W.szShift / 100);
  ui.style.setProperty('--wbtn', W.szBtn / 100);
  document.body.classList.toggle('wh-swap', !!W.swap);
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
    const em = getComputedStyle(document.body).getPropertyValue('--emblem').trim();
    v = em && em.includes('url(') ? 'var(--emblem)' : tp;
  }
  ui.style.setProperty('--wlogo', v);
  const pv = $('#wlogo-prev'); const d = C.store.get('wlogo', null); if (pv) pv.style.setProperty('--wlogo-c', d ? `url("${d}")` : 'none');
}
new MutationObserver(() => applyLogo()).observe(document.body, { attributes: true, attributeFilter: ['data-th', 'class'] });
let hintT = null;
function hint(t) { const h = $('#wh-hint'); h.textContent = t; h.style.opacity = 1; clearTimeout(hintT); hintT = setTimeout(() => { h.style.opacity = 0; }, 2600); }

// ------------------------------------------------------------------ çizim döngüsü
const rot = $('#wh-rot'), sbar = $('#wh-sbar'), sdeg = $('#wh-sdeg');
const pctEls = {}; for (const k of Object.keys(ped)) pctEls[k] = { fill: ped[k].el.querySelector('.wp-fill'), pct: ped[k].el.querySelector('.wp-pct'), last: -1 };
const CENTER = { off: 0, slow: 2.2, normal: 5, fast: 10 };
function loop(t) {
  raf = 0;
  if (!active || C.mode !== 'wheel') return;
  const dt = Math.min(0.05, (t - (lastT || t)) / 1000); lastT = t;
  // dokunmatik: bırakınca merkeze dön
  if (W.steer === 'touch') {
    if (touch.pid === null && touch.deg !== 0) {
      const k = CENTER[W.center] || 0;
      if (k) { touch.deg *= Math.exp(-k * dt); if (Math.abs(touch.deg) < 0.3) touch.deg = 0; }
    }
    S.steer = shape(clamp(touch.deg / (W.touchRange / 2), -1, 1));
  }
  // basılı pedallar: rampa
  for (const k of Object.keys(ped)) {
    const p = ped[k];
    if (W[k + 'Mode'] === 'digital') {
      const step = W.pedRamp > 0 ? dt * 1000 / W.pedRamp : 1;
      const dn = W.pedRamp > 0 ? dt * 1000 / (W.pedRamp * .6) : 1;
      p.v = p.target > p.v ? Math.min(p.target, p.v + step) : Math.max(p.target, p.v - dn);
    }
    const e = pctEls[k], q = Math.round(p.v * 100);
    e.fill.style.transform = `scaleY(${p.v.toFixed(3)})`;
    if (q !== e.last) { e.last = q; e.pct.textContent = q; }
  }
  // direksiyon görseli
  const deg = S.steer * W.disp / 2;
  rot.style.transform = `rotate(${deg.toFixed(2)}deg)`;
  const w = Math.abs(S.steer) * 50;
  sbar.style.left = S.steer < 0 ? (50 - w) + '%' : '50%'; sbar.style.width = w + '%';
  sdeg.textContent = Math.round(S.steer * 100) + '%';
  raf = requestAnimationFrame(loop);
}
function startLoop() { if (!raf) { lastT = 0; raf = requestAnimationFrame(loop); } }

// ------------------------------------------------------------------ yaşam döngüsü
function enter() {
  active = true;
  applyLook(); renderActs();
  requestAnimationFrame(() => { renderShift(); updateGearUi(); });
  if (W.steer === 'tilt') {
    tilt.phi0 = null;   // ilk örnekte otomatik ortalanır
    if (!tilt.listening) askMotion();
    setTimeout(() => { if (active && W.steer === 'tilt' && !tilt.seen) { $('#wh-perm').hidden = false; } }, 2500);
    hint('Telefonu direksiyon gibi çevirin · çift dokunuş: ortala');
  } else hint('Direksiyonu parmağınızla çevirin');
  startLoop();
}
function release() {
  for (const k of Object.keys(ped)) { const p = ped[k]; p.pid = null; p.v = 0; p.target = 0; p.el.classList.remove('on'); }
  S.btns = 0; S.hb = 0; touch.pid = null;
  $$('#wheelui .on').forEach((e) => e.classList.remove('on'));
}
addEventListener('resize', () => { if (active && C.mode === 'wheel') setTimeout(renderShift, 120); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { release(); flush(); } else if (active) startLoop(); });

$('#wh-menu').addEventListener('click', (e) => { e.stopPropagation(); C.openSettings(); });
$('#wh-menu').addEventListener('pointerdown', (e) => e.stopPropagation());
$('#wh-center').addEventListener('pointerdown', (e) => e.stopPropagation());
$('#wh-center').addEventListener('click', (e) => { e.stopPropagation(); calibrate(); });
$('#wh-perm-btn').addEventListener('click', () => askMotion());
$('#wh-perm-touch').addEventListener('click', () => { W.steer = 'touch'; save(); $('#wh-perm').hidden = true; hint('Direksiyonu parmağınızla çevirin'); refresh(); });
for (const id of ['#wh-perm']) $(id).addEventListener('pointerdown', (e) => e.stopPropagation());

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

// ------------------------------------------------------------------ ayarlar sayfası
const FMT = {
  tiltLock: (v) => '±' + v + '°', touchRange: (v) => v + '°', dz: (v) => '%' + v, lin: (v) => '%' + v, smooth: (v) => '%' + v, disp: (v) => v + '°',
  pedLo: (v) => '%' + v, pedHi: (v) => '%' + v, pedRamp: (v) => v + ' ms', szWheel: (v) => '%' + v, szPed: (v) => '%' + v, szShift: (v) => '%' + v, szBtn: (v) => '%' + v,
};
function refresh() {
  $$('.wseg').forEach((sg) => { const v = String(W[sg.dataset.w]); sg.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.v === v)); });
  $$('input[data-w]').forEach((i) => { if (i.type === 'checkbox') i.checked = !!W[i.dataset.w]; else i.value = W[i.dataset.w]; });
  $$('[data-wv]').forEach((s) => { const k = s.dataset.wv; s.textContent = FMT[k] ? FMT[k](W[k]) : W[k]; });
  const pick = $('#acts-pick');
  if (pick) pick.innerHTML = ACTIONS.map((a) => `<button type="button" data-act="${a.id}" class="${W.acts.includes(a.id) ? 'on' : ''}">${a.ic}<span>${a.name}</span></button>`).join('');
  applyLogo();
}
function changed(k) {
  save(); applyLook();
  if (['gearbox', 'shift', 'gears'].includes(k)) { S.gear = 0; S.auto = autoMode() ? 0 : S.auto; renderShift(); updateGearUi(); flush(); }
  if (k === 'steer') { if (W.steer === 'tilt') { askMotion(); tilt.phi0 = null; } touch.deg = 0; }
  if (k === 'acts') renderActs();
  refresh();
}
$$('.wseg').forEach((sg) => sg.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  const k = sg.dataset.w; W[k] = k === 'gears' ? +b.dataset.v : b.dataset.v; changed(k);
}));
$$('input[data-w]').forEach((i) => i.addEventListener(i.type === 'checkbox' ? 'change' : 'input', () => {
  const k = i.dataset.w; W[k] = i.type === 'checkbox' ? i.checked : +i.value; changed(k);
}));
const pick = $('#acts-pick');
if (pick) pick.addEventListener('click', (e) => {
  const b = e.target.closest('[data-act]'); if (!b) return;
  const id = b.dataset.act;
  W.acts = W.acts.includes(id) ? W.acts.filter((x) => x !== id) : ACTIONS.map((a) => a.id).filter((x) => x === id || W.acts.includes(x));
  changed('acts');
});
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

window.TPW = { packet, enter, release, refresh, status, onMode, askMotion, calibrate, get state() { return { ...S, gas: ped.gas.v, brake: ped.brake.v, clutch: ped.clutch.v }; }, W };
applyLook();
})();
