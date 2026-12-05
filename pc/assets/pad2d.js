// TactPad — detaylı 2D canlı kol görseli. Kol tipine göre iki tasarım:
//   'ds4'  -> PS tarzı (simetrik analoglar, touchpad, ışık çubuğu)
//   'x360' -> Xbox tarzı (çapraz analoglar, ortada Guide düğmesi)
// Kullanım: const p = new Pad2D(kapsayıcı, tip, oyuncuRengi); p.update(durum)
(function () {
  let uid = 0;
  const L = {
    ds4: {
      body: 'M150 70C190 62 290 62 330 70C372 74 400 84 418 112C440 150 458 218 456 252C454 282 418 292 398 270C384 254 372 230 356 218C330 204 150 204 124 218C108 230 96 254 82 270C62 292 26 282 24 252C22 218 40 150 62 112C80 84 108 74 150 70Z',
      plate: 'M146 80C200 72 280 72 334 80C372 86 394 108 400 138C388 168 352 182 330 192C290 186 190 186 150 192C128 182 92 168 80 138C86 108 108 86 146 80Z',
      trigL: 'M88 74C90 46 112 34 142 33H176C188 33 192 42 188 54L180 70Z', trigR: 'M392 74C390 46 368 34 338 33H304C292 33 288 42 292 54L300 70Z',
      bumpL: 'M70 100C78 74 106 58 150 56L190 55C198 55 200 63 194 66L150 70C120 72 96 84 82 104Z', bumpR: 'M410 100C402 74 374 58 330 56L290 55C282 55 280 63 286 66L330 70C360 72 384 84 398 104Z',
      tl: [140, 50], tr: [340, 50], bl: [120, 72], br: [360, 72], tb: 70,
      dpad: [116, 134], face: [364, 134], sl: [190, 184], sr: [290, 184], home: [240, 168],
    },
    x360: {
      body: 'M150 74C190 64 290 64 330 74C380 80 408 96 424 130C444 172 454 226 448 254C442 284 408 290 390 268C376 252 366 236 350 226C326 214 154 214 130 226C114 236 104 252 90 268C72 290 38 284 32 254C26 226 36 172 56 130C72 96 100 80 150 74Z',
      plate: null,
      trigL: 'M88 74C90 46 112 34 142 33H176C188 33 192 42 188 54L180 70Z', trigR: 'M392 74C390 46 368 34 338 33H304C292 33 288 42 292 54L300 70Z',
      bumpL: 'M70 100C78 74 106 58 150 56L190 55C198 55 200 63 194 66L150 70C120 72 96 84 82 104Z', bumpR: 'M410 100C402 74 374 58 330 56L290 55C282 55 280 63 286 66L330 70C360 72 384 84 398 104Z',
      tl: [140, 50], tr: [340, 50], bl: [120, 72], br: [360, 72], tb: 70, dy: 6,
      dpad: [188, 186], face: [350, 130], sl: [134, 130], sr: [292, 186], home: [240, 102],
    },
  };
  const FACE = { 3: [0, -1, '#3fe0c5', 'Y', '#f2c94c'], 1: [1, 0, '#ff5c7a', 'B', '#ef5350'], 0: [0, 1, '#7aa2ff', 'A', '#5ccf72'], 2: [-1, 0, '#f493de', 'X', '#4f9df2'] };
  const SYM = {
    3: '<path d="M0-6 5.4 3.6H-5.4Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    1: '<circle r="5.3" fill="none" stroke="currentColor" stroke-width="1.7"/>',
    0: '<path d="M-4.5-4.5 4.5 4.5M4.5-4.5-4.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    2: '<rect x="-4.5" y="-4.5" width="9" height="9" rx=".8" fill="none" stroke="currentColor" stroke-width="1.7"/>',
  };

  class Pad2D {
    constructor(host, kind, color) {
      this.host = host; this.kind = kind === 'ds4' ? 'ds4' : 'x360'; this.id = 'p' + (++uid); this.tb = L[this.kind].tb;
      host.style.setProperty('--pc', color || '#5b8cff');
      host.innerHTML = this.svg();
      this.k = {}; host.querySelectorAll('[data-b]').forEach((e) => { (this.k[e.dataset.b] ||= []).push(e); });
      const q = (s) => host.querySelector(s);
      this.sl = q('[data-s=l]'); this.sr = q('[data-s=r]'); this.tl = q('[data-t=l]'); this.tr = q('[data-t=r]'); this.rum = q('.rum');
    }
    dispose() { this.host.innerHTML = ''; }
    svg() {
      const i = this.id, d = L[this.kind], ps = this.kind === 'ds4';
      const btn = (cx, cy, r, b, inner = '', grad = 'btn') => `<g data-b="${b}" class="b">
          <circle cx="${cx}" cy="${cy + 1.2}" r="${r + .6}" fill="#000" opacity=".55"/>
          <circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#${i}${grad})"/>
          <circle class="lit" cx="${cx}" cy="${cy}" r="${r}" fill="var(--pc)"/>
          <path d="M${cx - r * .72} ${cy - r * .38}A${r * .82} ${r * .82} 0 0 1 ${cx + r * .72} ${cy - r * .38}" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1" stroke-linecap="round"/>
          ${inner}</g>`;
      // yüz tuşları
      const [fx, fy] = d.face, off = ps ? 23 : 21, fr = ps ? 11.5 : 11;
      const face = Object.entries(FACE).map(([b, [ox, oy, pcCol, letter, xbCol]]) => {
        const cx = fx + ox * off, cy = fy + oy * off, col = ps ? pcCol : xbCol;
        const inner = ps ? `<g transform="translate(${cx} ${cy})" style="color:${col}" class="sym">${SYM[b]}</g>`
          : `<text x="${cx}" y="${cy + .5}" class="xl" fill="${col}">${letter}</text>`;
        return `<g data-b="${b}" class="b fb">
          <circle cx="${cx}" cy="${cy + 1.4}" r="${fr + .8}" fill="#000" opacity=".6"/>
          <circle cx="${cx}" cy="${cy}" r="${fr}" fill="url(#${i}${ps ? 'btn' : 'xbtn'})"/>
          ${ps ? '' : `<circle cx="${cx}" cy="${cy}" r="${fr - 1.6}" fill="none" stroke="${col}" stroke-opacity=".35" stroke-width="1"/>`}
          <circle class="lit" cx="${cx}" cy="${cy}" r="${fr}" fill="${col}"/>
          <path d="M${cx - fr * .7} ${cy - fr * .4}A${fr * .8} ${fr * .8} 0 0 1 ${cx + fr * .7} ${cy - fr * .4}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="1" stroke-linecap="round"/>
          ${inner}</g>`;
      }).join('');
      // yön tuşları
      const [dx, dy] = d.dpad;
      const dpad = ps
        ? [[11, 0, -1, 0], [12, 0, 1, 180], [13, -1, 0, -90], [14, 1, 0, 90]].map(([b, ox, oy, rot]) => `<g data-b="${b}" class="b">
            <g transform="translate(${dx + ox * 17} ${dy + oy * 17}) rotate(${rot})">
              <path d="M-7.5-9H7.5Q9-9 9-7.5V3L0 11-9 3V-7.5Q-9-9-7.5-9Z" fill="#000" opacity=".5" transform="translate(0 1.2)"/>
              <path d="M-7.5-9H7.5Q9-9 9-7.5V3L0 11-9 3V-7.5Q-9-9-7.5-9Z" fill="url(#${i}btn)"/>
              <path class="lit" d="M-7.5-9H7.5Q9-9 9-7.5V3L0 11-9 3V-7.5Q-9-9-7.5-9Z" fill="var(--pc)"/>
              <path d="M0-5 3.2-.8H-3.2Z" fill="#fff" fill-opacity=".45"/></g></g>`).join('')
        : `<circle cx="${dx}" cy="${dy}" r="25" fill="url(#${i}well)"/>
           <path d="M${dx - 8} ${dy - 22}h16v14h14v16h-14v14h-16v-14h-14v-16h14z" fill="#000" opacity=".55" transform="translate(0 1.4)"/>
           <path d="M${dx - 8} ${dy - 22}h16v14h14v16h-14v14h-16v-14h-14v-16h14z" fill="url(#${i}btn)"/>
           ${[[11, 0, -1], [12, 0, 1], [13, -1, 0], [14, 1, 0]].map(([b, ox, oy]) => `<g data-b="${b}" class="b"><rect class="lit" x="${dx - 8 + ox * 14}" y="${dy - 8 + oy * 14}" width="16" height="16" rx="3" fill="var(--pc)"/>
              <path d="M0-3.5 3.5 1.5H-3.5Z" transform="translate(${dx + ox * 15} ${dy + oy * 15}) rotate(${ox ? ox * 90 : oy > 0 ? 180 : 0})" fill="#fff" fill-opacity=".45"/></g>`).join('')}`;
      // analoglar
      const stick = (s, [cx, cy], b) => `
        <circle cx="${cx}" cy="${cy}" r="26" fill="url(#${i}well)"/>
        <circle cx="${cx}" cy="${cy}" r="26" fill="none" stroke="#000" stroke-opacity=".7" stroke-width="1.5"/>
        <circle cx="${cx}" cy="${cy}" r="24.5" fill="none" stroke="#fff" stroke-opacity=".06"/>
        <g data-s="${s}"><g data-b="${b}" class="b">
          <circle cx="${cx}" cy="${cy + 3}" r="18" fill="#000" opacity=".55" filter="url(#${i}soft)"/>
          <circle cx="${cx}" cy="${cy}" r="17.5" fill="url(#${i}cap)"/>
          <circle cx="${cx}" cy="${cy}" r="16" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="3" stroke-dasharray="1.1 1.5"/>
          <circle cx="${cx}" cy="${cy}" r="11.5" fill="url(#${i}dish)"/>
          <circle cx="${cx}" cy="${cy}" r="11.5" fill="none" stroke="#fff" stroke-opacity=".08"/>
          <circle class="lit" cx="${cx}" cy="${cy}" r="17.5" fill="var(--pc)"/>
          <path d="M${cx - 13} ${cy - 8}A15 15 0 0 1 ${cx + 13} ${cy - 8}" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="1.2" stroke-linecap="round"/>
        </g></g>`;
      const [hx, hy] = d.home;
      const lbl = (p, t) => `<text x="${p[0]}" y="${p[1]}" class="lbl">${t}</text>`;
      const shoulderLabels = ps ? ['L2', 'R2', 'L1', 'R1'] : ['LT', 'RT', 'LB', 'RB'];
      const center = ps ? `
        <!-- touchpad + ışık çubuğu -->
        <g data-b="15" class="b">
          <rect x="180" y="80" width="120" height="64" rx="13" fill="#000" opacity=".5" transform="translate(0 1.5)"/>
          <rect x="180" y="80" width="120" height="64" rx="13" fill="url(#${i}tp)"/>
          <rect class="lit" x="180" y="80" width="120" height="64" rx="13" fill="var(--pc)"/>
          <path d="M193 81.5H287" stroke="#fff" stroke-opacity=".14" stroke-linecap="round"/></g>
        <path d="M176 88Q172 112 178 140M304 88Q308 112 302 140" stroke="var(--pc)" stroke-width="2.6" stroke-linecap="round" fill="none" filter="url(#${i}glow)" class="bar"/>
        <text x="240" y="114" class="brand">TACTPAD</text>
        <g data-b="6" class="b"><rect x="160" y="84" width="8" height="18" rx="4" fill="url(#${i}btn)" transform="rotate(-14 164 93)"/><rect class="lit" x="160" y="84" width="8" height="18" rx="4" fill="var(--pc)" transform="rotate(-14 164 93)"/></g>
        <g data-b="7" class="b"><rect x="312" y="84" width="8" height="18" rx="4" fill="url(#${i}btn)" transform="rotate(14 316 93)"/><rect class="lit" x="312" y="84" width="8" height="18" rx="4" fill="var(--pc)" transform="rotate(14 316 93)"/></g>
        ${btn(hx, hy, 8, 10, `<path d="M${hx - 4} ${hy + 1.5}L${hx} ${hy - 3}L${hx + 4} ${hy + 1.5}V${hy + 4}H${hx - 4}Z" fill="#fff" fill-opacity=".7"/>`)}
        <rect x="${hx - 8}" y="${hy + 13}" width="16" height="3.5" rx="1.75" fill="#000" opacity=".6"/>`
        : `
        <!-- guide + view/menu -->
        <circle cx="${hx}" cy="${hy}" r="17" fill="none" stroke="var(--pc)" stroke-width="2" filter="url(#${i}glow)" class="bar" opacity=".9"/>
        ${btn(hx, hy, 14, 10, `<circle cx="${hx}" cy="${hy}" r="7" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.6"/><path d="M${hx - 3.6} ${hy - 3.6}L${hx + 3.6} ${hy + 3.6}M${hx + 3.6} ${hy - 3.6}L${hx - 3.6} ${hy + 3.6}" stroke="#fff" stroke-opacity=".55" stroke-width="1.4" stroke-linecap="round"/>`)}
        ${btn(206, 136, 6.5, 6, `<rect x="202.6" y="133.6" width="4.5" height="3.6" rx=".6" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".9"/><rect x="205" y="135.6" width="4.5" height="3.6" rx=".6" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".9"/>`)}
        ${btn(274, 136, 6.5, 7, `<path d="M270.6 134h6.8M270.6 136h6.8M270.6 138h6.8" stroke="#fff" stroke-opacity=".6" stroke-width=".9"/>`)}
        <g data-b="15" class="b"><rect x="233" y="150" width="14" height="7" rx="3.5" fill="url(#${i}btn)"/><rect class="lit" x="233" y="150" width="14" height="7" rx="3.5" fill="var(--pc)"/></g>
        <text x="240" y="178" class="brand">TACTPAD</text>`;
      return `<svg viewBox="8 22 464 276" class="pad2d ${this.kind}">
<defs>
  <linearGradient id="${i}body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${ps ? '#30354a' : '#2c3140'}"/><stop offset=".5" stop-color="${ps ? '#1b1e2b' : '#1a1d27'}"/><stop offset="1" stop-color="#0c0d14"/></linearGradient>
  <linearGradient id="${i}plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3e445c"/><stop offset="1" stop-color="#20232f"/></linearGradient>
  <radialGradient id="${i}gloss" cx=".42" cy=".0" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".45" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <linearGradient id="${i}edge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".35" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></linearGradient>
  <linearGradient id="${i}trig" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5070"/><stop offset=".55" stop-color="#262a3b"/><stop offset="1" stop-color="#121420"/></linearGradient>
  <linearGradient id="${i}bump" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#565d80"/><stop offset="1" stop-color="#1e2130"/></linearGradient>
  <linearGradient id="${i}tp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2c3148"/><stop offset=".5" stop-color="#191c2a"/><stop offset="1" stop-color="#11131d"/></linearGradient>
  <radialGradient id="${i}btn" cx=".45" cy=".3" r=".8"><stop offset="0" stop-color="#3f4562"/><stop offset=".7" stop-color="#1c1f2d"/><stop offset="1" stop-color="#11131c"/></radialGradient>
  <radialGradient id="${i}xbtn" cx=".45" cy=".3" r=".8"><stop offset="0" stop-color="#34394f"/><stop offset=".75" stop-color="#151722"/><stop offset="1" stop-color="#0c0d14"/></radialGradient>
  <radialGradient id="${i}well" cx=".5" cy=".55" r=".55"><stop offset=".62" stop-color="#06070b"/><stop offset="1" stop-color="#20243400"/></radialGradient>
  <radialGradient id="${i}cap" cx=".45" cy=".3" r=".75"><stop offset="0" stop-color="#4d5474"/><stop offset=".8" stop-color="#1b1e2c"/><stop offset="1" stop-color="#13151f"/></radialGradient>
  <radialGradient id="${i}dish" cx=".5" cy=".7" r=".65"><stop offset="0" stop-color="#2b3048"/><stop offset="1" stop-color="#0e1019"/></radialGradient>
  <pattern id="${i}tex" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".7" fill="#000" fill-opacity=".45"/><circle cx="2" cy="1.4" r=".5" fill="#fff" fill-opacity=".05"/></pattern>
  <clipPath id="${i}clip"><path d="${d.body}"/></clipPath>
  <clipPath id="${i}ctl"><path d="${d.trigL}"/></clipPath><clipPath id="${i}ctr"><path d="${d.trigR}"/></clipPath>
  <filter id="${i}soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
  <filter id="${i}glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="${i}shadow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
</defs>
<ellipse cx="240" cy="284" rx="190" ry="12" fill="#000" opacity=".6" filter="url(#${i}shadow)"/>
<g transform="translate(0 ${d.dy || 0})">
<!-- tetikler (arkada) -->
<g data-b="LT" class="b sh"><path d="${d.trigL}" fill="url(#${i}trig)"/><rect data-t="l" class="tfill" x="80" y="0" width="120" height="0" fill="var(--pc)" clip-path="url(#${i}ctl)"/><path d="${d.trigL}" fill="none" stroke="url(#${i}edge)"/></g>
<g data-b="RT" class="b sh"><path d="${d.trigR}" fill="url(#${i}trig)"/><rect data-t="r" class="tfill" x="280" y="0" width="120" height="0" fill="var(--pc)" clip-path="url(#${i}ctr)"/><path d="${d.trigR}" fill="none" stroke="url(#${i}edge)"/></g>
${lbl(d.tl, shoulderLabels[0])}${lbl(d.tr, shoulderLabels[1])}
<!-- omuz tuşları -->
<g data-b="4" class="b sh"><path d="${d.bumpL}" fill="url(#${i}bump)"/><path class="lit" d="${d.bumpL}" fill="var(--pc)"/><path d="${d.bumpL}" fill="none" stroke="url(#${i}edge)"/></g>
<g data-b="5" class="b sh"><path d="${d.bumpR}" fill="url(#${i}bump)"/><path class="lit" d="${d.bumpR}" fill="var(--pc)"/><path d="${d.bumpR}" fill="none" stroke="url(#${i}edge)"/></g>
</g>
<!-- gövde -->
<path d="${d.body}" fill="url(#${i}body)"/>
<g clip-path="url(#${i}clip)">
  <rect x="0" y="150" width="480" height="160" fill="url(#${i}tex)" opacity="${ps ? .5 : .9}"/>
  ${d.plate ? `<path d="${d.plate}" fill="url(#${i}plate)"/><path d="${d.plate}" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="1.4"/><path d="${d.plate}" fill="none" stroke="#fff" stroke-opacity=".07" transform="translate(0 1)"/>` : ''}
  <path d="${d.body}" fill="url(#${i}gloss)"/>
</g>
<path d="${d.body}" fill="none" stroke="url(#${i}edge)" stroke-width="1.4"/>
<g transform="translate(0 ${d.dy || 0})">${lbl(d.bl, shoulderLabels[2])}${lbl(d.br, shoulderLabels[3])}</g>
${center}
${dpad}
${face}
${stick('l', d.sl, 8)}${stick('r', d.sr, 9)}
<path class="rum" d="M34 230Q26 180 44 130M446 230Q454 180 436 130" fill="none" stroke="#ffb547" stroke-width="3" stroke-linecap="round" opacity="0" filter="url(#${i}glow)"/>
</svg>`;
    }
    update(x) {
      for (const b in this.k) {
        const on = b === 'LT' ? x.lt > 0 : b === 'RT' ? x.rt > 0 : (x.b & (1 << +b)) !== 0;
        for (const e of this.k[b]) e.classList.toggle('on', on);
      }
      const m = (v) => (v / 32767 * 8).toFixed(2);
      this.sl.setAttribute('transform', `translate(${m(x.lx)} ${m(-x.ly)})`);
      this.sr.setAttribute('transform', `translate(${m(x.rx)} ${m(-x.ry)})`);
      const th = (v) => 42 * v / 255, tb = this.tb;
      this.tl.setAttribute('y', tb - th(x.lt)); this.tl.setAttribute('height', th(x.lt));
      this.tr.setAttribute('y', tb - th(x.rt)); this.tr.setAttribute('height', th(x.rt));
      const r = Math.max(x.rumble ? x.rumble[0] : 0, x.rumble ? x.rumble[1] : 0) / 255;
      this.rum.setAttribute('opacity', r.toFixed(2));
      this.host.classList.toggle('rumbling', r > 0.05);
    }
  }
  window.Pad2D = Pad2D;
})();
