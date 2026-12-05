// TactPad — yüksek kaliteli 2D (SVG) canlı kol görseli
// Kullanım: const p = new Pad2D(kapsayıcı, 'x360'|'ds4'); p.update(durum)
(function () {
  let uid = 0;
  const BODY = 'M112 56C150 48 250 48 288 56C330 64 352 82 362 118C372 156 384 200 380 222C376 246 346 254 330 236C314 218 302 196 286 184C262 168 138 168 114 184C98 196 86 218 70 236C54 254 24 246 20 222C16 200 28 156 38 118C48 82 70 64 112 56Z';
  const SYM = {
    ds4: {
      3: '<path d="M0-6.2 5.6 3.6H-5.6Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
      1: '<circle r="5.4" fill="none" stroke="currentColor" stroke-width="1.8"/>',
      0: '<path d="M-4.6-4.6 4.6 4.6M4.6-4.6-4.6 4.6" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>',
      2: '<rect x="-4.6" y="-4.6" width="9.2" height="9.2" rx=".8" fill="none" stroke="currentColor" stroke-width="1.8"/>',
    },
  };
  const FACE = { 3: [0, -21, '#3fe0c5', 'Y'], 1: [21, 0, '#ff5c7a', 'B'], 0: [0, 21, '#7aa2ff', 'A'], 2: [-21, 0, '#f493de', 'X'] };

  class Pad2D {
    constructor(host, kind) {
      this.host = host; this.kind = kind; this.id = 'p' + (++uid);
      host.innerHTML = this.svg();
      const q = (s) => host.querySelector(s);
      this.k = {}; host.querySelectorAll('[data-b]').forEach((e) => { (this.k[e.dataset.b] ||= []).push(e); });
      this.sl = q('[data-s=l]'); this.sr = q('[data-s=r]');
      this.tl = q('[data-t=l]'); this.tr = q('[data-t=r]');
      this.rum = q('.rum');
    }
    svg() {
      const i = this.id, ds4 = this.kind === 'ds4';
      const face = Object.entries(FACE).map(([b, [x, y, c, L]]) => `
        <g transform="translate(${302 + x} ${112 + y})" data-b="${b}" class="fbtn" style="color:${ds4 ? c : '#e8ecff'}">
          <circle r="10.5" fill="url(#${i}fb)" stroke="rgba(255,255,255,.14)"/>
          <circle r="10.5" class="lit" fill="${c}"/>
          ${ds4 ? SYM.ds4[b] : `<text y=".5" font-size="11" font-weight="800" fill="${c}" text-anchor="middle" dominant-baseline="central" font-family="Segoe UI,sans-serif">${L}</text>`}
        </g>`).join('');
      const arm = (b, x, y, w, h, rot) => `<g data-b="${b}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="3" fill="url(#${i}dp)"/><rect class="lit" x="${x}" y="${y}" width="${w}" height="${h}" rx="3" fill="var(--pc)"/>
        <path d="M0-3 3 1H-3Z" transform="translate(${x + w / 2} ${y + h / 2}) rotate(${rot})" fill="rgba(255,255,255,.35)"/></g>`;
      const stick = (s, cx, b) => `
        <circle cx="${cx}" cy="152" r="22" fill="url(#${i}well)"/>
        <circle cx="${cx}" cy="152" r="22" fill="none" stroke="rgba(0,0,0,.6)" stroke-width="1.5"/>
        <g data-s="${s}"><g data-b="${b}">
          <circle cx="${cx}" cy="154" r="15.5" fill="rgba(0,0,0,.45)" filter="url(#${i}soft)"/>
          <circle cx="${cx}" cy="152" r="15" fill="url(#${i}cap)"/>
          <circle cx="${cx}" cy="152" r="15" fill="url(#${i}tex)" opacity=".7"/>
          <circle cx="${cx}" cy="152" r="10" fill="url(#${i}dish)"/>
          <circle class="lit" cx="${cx}" cy="152" r="15" fill="var(--pc)"/>
          <circle cx="${cx}" cy="152" r="15" fill="none" stroke="rgba(255,255,255,.18)"/>
        </g></g>`;
      return `<svg viewBox="0 0 400 268" class="pad2d">
<defs>
  <linearGradient id="${i}body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4160"/><stop offset=".45" stop-color="#1e2236"/><stop offset="1" stop-color="#0d0f1a"/></linearGradient>
  <linearGradient id="${i}grip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
  <radialGradient id="${i}spec" cx=".35" cy=".1" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <linearGradient id="${i}trig" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b5272"/><stop offset="1" stop-color="#1a1d2c"/></linearGradient>
  <linearGradient id="${i}tp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c3250"/><stop offset="1" stop-color="#151827"/></linearGradient>
  <linearGradient id="${i}dp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b4262"/><stop offset="1" stop-color="#1a1d2d"/></linearGradient>
  <radialGradient id="${i}fb" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#3a4060"/><stop offset="1" stop-color="#11131e"/></radialGradient>
  <radialGradient id="${i}well" cx=".5" cy=".5" r=".5"><stop offset=".6" stop-color="#07080d"/><stop offset="1" stop-color="#1b1f30"/></radialGradient>
  <radialGradient id="${i}cap" cx=".4" cy=".3" r=".75"><stop offset="0" stop-color="#525a80"/><stop offset="1" stop-color="#171a29"/></radialGradient>
  <radialGradient id="${i}dish" cx=".5" cy=".65" r=".6"><stop offset="0" stop-color="#2a2f48"/><stop offset="1" stop-color="#0f111b"/></radialGradient>
  <pattern id="${i}tex" width="3" height="3" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r=".55" fill="#000" fill-opacity=".5"/></pattern>
  <filter id="${i}soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="${i}glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="${i}shadow" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
  <clipPath id="${i}cl"><rect x="80" y="20" width="72" height="34" rx="12"/></clipPath>
  <clipPath id="${i}cr"><rect x="248" y="20" width="72" height="34" rx="12"/></clipPath>
</defs>
<ellipse cx="200" cy="250" rx="160" ry="12" fill="#000" opacity=".55" filter="url(#${i}shadow)"/>
<!-- tetikler -->
<g data-b="LT"><rect x="80" y="20" width="72" height="34" rx="12" fill="url(#${i}trig)" stroke="rgba(255,255,255,.12)"/>
  <rect data-t="l" class="tfill" x="80" y="54" width="72" height="0" fill="var(--pc)" clip-path="url(#${i}cl)" opacity=".85"/></g>
<g data-b="RT"><rect x="248" y="20" width="72" height="34" rx="12" fill="url(#${i}trig)" stroke="rgba(255,255,255,.12)"/>
  <rect data-t="r" class="tfill" x="248" y="54" width="72" height="0" fill="var(--pc)" clip-path="url(#${i}cr)" opacity=".85"/></g>
<text x="116" y="34" class="lbl">${ds4 ? 'L2' : 'LT'}</text><text x="284" y="34" class="lbl">${ds4 ? 'R2' : 'RT'}</text>
<!-- omuzlar -->
<g data-b="4"><path d="M76 66C80 52 96 44 116 43H150C156 43 158 50 152 54L92 66Z" fill="url(#${i}trig)" stroke="rgba(255,255,255,.14)"/><path class="lit" d="M76 66C80 52 96 44 116 43H150C156 43 158 50 152 54L92 66Z" fill="var(--pc)"/></g>
<g data-b="5"><path d="M324 66C320 52 304 44 284 43H250C244 43 242 50 248 54L308 66Z" fill="url(#${i}trig)" stroke="rgba(255,255,255,.14)"/><path class="lit" d="M324 66C320 52 304 44 284 43H250C244 43 242 50 248 54L308 66Z" fill="var(--pc)"/></g>
<!-- gövde -->
<path d="${BODY}" fill="url(#${i}body)"/>
<path d="${BODY}" fill="url(#${i}grip)"/>
<path d="M20 222C16 200 28 156 38 118 46 92 60 76 80 68 66 110 62 170 70 236 54 254 24 246 20 222Z" fill="url(#${i}grip)" opacity=".9"/>
<path d="M380 222C384 200 372 156 362 118 354 92 340 76 320 68 334 110 338 170 330 236 346 254 376 246 380 222Z" fill="url(#${i}grip)" opacity=".9"/>
<path d="${BODY}" fill="url(#${i}spec)"/>
<path d="${BODY}" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="1.2"/>
<!-- ışık çubuğu -->
<path d="M146 64Q200 57 254 64" stroke="var(--pc)" stroke-width="3" stroke-linecap="round" fill="none" filter="url(#${i}glow)" class="bar"/>
<!-- touchpad -->
<g data-b="15"><rect x="148" y="70" width="104" height="50" rx="11" fill="url(#${i}tp)" stroke="rgba(255,255,255,.12)"/>
  <rect class="lit" x="148" y="70" width="104" height="50" rx="11" fill="var(--pc)"/>
  <path d="M154 74H246" stroke="rgba(255,255,255,.12)" stroke-linecap="round"/></g>
<text x="200" y="96" class="brand">TactPad</text>
<!-- share / options -->
<g data-b="6"><rect x="124" y="76" width="9" height="17" rx="4.5" fill="url(#${i}dp)" stroke="rgba(255,255,255,.12)"/><rect class="lit" x="124" y="76" width="9" height="17" rx="4.5" fill="var(--pc)"/></g>
<g data-b="7"><rect x="267" y="76" width="9" height="17" rx="4.5" fill="url(#${i}dp)" stroke="rgba(255,255,255,.12)"/><rect class="lit" x="267" y="76" width="9" height="17" rx="4.5" fill="var(--pc)"/></g>
<!-- d-pad -->
<g transform="translate(0 0)">${arm(11, 91, 86, 14, 19, 0)}${arm(12, 91, 119, 14, 19, 180)}${arm(13, 72, 105, 19, 14, -90)}${arm(14, 105, 105, 19, 14, 90)}
  <rect x="91" y="105" width="14" height="14" fill="url(#${i}dp)"/></g>
${face}
<!-- home + hoparlör -->
<g data-b="10"><circle cx="200" cy="138" r="8.5" fill="url(#${i}fb)" stroke="rgba(255,255,255,.18)"/><circle class="lit" cx="200" cy="138" r="8.5" fill="var(--pc)"/>
  <path d="M196 139.5 200 135.5 204 139.5V142H196Z" fill="rgba(255,255,255,.7)"/></g>
<g fill="#000" fill-opacity=".55">${[0, 1, 2, 3, 4, 5, 6].map((k) => `<circle cx="${188 + k * 4}" cy="156" r="1"/><circle cx="${190 + k * 4}" cy="160" r="1"/>`).join('')}</g>
${stick('l', 150, 8)}${stick('r', 250, 9)}
<!-- titreşim göstergesi -->
<path class="rum" d="M30 200Q24 160 38 120M370 200Q376 160 362 120" fill="none" stroke="var(--warn,#ffb547)" stroke-width="3" stroke-linecap="round" opacity="0" filter="url(#${i}glow)"/>
</svg>`;
    }
    update(x) {
      for (const b in this.k) {
        const on = b === 'LT' ? x.lt > 0 : b === 'RT' ? x.rt > 0 : (x.b & (1 << +b)) !== 0;
        for (const e of this.k[b]) e.classList.toggle('on', on);
      }
      const m = (v) => (v / 32767 * 7).toFixed(2);
      this.sl.setAttribute('transform', `translate(${m(x.lx)} ${m(-x.ly)})`);
      this.sr.setAttribute('transform', `translate(${m(x.rx)} ${m(-x.ry)})`);
      const th = (v) => 34 * v / 255;
      this.tl.setAttribute('y', 54 - th(x.lt)); this.tl.setAttribute('height', th(x.lt));
      this.tr.setAttribute('y', 54 - th(x.rt)); this.tr.setAttribute('height', th(x.rt));
      const r = Math.max(x.rumble ? x.rumble[0] : 0, x.rumble ? x.rumble[1] : 0) / 255;
      this.rum.setAttribute('opacity', r.toFixed(2));
      this.host.classList.toggle('rumbling', r > 0.05);
    }
  }
  window.Pad2D = Pad2D;
})();
