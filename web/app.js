/* PC Remote — telefon tarafı
 * Taşıma: WebRTC DataChannel (sırasız, yeniden göndermesiz = en düşük gecikme)
 *         veya aynı ağda doğrudan WebSocket (bilgisayar uygulaması sayfayı sunduğunda).
 * Her paket kolun TAM durumunu taşır; kaybolan paket bir sonrakiyle telafi edilir.
 */
'use strict';
(() => {
const VERSION = '1.0.0';
const $ = (s) => document.querySelector(s);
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
  dz: store.get('dz', 8),
  hap: store.get('hap', true),
};
let clientId = store.get('cid', null);
if (!clientId) { clientId = rnd(12); store.set('cid', clientId); }
const devName = /iPhone/.test(navigator.userAgent) ? 'iPhone' : /iPad/.test(navigator.userAgent) ? 'iPad' : /Android/.test(navigator.userAgent) ? 'Android' : 'Telefon';

function rnd(n) { const a = 'abcdefghijkmnopqrstuvwxyz23456789'; const b = crypto.getRandomValues(new Uint8Array(n)); let s = ''; for (const x of b) s += a[x % a.length]; return s; }
function normCode(c) { return (c || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6); }

let code = normCode(hs.get('pc') || qs.get('pc')) || store.get('code', '');
if (hs.get('pc') || qs.get('pc')) { store.set('code', code); history.replaceState(null, '', location.pathname + location.search); }

// ---------------- Cihaz kontrolü ----------------
const ua = navigator.userAgent;
const isMobile = /iPhone|iPod|Android.*Mobile|Mobile.*Android/i.test(ua) ||
  (/Android|iPad/i.test(ua)) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ||
  (matchMedia('(pointer:coarse)').matches && navigator.maxTouchPoints > 0 && Math.min(screen.width, screen.height) < 820);
const force = qs.get('force') === '1';

function show(id) { for (const s of ['desktop', 'setup', 'pad']) $('#' + s).hidden = s !== id; document.body.classList.toggle('pad-active', id === 'pad'); }

if (!isMobile && !force) {
  show('desktop');
  const url = location.origin + location.pathname + (code ? '#pc=' + code : '');
  $('#desktop-url').textContent = url;
  $('#desktop-qr').innerHTML = qrSvg(url);
  return;
}

function qrSvg(text) {
  try { const q = qrcode(0, 'M'); q.addData(text); q.make(); return q.createSvgTag({ cellSize: 6, margin: 0, scalable: true }); }
  catch { return ''; }
}

// ---------------- Kol durumu ----------------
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

// ---------------- Dokunsal his ----------------
const hapSw = $('#hap-lbl');
function tick() {
  if (!cfg.hap) return;
  if (navigator.vibrate) { navigator.vibrate(10); return; }
  try { hapSw.click(); } catch {} // iOS 18+: switch input dokunsal geri bildirim
}

// ---------------- Görünüm / etiketler ----------------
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
function applyStyle() {
  document.body.classList.toggle('xb', cfg.style === 'xb');
  const L = LABELS[cfg.style] || LABELS.ps;
  document.querySelectorAll('[data-lbl]').forEach((el) => { el.innerHTML = L[el.dataset.lbl] ?? ''; });
}

// Ölçek birimi: sahne yüksekliğinin %1'i (genişlik çok darsa ona göre)
const stage = $('#stage');
function layout() {
  const h = stage.clientHeight, w = stage.clientWidth;
  const u = Math.min(h / 100, w / 205);
  document.documentElement.style.setProperty('--u', u.toFixed(3) + 'px');
  for (const s of Object.values(sticks)) s.measure();
}

// ---------------- Analog çubuklar ----------------
class Stick {
  constructor(side) {
    this.side = side;
    this.zone = $('#z-' + side); this.base = $('#base-' + side); this.knob = $('#knob-' + side);
    this.pid = null; this.ox = 0; this.oy = 0; this.r = 50;
  }
  measure() { this.r = this.base.offsetWidth * 0.42; }
  down(pid, x, y) {
    this.pid = pid;
    this.measure();
    const zr = this.zone.getBoundingClientRect();
    if (cfg.float) {
      const m = this.base.offsetWidth / 2;
      const cx = Math.min(Math.max(x - zr.left, m * 0.6), zr.width - m * 0.6);
      const cy = Math.min(Math.max(y - zr.top, m * 0.6), zr.height - m * 0.6);
      this.base.classList.add('live');
      this.base.style.left = cx + 'px'; this.base.style.top = cy + 'px';
      this.ox = zr.left + cx; this.oy = zr.top + cy;
    } else {
      this.base.classList.add('live');
      const br = this.base.getBoundingClientRect();
      this.ox = br.left + br.width / 2; this.oy = br.top + br.height / 2;
    }
    this.move(x, y);
  }
  move(x, y) {
    let dx = x - this.ox, dy = y - this.oy;
    const d = Math.hypot(dx, dy), R = this.r;
    if (d > R) { dx *= R / d; dy *= R / d; }
    this.knob.style.transform = `translate(${dx}px,${dy}px)`;
    let m = Math.min(d / R, 1);
    const dz = cfg.dz / 100;
    let vx = 0, vy = 0;
    if (m > dz && d > 0) {
      const s = (m - dz) / (1 - dz);
      const dd = Math.min(d, R); // dx,dy yukarıda R'ye kırpıldı
      vx = (dx / dd) * s; vy = (dy / dd) * s;
    }
    this.set(Math.round(vx * 32767), Math.round(-vy * 32767));
  }
  up() {
    this.pid = null;
    this.base.classList.remove('live');
    this.base.style.left = ''; this.base.style.top = '';
    this.knob.style.transform = '';
    this.set(0, 0);
  }
  set(x, y) {
    const kx = this.side + 'x', ky = this.side + 'y';
    if (st[kx] !== x || st[ky] !== y) { st[kx] = x; st[ky] = y; flush(); }
  }
}
const sticks = { l: new Stick('l'), r: new Stick('r') };

// ---------------- Dokunma motoru ----------------
const elsByBit = {};
document.querySelectorAll('[data-bit]').forEach((el) => { (elsByBit[BIT[el.dataset.bit]] ||= []).push(el); });
const dpadEls = { UP: $('#d-UP'), DOWN: $('#d-DOWN'), LEFT: $('#d-LEFT'), RIGHT: $('#d-RIGHT') };
const dpad = $('#dpad');

function press(bit) {
  if (counts[bit]++ === 0) {
    (elsByBit[bit] || []).forEach((e) => e.classList.add('on'));
    for (const k in dpadEls) if (BIT[k] === bit) dpadEls[k].classList.add('on');
    tick(); flush();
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
  const a = Math.atan2(dy, dx) * 180 / Math.PI; // 0=sağ, 90=aşağı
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

const ptrs = new Map();
const pad = $('#pad');
pad.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (e.target.closest('#status')) return;
  const el = ctlAt(e.clientX, e.clientY);
  if (!el) return;
  const kind = el.dataset.ctl;
  const rec = { kind, el, bits: [] };
  if (kind === 'btn') setBits(rec, [BIT[el.dataset.bit]]);
  else if (kind === 'dpad') setBits(rec, dpadBits(e.clientX, e.clientY));
  else if (kind === 'stick') {
    const s = sticks[el.dataset.stick];
    if (s.pid !== null) return;
    rec.stick = s; s.down(e.pointerId, e.clientX, e.clientY);
  }
  ptrs.set(e.pointerId, rec);
  try { pad.setPointerCapture(e.pointerId); } catch {}
}, { passive: false });

pad.addEventListener('pointermove', (e) => {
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
  const rec = ptrs.get(e.pointerId);
  if (!rec) return;
  ptrs.delete(e.pointerId);
  if (rec.kind === 'stick') rec.stick.up();
  else setBits(rec, []);
}
pad.addEventListener('pointerup', end);
pad.addEventListener('pointercancel', end);
pad.addEventListener('lostpointercapture', end);
for (const t of ['touchstart', 'touchmove', 'gesturestart', 'gesturechange', 'contextmenu', 'dblclick'])
  pad.addEventListener(t, (e) => e.preventDefault(), { passive: false });
document.addEventListener('gesturestart', (e) => e.preventDefault());

function releaseAll() {
  for (const [, rec] of ptrs) { if (rec.kind === 'stick') rec.stick.up(); else setBits(rec, []); }
  ptrs.clear(); counts.fill(0);
  document.querySelectorAll('.on').forEach((e) => e.classList.remove('on'));
  flush();
}

// ---------------- Bağlantı katmanı ----------------
let link = null, rtt = null, rttAvg = null, slot = null, status = 'idle';
function setStatus(kind, text) {
  status = kind;
  const s = $('#status'); s.classList.toggle('ok', kind === 'ok'); s.classList.toggle('bad', kind === 'bad');
  $('#status-txt').textContent = text;
  $('#s-conn').textContent = text + (link ? ' · ' + (link.kind === 'lan' ? 'Wi-Fi doğrudan' : 'WebRTC P2P') : '');
}

function onCtl(msg) {
  let m; try { m = JSON.parse(msg); } catch { return; }
  if (m.t === 'welcome') { slot = m.slot; $('#s-slot').textContent = 'Oyuncu ' + m.slot + ' · ' + (m.pad === 'ds4' ? 'DualShock 4' : 'Xbox 360'); }
  else if (m.t === 'rumble') { if (cfg.hap && navigator.vibrate && (m.l || m.r)) navigator.vibrate(Math.min(200, 40 + ((m.l + m.r) >> 2))); }
  else if (m.t === 'kick') { link && link.close(true); setStatus('bad', 'Bilgisayar bağlantıyı kapattı'); }
  else if (m.t === 'reject') { link && link.close(true); toSetup(m.reason || 'Bağlantı reddedildi'); }
}
function onBin(buf) {
  const v = new DataView(buf);
  if (v.getUint8(0) === 3 && buf.byteLength >= 12) {
    const t = v.getFloat64(4, true);
    rtt = performance.now() - t;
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
    ws.onclose = () => this.fail('Bağlantı koptu');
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
    this.kind = 'rtc'; this.cb = cb; this.ready = false; this.dead = false;
    this.peer = 'pcr-' + rnd(10); this.target = 'pcremote-' + code.toLowerCase();
    this.timer = setTimeout(() => this.fail('Bilgisayara ulaşılamadı. Uygulama açık mı, kod doğru mu?'), 15000);
    const ws = this.sigWs = new WebSocket(`${SIG_URL}?key=${encodeURIComponent(SIG_KEY)}&id=${this.peer}&token=${rnd(10)}&version=1.5.4`);
    ws.onmessage = (e) => this.onSig(JSON.parse(e.data));
    ws.onerror = () => {};
    ws.onclose = () => { clearInterval(this.hb); if (!this.ready && !this.dead) this.fail('Eşleşme sunucusuna bağlanılamadı'); };
    this.hb = setInterval(() => { if (ws.readyState === 1) ws.send('{"type":"HEARTBEAT"}'); }, 5000);
  }
  signal(type, payload) { if (this.sigWs && this.sigWs.readyState === 1) this.sigWs.send(JSON.stringify({ type, dst: this.target, payload })); }
  async onSig(m) {
    try {
      if (m.type === 'OPEN') await this.offer();
      else if (m.type === 'ANSWER' && m.payload && this.pc) await this.pc.setRemoteDescription({ type: 'answer', sdp: m.payload.sdp });
      else if (m.type === 'EXPIRE') this.fail('Bilgisayar çevrimdışı. baslat.bat açık mı, kod doğru mu?');
      else if (m.type === 'ERROR' || m.type === 'ID-TAKEN' || m.type === 'INVALID-KEY') this.fail('Eşleşme hatası: ' + (m.payload && m.payload.msg || m.type));
      else if (m.type === 'REJECT') this.fail(m.payload && m.payload.reason || 'Reddedildi');
    } catch (err) { this.fail('WebRTC hatası: ' + err.message); }
  }
  async offer() {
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
      if (s === 'failed' || s === 'closed') this.fail('Bağlantı koptu');
      else if (s === 'disconnected') { this.dt = setTimeout(() => { if (pc.connectionState === 'disconnected') this.fail('Bağlantı koptu'); }, 2500); }
      else if (s === 'connected') clearTimeout(this.dt);
    };
    await pc.setLocalDescription(await pc.createOffer());
    // Adayları SDP'ye toplayıp tek seferde gönder (yerel ağ adayları anında gelir)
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
      link = null; rttAvg = null;
      setStatus('bad', why);
      if (manual) return;
      const wait = Math.min(500 * 2 ** retry++, 5000);
      retryT = setTimeout(() => { if (!document.hidden) connect(); }, wait);
    },
  };
  const l = link = LAN ? new LanLink(cb) : new RtcLink(cb);
}

// ---------------- Ekranlar ----------------
function toSetup(err) {
  if (link) { const l = link; link = null; l.close(true); }
  show('setup');
  $('#setup-err').textContent = err || '';
  $('#code-input').value = code || '';
  const standalone = navigator.standalone || matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches;
  $('#a2hs').hidden = !!standalone || !/iPhone|iPad/.test(ua);
}
function toPad() {
  show('pad'); applyStyle();
  requestAnimationFrame(layout);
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

// Ayarlar
const dlg = $('#settings');
$('#status').addEventListener('click', () => {
  $('#o-style').value = cfg.style; $('#o-float').value = cfg.float ? '1' : '0'; $('#o-dz').value = cfg.dz; $('#o-hap').checked = cfg.hap;
  $('#s-code').textContent = LAN ? 'Wi-Fi doğrudan' : code; $('#s-ver').textContent = VERSION;
  releaseAll(); dlg.showModal();
});
$('#o-style').onchange = (e) => { cfg.style = e.target.value; store.set('style', cfg.style); applyStyle(); };
$('#o-float').onchange = (e) => { cfg.float = e.target.value === '1'; store.set('float', cfg.float); };
$('#o-dz').oninput = (e) => { cfg.dz = +e.target.value; store.set('dz', cfg.dz); };
$('#o-hap').onchange = (e) => { cfg.hap = e.target.checked; store.set('hap', cfg.hap); };
$('#a-reconnect').onclick = () => { dlg.close(); retry = 0; connect(); };
$('#a-code').onclick = () => { dlg.close(); toSetup(); };
$('#a-code').hidden = LAN;

// Ekranı açık tut
let wl = null;
async function wake() { try { if ('wakeLock' in navigator && !wl) { wl = await navigator.wakeLock.request('screen'); wl.addEventListener('release', () => { wl = null; }); } } catch {} }

window.addEventListener('resize', () => requestAnimationFrame(layout));
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { releaseAll(); }
  else if ($('#pad').hidden === false) { wake(); if (!link) { retry = 0; connect(); } }
});
window.addEventListener('pagehide', () => { releaseAll(); if (link) link.sendText('{"t":"bye"}'); });

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});

if (LAN || code) toPad(); else toSetup();
})();
