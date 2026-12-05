// TactPad — gerçek zamanlı 3D canlı kol (three.js, tamamen kodla modellenir)
import * as THREE from './three.module.min.js';
import { RoomEnvironment } from './RoomEnvironment.js';

const S = 1 / 100; // SVG pikseli -> 3B birim
const P = (x, y) => [(x - 200) * S, -(y - 150) * S];

function bodyShape() {
  const sh = new THREE.Shape();
  const m = (x, y) => sh.moveTo(...P(x, y));
  const c = (a, b, c2, d, e, f) => sh.bezierCurveTo(...P(a, b), ...P(c2, d), ...P(e, f));
  m(112, 56);
  c(150, 48, 250, 48, 288, 56); c(330, 64, 352, 82, 362, 118); c(372, 156, 384, 200, 380, 222);
  c(376, 246, 346, 254, 330, 236); c(314, 218, 302, 196, 286, 184); c(262, 168, 138, 168, 114, 184);
  c(98, 196, 86, 218, 70, 236); c(54, 254, 24, 246, 20, 222); c(16, 200, 28, 156, 38, 118); c(48, 82, 70, 64, 112, 56);
  return sh;
}
function rrect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
function symbolTex(kind, b, color) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  g.fillStyle = '#151827'; g.beginPath(); g.arc(64, 64, 64, 0, 7); g.fill();
  g.strokeStyle = g.fillStyle = color; g.lineWidth = 11; g.lineCap = g.lineJoin = 'round';
  g.shadowColor = color; g.shadowBlur = 14;
  if (kind === 'ds4') {
    g.beginPath();
    if (b === 3) { g.moveTo(64, 30); g.lineTo(98, 88); g.lineTo(30, 88); g.closePath(); }
    else if (b === 1) g.arc(64, 64, 32, 0, 7);
    else if (b === 0) { g.moveTo(36, 36); g.lineTo(92, 92); g.moveTo(92, 36); g.lineTo(36, 92); }
    else g.rect(36, 36, 56, 56);
    g.stroke();
  } else { g.font = '800 74px Segoe UI, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(['A', 'B', 'X', 'Y'][b], 64, 68); }
  const t = new THREE.CanvasTexture(cv); t.center.set(.5, .5); t.rotation = Math.PI / 2; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

function brandTex() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256;
  const g = cv.getContext('2d'); g.fillStyle = '#ffffff'; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#7f8db8'; g.font = '800 64px Segoe UI, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.letterSpacing = '18px'; g.fillText('TACTPAD', 256, 128);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
  t.repeat.set(1 / 1.04, 1 / 0.5); t.offset.set(0.5, 0.5); return t;
}

export class Pad3D {
  constructor(host, kind, color) {
    this.host = host; this.kind = kind; this.pc = new THREE.Color(color);
    const r = this.r = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 0.85;
    host.appendChild(r.domElement);
    const scene = this.scene = new THREE.Scene();
    const pm = new THREE.PMREMGenerator(r);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.28;
    this.cam = new THREE.PerspectiveCamera(26, 1, 0.1, 50);
    this.cam.position.set(0, -1.9, 5.7); this.cam.lookAt(0, -0.1, 0);
    const key = new THREE.DirectionalLight(0xdfe6ff, 1.1); key.position.set(-3, 4, 6); scene.add(key);
    const rim = this.rim = new THREE.PointLight(this.pc, 18, 12); rim.position.set(0, 2.5, -1.5); scene.add(rim);

    const root = this.root = new THREE.Group(); scene.add(root);
    const shell = new THREE.MeshPhysicalMaterial({ color: 0x1a1e33, roughness: 0.5, metalness: 0.05, clearcoat: 0.7, clearcoatRoughness: 0.3 });
    const dark = new THREE.MeshPhysicalMaterial({ color: 0x0f111c, roughness: 0.65, metalness: 0.0 });
    this.parts = {};
    const lit = (mesh, key2) => { mesh.material = mesh.material.clone(); (this.parts[key2] ||= []).push(mesh); return mesh; };

    // gövde
    const body = new THREE.Mesh(new THREE.ExtrudeGeometry(bodyShape(), { depth: 0.34, bevelEnabled: true, bevelThickness: 0.14, bevelSize: 0.12, bevelSegments: 8, curveSegments: 64 }), shell);
    body.position.z = -0.34; root.add(body);
    // ışık çubuğu
    const bar = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(...P(146, 64), 0.15), new THREE.Vector3(...P(200, 57), 0.17), new THREE.Vector3(...P(254, 64), 0.15)), 30, 0.018, 8),
      new THREE.MeshStandardMaterial({ color: this.pc, emissive: this.pc, emissiveIntensity: 2.2 }));
    root.add(bar); this.bar = bar;
    // touchpad
    const tp = lit(new THREE.Mesh(new THREE.ExtrudeGeometry(rrect(1.04, 0.5, 0.11), { depth: 0.03, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.015, bevelSegments: 3 }),
      new THREE.MeshPhysicalMaterial({ color: 0x0e1124, roughness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.2, map: brandTex() })), 15);
    tp.position.set(...P(200, 95), 0.13); root.add(tp);
    // tetik ve omuzlar
    const trigGeo = new THREE.ExtrudeGeometry(rrect(0.72, 0.3, 0.12), { depth: 0.36, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 4 });
    this.trig = {};
    for (const [side, x] of [['LT', 116], ['RT', 284]]) {
      const g = new THREE.Group(); g.position.set(...P(x, 36), -0.42);
      const m = lit(new THREE.Mesh(trigGeo, new THREE.MeshPhysicalMaterial({ color: 0x2b3150, roughness: 0.35, clearcoat: 0.6 })), side);
      m.rotation.x = -0.5; g.add(m); root.add(g); this.trig[side] = m;
    }
    const bumpGeo = new THREE.ExtrudeGeometry(rrect(0.74, 0.14, 0.06), { depth: 0.26, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 3 });
    for (const [b, x] of [[4, 116], [5, 284]]) {
      const m = lit(new THREE.Mesh(bumpGeo, new THREE.MeshPhysicalMaterial({ color: 0x333a5c, roughness: 0.3, clearcoat: 0.7 })), b);
      m.position.set(...P(x, 52), -0.18); root.add(m);
    }
    // share / options / home
    const pill = new THREE.CapsuleGeometry(0.045, 0.1, 6, 12);
    for (const [b, x] of [[6, 128.5], [7, 271.5]]) { const m = lit(new THREE.Mesh(pill, shell.clone()), b); m.position.set(...P(x, 84), 0.16); root.add(m); }
    const home = lit(new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.06, 32), new THREE.MeshPhysicalMaterial({ color: 0x1b1f33, roughness: 0.2, clearcoat: 1 })), 10);
    home.rotation.x = Math.PI / 2; home.position.set(...P(200, 138), 0.16); root.add(home);
    // d-pad
    const arm = new THREE.ExtrudeGeometry(rrect(0.14, 0.19, 0.03), { depth: 0.05, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.015, bevelSegments: 3 });
    for (const [b, x, y, rot] of [[11, 98, 95.5, 0], [12, 98, 128.5, 0], [13, 81.5, 112, Math.PI / 2], [14, 114.5, 112, Math.PI / 2]]) {
      const m = lit(new THREE.Mesh(arm, new THREE.MeshPhysicalMaterial({ color: 0x1c2038, roughness: 0.45, clearcoat: 0.4 })), b);
      m.position.set(...P(x, y), 0.14); m.rotation.z = rot; root.add(m);
    }
    const hub = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.07), new THREE.MeshPhysicalMaterial({ color: 0x1c2038, roughness: 0.45 }));
    hub.position.set(...P(98, 112), 0.165); root.add(hub);
    // yüz tuşları
    const FACE = { 3: [0, -21, '#3fe0c5'], 1: [21, 0, '#ff5c7a'], 0: [0, 21, '#7aa2ff'], 2: [-21, 0, '#f493de'] };
    const btnGeo = new THREE.CylinderGeometry(0.105, 0.105, 0.07, 40);
    for (const [b, [dx, dy, col]] of Object.entries(FACE)) {
      const mats = [new THREE.MeshPhysicalMaterial({ color: 0x1a1d2e, roughness: 0.3, clearcoat: 1 }),
        new THREE.MeshPhysicalMaterial({ map: symbolTex(kind, +b, kind === 'ds4' ? col : col), roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05, emissive: new THREE.Color(col), emissiveIntensity: 0 }),
        new THREE.MeshPhysicalMaterial({ color: 0x1a1d2e })];
      const m = new THREE.Mesh(btnGeo, mats); m.rotation.x = Math.PI / 2;
      m.position.set(...P(302 + dx, 112 + dy), 0.15); root.add(m);
      (this.parts[b] ||= []).push({ face: mats[1], mesh: m, col: new THREE.Color(col) });
    }
    // analoglar
    this.sticks = {};
    for (const [s, x, b] of [['l', 150, 8], ['r', 250, 9]]) {
      const well = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.035, 16, 48), dark); well.position.set(...P(x, 152), 0.13); root.add(well);
      const pit = new THREE.Mesh(new THREE.CircleGeometry(0.2, 40), new THREE.MeshBasicMaterial({ color: 0x05060a })); pit.position.set(...P(x, 152), 0.12); root.add(pit);
      const g = new THREE.Group(); g.position.set(...P(x, 152), 0.12); root.add(g);
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.16, 16), dark); shaft.rotation.x = Math.PI / 2; shaft.position.z = 0.08; g.add(shaft);
      const capMat = new THREE.MeshPhysicalMaterial({ color: 0x2b3152, roughness: 0.55, clearcoat: 0.3 });
      const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.14, 0.07, 48), capMat); cap.rotation.x = Math.PI / 2; cap.position.z = 0.19; g.add(cap);
      const rimm = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.022, 14, 48), new THREE.MeshPhysicalMaterial({ color: 0x3a4166, roughness: 0.6 })); rimm.position.z = 0.225; g.add(rimm);
      const dish = new THREE.Mesh(new THREE.SphereGeometry(0.4, 40, 12, 0, Math.PI * 2, 0, 0.33), new THREE.MeshPhysicalMaterial({ color: 0x20253f, roughness: 0.7, side: THREE.BackSide }));
      dish.rotation.x = -Math.PI / 2; dish.position.z = 0.59; g.add(dish);
      this.sticks[s] = g; (this.parts[b] ||= []).push(cap);
    }
    // yer gölgesi
    const sc = document.createElement('canvas'); sc.width = sc.height = 128; const sg = sc.getContext('2d');
    const gr = sg.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(0,0,0,.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); sg.fillStyle = gr; sg.fillRect(0, 0, 128, 128);
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.9), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }));
    shadow.position.set(0, -1.18, -0.6); shadow.rotation.x = -1.2; scene.add(shadow);

    this.base = {};
    for (const k in this.parts) for (const p of this.parts[k]) if (p.material) this.base[p.uuid] = p.material.emissive ? p.material.emissive.clone() : null;
    this.state = null; this.t0 = performance.now(); this.hover = { x: 0, y: 0 }; this.rum = 0;
    host.addEventListener('pointermove', (e) => { const b = host.getBoundingClientRect(); this.hover.x = (e.clientX - b.left) / b.width - 0.5; this.hover.y = (e.clientY - b.top) / b.height - 0.5; });
    host.addEventListener('pointerleave', () => { this.hover.x = this.hover.y = 0; });
    this.ro = new ResizeObserver(() => this.resize()); this.ro.observe(host); this.resize();
    this.alive = true; const loop = () => { if (!this.alive) return; this.frame(); requestAnimationFrame(loop); }; loop();
  }
  resize() { const w = this.host.clientWidth, h = this.host.clientHeight; if (!w || !h) return; this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
  setOn(k, on) {
    for (const p of this.parts[k] || []) {
      if (p.face) { p.face.emissiveIntensity = on ? 0.9 : 0; p.mesh.position.z = on ? 0.12 : 0.15; continue; }
      p.material.emissive.copy(on ? this.pc : new THREE.Color(0)); p.material.emissiveIntensity = on ? 0.9 : 0;
    }
  }
  update(x) { this.state = x; }
  frame() {
    const x = this.state, t = (performance.now() - this.t0) / 1000;
    if (x) {
      for (const k in this.parts) {
        const on = k === 'LT' ? x.lt > 0 : k === 'RT' ? x.rt > 0 : (x.b & (1 << +k)) !== 0;
        this.setOn(k, on);
      }
      const tilt = (g, vx, vy) => { g.rotation.y = vx / 32767 * 0.38; g.rotation.x = -vy / 32767 * 0.38; };
      tilt(this.sticks.l, x.lx, x.ly); tilt(this.sticks.r, x.rx, x.ry);
      this.trig.LT.rotation.x = -0.5 + x.lt / 255 * 0.35; this.trig.RT.rotation.x = -0.5 + x.rt / 255 * 0.35;
      this.rum = Math.max(x.rumble ? x.rumble[0] : 0, x.rumble ? x.rumble[1] : 0) / 255;
    }
    const sh = this.rum > 0.05 ? (Math.random() - 0.5) * 0.03 * this.rum : 0;
    this.root.rotation.y += ((this.hover.x * 0.5 + Math.sin(t * 0.6) * 0.06) - this.root.rotation.y) * 0.08;
    this.root.rotation.x += ((this.hover.y * 0.35 - 0.12 + Math.sin(t * 0.8) * 0.02) - this.root.rotation.x) * 0.08;
    this.root.position.set(sh, Math.sin(t * 1.1) * 0.03 + sh, 0);
    this.bar.material.emissiveIntensity = 1.6 + Math.sin(t * 2.2) * 0.5 + this.rum * 2;
    this.r.render(this.scene, this.cam);
  }
  dispose() { this.alive = false; this.ro.disconnect(); this.r.dispose(); this.r.domElement.remove(); }
}
window.Pad3D = Pad3D;
