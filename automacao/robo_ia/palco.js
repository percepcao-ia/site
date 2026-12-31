// Palco 3D do robô apresentador (Percepção I.A). Tudo é função do tempo: window.quadro(i) desenha o quadro i e devolve um JPEG.
import * as THREE from "three";
import { RoundedBoxGeometry } from "./vendor/RoundedBoxGeometry.js";
import { RoomEnvironment } from "./vendor/RoomEnvironment.js";

const W = 1080, H = 1920, AM = "#FFC72C", AMN = 0xffc72c, BR = "#F9F9F9";
const J = await (await fetch("job.json")).json(), FPS = J.fps, CENAS = J.cenas, D = J.dur;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), eo = x => 1 - (1 - cl(x)) ** 3, lerp = (a, b, k) => a + (b - a) * k;
const eb = x => { x = cl(x); return 1 + 2.9 * (x - 1) ** 3 + 1.9 * (x - 1) ** 2; };
const pop = (t, t0, d = .35) => t < t0 ? 0 : Math.max(0, eb((t - t0) / d));
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const boca = t => { const i = cl(t * FPS, 0, J.env.length - 1), a = Math.floor(i); return lerp(J.env[a], J.env[Math.min(a + 1, J.env.length - 1)], i - a); };

const main = document.getElementById("c"), g = main.getContext("2d");
await Promise.all([900, 700, 600].map(w => document.fonts.load(`${w} 40px Inter`)));
const FOTOS = {};
const carrega = async src => { const im = new Image(); im.src = src; await im.decode(); return im; };
const LOGO = await carrega("logo.png");
const quadroVideo = c => (n => carrega(`${c.quadros}/${String(n).padStart(5, "0")}.jpg`));
for (const c of CENAS) if (c.foto) FOTOS[c.foto] = await carrega(c.foto);

// ---------- 3D: base ----------
const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
R.setSize(W, H, false); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
R.setClearColor(0, 0); const FUNDO = new THREE.Color(0x17171a), S = new THREE.Scene(); S.background = FUNDO; S.fog = new THREE.Fog(0x17171a, 13, 26);
const pm = new THREE.PMREMGenerator(R); S.environment = pm.fromScene(new RoomEnvironment(), .04).texture; S.environmentIntensity = .42;
const cam = new THREE.PerspectiveCamera(32, W / H, .1, 60);
const key = new THREE.DirectionalLight(0xfff4e0, 2.3); key.position.set(3, 8, 7); key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
Object.assign(key.shadow.camera, { left: -4, right: 4, top: 6, bottom: -2, near: 1, far: 22 }); key.shadow.bias = -.0015; key.shadow.normalBias = .03; S.add(key);
const rimE = new THREE.PointLight(AMN, 40, 14), rimD = new THREE.PointLight(0xffe2a0, 26, 14);
rimE.position.set(-3.4, 3.6, -1.4); rimD.position.set(3.4, 2.6, -1.2); S.add(rimE, rimD);

const std = (color, rough = .3, metal = 0, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...o });
const luz = (color = AMN, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), toneMapped: false });
const ESC = std(0x232329, .42, .35), PRETO = std(0x050507, .08, .2), AMA = std(AMN, .32, .05), LUZ = luz();
const mesh = (geo, mat, x = 0, y = 0, z = 0, pai = null, sombra = true) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = sombra; m.receiveShadow = sombra; pai && pai.add(m); return m; };
const brilhoTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), q = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  q.addColorStop(0, "rgba(255,255,255,1)"); q.addColorStop(.35, "rgba(255,255,255,.35)"); q.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = q; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const brilho = (cor, s, o, x, y, z, pai) => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: brilhoTex, color: cor, opacity: o, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); p.scale.set(s, s, 1); p.position.set(x, y, z); pai && pai.add(p); return p; };
const tela = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return { c, x: c.getContext("2d"), t }; };

// ---------- estúdio ----------
const chao = mesh(new THREE.CircleGeometry(16, 64), std(0x1c1c20, .38, .3), 0, 0, 0, S); chao.rotation.x = -Math.PI / 2;
const plat = new THREE.Group(); S.add(plat);
mesh(new THREE.CylinderGeometry(1.75, 1.85, .16, 72), ESC, 0, .08, 0, plat);
{ const a = mesh(new THREE.TorusGeometry(1.76, .025, 10, 96), LUZ, 0, .15, 0, plat, false); a.rotation.x = Math.PI / 2; }
const barras = [];
for (let i = 0; i < 17; i++) { const a = (i - 8) * .075, b = mesh(new THREE.BoxGeometry(.11, 1, .06), luz(AMN, .5), Math.sin(a) * 9, 1, -Math.cos(a) * 9 + 3.2, S, false); b.lookAt(0, 1, 4); barras.push(b); }
const poeira = []; for (let i = 0; i < 46; i++) poeira.push(brilho(AMN, .05 + rnd(i) * .07, .55, 0, 0, 0, S));
const tl = tela(1050, 790), telao = new THREE.Group(); S.add(telao);
mesh(new RoundedBoxGeometry(3.66, 2.78, .16, 4, .08), ESC, 0, 0, -.1, telao);
{ const m = mesh(new RoundedBoxGeometry(3.72, 2.84, .06, 4, .03), LUZ, 0, 0, -.14, telao, false); m.scale.set(1.004, 1.005, 1); }
mesh(new THREE.PlaneGeometry(3.5, 2.633), new THREE.MeshBasicMaterial({ map: tl.t, toneMapped: false, fog: false }), 0, 0, .0, telao, false);
brilho(AMN, 7.5, .16, 0, 0, -.6, telao);

// ---------- robô ----------
const G = { cab: new RoundedBoxGeometry(1.56, 1.2, 1.14, 8, .44), vis: new RoundedBoxGeometry(1.3, .88, .34, 8, .165), ore: new THREE.CylinderGeometry(.27, .29, .2, 40), ore2: new THREE.CylinderGeometry(.15, .15, .23, 32),
  braco: new THREE.CapsuleGeometry(.105, .3, 6, 16), ante: new THREE.CapsuleGeometry(.12, .26, 6, 16), dedo: new THREE.CapsuleGeometry(.036, .09, 4, 10),
  tronco: new THREE.LatheGeometry(new THREE.SplineCurve([[0, .5], [.2, .5], [.34, .56], [.47, .72], [.56, .95], [.57, 1.15], [.5, 1.38], [.36, 1.54], [.2, 1.62], [0, 1.63]].map(p => new THREE.Vector2(...p))).getPoints(44), 56) };
const logoT = new THREE.Texture(LOGO); logoT.colorSpace = THREE.SRGBColorSpace; logoT.needsUpdate = true;
const FW = 520, FH = 340;

function robo({ casca = 0xf4f4f2, detalhe = AMN, luzFace = AM, marca = true, fone = true } = {}) {
  const r = new THREE.Group(), corpo = new THREE.Group(); r.add(corpo);
  const cas = std(casca, .24), det = std(detalhe, .32), lz = luz(detalhe);
  mesh(G.tronco, cas, 0, 0, 0, corpo);
  const an = mesh(new THREE.TorusGeometry(.3, .045, 12, 48), lz, 0, .53, 0, corpo, false); an.rotation.x = Math.PI / 2;
  const jato = brilho(detalhe, 1.5, .5, 0, .34, 0, corpo);
  const faixa = mesh(new THREE.TorusGeometry(.565, .028, 10, 56), det, 0, 1.02, 0, corpo); faixa.rotation.x = Math.PI / 2;
  if (marca) { const b = mesh(new THREE.CircleGeometry(.2, 40), new THREE.MeshBasicMaterial({ map: logoT, transparent: true }), 0, 1.27, .565, corpo, false); b.rotation.x = -.22; const a = mesh(new THREE.TorusGeometry(.21, .022, 10, 40), lz, 0, 1.27, .562, corpo, false); a.rotation.x = -.22; }
  else mesh(new THREE.SphereGeometry(.09, 20, 14), lz, 0, 1.27, .5, corpo, false);
  mesh(new THREE.CylinderGeometry(.15, .19, .24, 28), ESC, 0, 1.69, 0, corpo);
  const cab = new THREE.Group(); cab.position.y = 2.3; corpo.add(cab);
  mesh(G.cab, cas, 0, 0, 0, cab); mesh(G.vis, PRETO, 0, -.02, .455, cab);
  const f = tela(FW, FH); mesh(new THREE.PlaneGeometry(1.2, .785), new THREE.MeshBasicMaterial({ map: f.t, transparent: true, toneMapped: false }), 0, -.02, .634, cab, false);
  for (const s of [-1, 1]) { const o = mesh(G.ore, det, s * .84, -.02, 0, cab); o.rotation.z = Math.PI / 2; const p = mesh(G.ore2, ESC, s * .86, -.02, 0, cab); p.rotation.z = Math.PI / 2; }
  if (fone) mesh(new THREE.TorusGeometry(.83, .06, 12, 48, Math.PI), ESC, 0, .06, 0, cab).scale.set(1, .74, 1);
  const ant = new THREE.Group(); ant.position.set(.84, .2, 0); cab.add(ant); mesh(new THREE.CylinderGeometry(.022, .03, .46, 12), ESC, 0, .23, 0, ant); mesh(new THREE.SphereGeometry(.075, 20, 14), lz, 0, .5, 0, ant, false); const ba = brilho(detalhe, .6, .6, 0, .5, 0, ant);
  const br = [-1, 1].map(s => {
    const o = new THREE.Group(); o.position.set(s * .6, 1.42, 0); corpo.add(o); mesh(new THREE.SphereGeometry(.155, 24, 16), ESC, 0, 0, 0, o); mesh(G.braco, cas, 0, -.27, 0, o);
    const c = new THREE.Group(); c.position.y = -.5; o.add(c); mesh(new THREE.SphereGeometry(.115, 20, 14), ESC, 0, 0, 0, c); mesh(G.ante, cas, 0, -.25, 0, c);
    const p = mesh(new THREE.TorusGeometry(.115, .03, 10, 28), det, 0, -.42, 0, c); p.rotation.x = Math.PI / 2;
    const m = new THREE.Group(); m.position.y = -.54; c.add(m); mesh(new THREE.SphereGeometry(.115, 20, 14), ESC, 0, 0, 0, m);
    for (const k of [-1, 0, 1]) { const d = mesh(G.dedo, ESC, k * .065, -.13, 0, m); d.rotation.z = k * .28; }
    const po = mesh(G.dedo, ESC, -s * .11, -.03, .04, m); po.rotation.z = -s * 1.1; return { o, c, m, s };
  });
  return { r, corpo, cab, ant, ba, jato, br, f, luzFace, lz, ultimo: "" };
}

// poses: [abre, frente, cotovelo-abre, cotovelo-frente] de cada braço (esquerdo da tela, direito da tela)
const POSES = {
  parado: t => [.22, -.1, -.1, -.55 + .06 * Math.sin(t * 2), .22, -.1, -.1, -.55 + .06 * Math.sin(t * 2 + 1)],
  explica: t => [.35, -.45, .25, -1.25 + .35 * Math.sin(t * 3.1), .35, -.45, .25, -1.25 + .35 * Math.sin(t * 3.1 + 2.2)],
  aponta: t => [.25, -.3, .1, -1.1 + .15 * Math.sin(t * 3), 2.15 + .08 * Math.sin(t * 4), -.15, .35, -.1],
  apontaE: t => [2.15 + .08 * Math.sin(t * 4), -.15, .35, -.1, .25, -.3, .1, -1.1 + .15 * Math.sin(t * 3)],
  festa: t => [2.45 + .3 * Math.sin(t * 9), 0, .3, 0, 2.45 + .3 * Math.sin(t * 9 + 1.5), 0, .3, 0],
  susto: t => [.75, -.55, -.5, -2.25 + .05 * Math.sin(t * 14), .75, -.55, -.5, -2.25 + .05 * Math.sin(t * 14)],
  pensa: t => [.3, -.65, -.7, -.9, .35, -.95, -.75, -1.75 + .06 * Math.sin(t * 5)],
  para: t => [.25, -.2, .05, -.7, .55, -1.45, .1, -1.15 + .05 * Math.sin(t * 4)],
  digita: t => [.2, -.75, -.15, -.75 + .14 * Math.sin(t * 17), .2, -.75, -.15, -.75 + .14 * Math.sin(t * 17 + 2)],
  maos: t => [.12, -.75, -.55, -.9, .12, -.75, -.55, -.9],
  caido: t => [.08, .05, 0, -.1, .08, .05, 0, -.1],
};
const posar = (q, p) => q.br.forEach((b, i) => { const [a, f, ca, cf] = p.slice(i * 4, i * 4 + 4); b.o.rotation.set(f, 0, b.s * a); b.c.rotation.set(cf, 0, b.s * ca); });

const coracao = (x, cx, cy, r) => { x.beginPath(); x.moveTo(cx, cy + r * .95); x.bezierCurveTo(cx - r * 1.6, cy - r * .1, cx - r * .85, cy - r * 1.2, cx, cy - r * .42); x.bezierCurveTo(cx + r * .85, cy - r * 1.2, cx + r * 1.6, cy - r * .1, cx, cy + r * .95); x.fill(); };
function rosto(q, h, t, fala, seed = 0) {
  const pisca = ((t + 1 + seed * 1.37) % 3.1) < .13 && !["feliz", "amor", "apagado"].includes(h), a = Math.round(cl(fala) * 9) / 9;
  const chave = [h, pisca, a, h === "amor" ? Math.round(t * 12) % 12 : 0].join(); if (chave === q.ultimo) return; q.ultimo = chave;
  const x = q.f.x; x.clearRect(0, 0, FW, FH); q.f.t.needsUpdate = true;
  x.fillStyle = x.strokeStyle = h === "amor" ? "#FF7A9C" : q.luzFace; x.lineCap = "round"; x.shadowColor = x.fillStyle; x.shadowBlur = 26;
  const ey = 128, L = 148, D2 = FW - 148;
  if (h === "apagado") { x.globalAlpha = .35; x.lineWidth = 12; for (const e of [L, D2]) { x.beginPath(); x.moveTo(e - 34, ey + 10); x.lineTo(e + 34, ey + 10); x.stroke(); } x.globalAlpha = 1; return; }
  for (const [i, e] of [L, D2].entries()) {
    if (pisca) { x.beginPath(); x.roundRect(e - 38, ey - 6, 76, 14, 7); x.fill(); }
    else if (h === "feliz") { x.lineWidth = 24; x.beginPath(); x.arc(e, ey + 24, 40, Math.PI * 1.12, Math.PI * 1.88); x.stroke(); }
    else if (h === "amor") coracao(x, e, ey, 46 + 6 * Math.sin(t * 9));
    else if (h === "surpreso") { x.beginPath(); x.arc(e, ey, 52, 0, 7); x.fill(); x.shadowBlur = 0; x.fillStyle = "#050507"; x.beginPath(); x.arc(e, ey, 20, 0, 7); x.fill(); x.fillStyle = q.luzFace; x.shadowBlur = 26; }
    else { const cu = h === "curioso" && i; x.beginPath(); x.roundRect(e - 33, ey - (cu ? 58 : 46), 66, cu ? 112 : 92, 32); x.fill();
      x.save(); x.shadowBlur = 0; x.fillStyle = "rgba(255,255,255,.85)"; x.beginPath(); x.arc(e + 10, ey - 22, 9, 0, 7); x.fill(); x.restore();
      if (h === "serio") { x.save(); x.shadowBlur = 0; x.globalCompositeOperation = "destination-out"; x.beginPath(); const s = i ? -1 : 1; x.moveTo(e - 50, ey - 24 - (s > 0 ? 3 : -3)); x.lineTo(e + 50, ey - 24 - (s > 0 ? -3 : 3)); x.lineTo(e + 50, ey - 90); x.lineTo(e - 50, ey - 90); x.fill(); x.restore(); } }
  }
  const my = 254, w = 62 + 26 * a, mh = a * 66;
  if (a > .08) { x.beginPath(); x.roundRect(FW / 2 - w, my - mh / 2 - 7, w * 2, mh + 14, Math.min(34, mh / 2 + 7)); x.fill(); if (mh > 24) { x.shadowBlur = 0; x.fillStyle = "#1a1206"; x.beginPath(); x.roundRect(FW / 2 - w + 13, my - mh / 2 + 6, w * 2 - 26, mh - 12, 20); x.fill(); } }
  else { x.lineWidth = 14; x.beginPath(); if (h === "serio") { x.moveTo(FW / 2 - 46, my); x.lineTo(FW / 2 + 46, my); } else if (h === "surpreso") x.arc(FW / 2, my, 18, 0, 7); else x.arc(FW / 2, my - 40, 62, Math.PI * .22, Math.PI * .78); x.stroke(); }
}
function anima(q, t, { pose = "parado", antes = null, k = 1, humor = "normal", fala = 0, seed = 0, olha = 0, baixo = 0, pulo = 0 } = {}) {
  const p = POSES[pose](t + seed), a = antes && k < 1 ? POSES[antes](t + seed) : p; posar(q, p.map((v, i) => lerp(a[i], v, eo(k))));
  const fl = pose === "caido" ? 0 : 1; q.corpo.position.y = fl * (.06 + .045 * Math.sin(t * 2.3 + seed)) + pulo - (fl ? 0 : .3); q.corpo.rotation.z = fl * .025 * Math.sin(t * 1.7 + seed);
  q.cab.rotation.set(baixo + fl * (.03 * Math.sin(t * 2.9 + seed) + .08 * fala), olha + fl * .1 * Math.sin(t * .9 + seed), fl * .055 * Math.sin(t * 1.4 + seed * 2)); q.ant.rotation.z = -.15 + fl * .1 * Math.sin(t * 7 + seed);
  q.jato.material.opacity = fl * (.42 + .12 * Math.sin(t * 13 + seed)); q.ba.material.opacity = fl * (.45 + .3 * Math.sin(t * 5 + seed));
  rosto(q, humor, t, fala, seed);
}
const AP = robo(); S.add(AP.r);
// robô pequeno no canto: cena e câmera próprias, desenhado por cima de tudo
const S2 = new THREE.Scene(); S2.environment = S.environment; S2.environmentIntensity = .5; { const l = key.clone(); l.castShadow = false; S2.add(l); for (const x of [-3, 3]) { const q = new THREE.PointLight(0xffd67a, 26, 14); q.position.set(x, 3, -1.4); S2.add(q); } }
const MINI = robo(); S2.add(MINI.r); const cam2 = new THREE.PerspectiveCamera(26, 440 / 500, .1, 40); cam2.position.set(.5, 2.1, 8.2); cam2.lookAt(0, 1.72, 0);
const POSE_MINI = { aponta: "aponta" };
function mini(c, lt, t, i) {                                   // canto inferior esquerdo, acima da legenda
  const w = 440, h = 500; anima(MINI, t, { pose: POSE_MINI[c.pose] || c.pose || "explica", antes: i ? "explica" : null, k: lt / .4, humor: c.humor || "normal", fala: boca(t), olha: .16 });
  MINI.r.rotation.y = .16; R.toneMappingExposure = 1.1; R.setViewport(0, 0, w, h); R.setScissor(0, 0, w, h); R.setScissorTest(true); R.clear(); R.render(S2, cam2); R.setScissorTest(false); R.setViewport(0, 0, W, H);
  const e = i ? 1 : eo((t + .25) / .3), q = g.createRadialGradient(185, 1400, 10, 185, 1400, 250); q.addColorStop(0, "rgba(0,0,0,.6)"); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(0, 1150, 460, 400);
  g.drawImage(R.domElement, 0, H - h, w, h, -34, 1468 - 430 * e, w * .86, h * .86);
}

// ---------- elenco de robozinhos (agentes de IA) ----------
const CORES = [[0x8fd3ff, "#8FD3FF"], [0xffa9c6, "#FFA9C6"], [0xa8f0b4, "#A8F0B4"], [0xffc72c, "#FFC72C"], [0xcdb4ff, "#CDB4FF"], [0xffb27a, "#FFB27A"], [0x9df0ea, "#9DF0EA"]];
const usa = tipo => CENAS.some(c => c.elenco === tipo);
const EL = {}; const grupo = tipo => { const q = new THREE.Group(); S.add(q); return EL[tipo] = { g: q, a: [] }; };
const agente = (e, i, x, y, z, s, ry = 0) => { const q = robo({ detalhe: CORES[i % 7][0], luzFace: CORES[i % 7][1], marca: false, fone: false }); q.r.position.set(x, y, z); q.r.scale.setScalar(s); q.r.rotation.y = ry; e.g.add(q.r); e.a.push(q); return q; };
const degrau = (e, y, z) => { mesh(new RoundedBoxGeometry(5.4, y, 1.3, 3, .05), ESC, 0, y / 2, z, e.g); mesh(new THREE.BoxGeometry(5.3, .025, .02), LUZ, 0, y - .06, z + .66, e.g, false); };
const spriteTex = (fn, s = 160) => { const q = tela(s, s); fn(q.x, s); return q.t; };
const sprite = (tex, s, pai) => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, fog: false, toneMapped: false })); p.scale.set(s, s, 1); pai.add(p); return p; };
const TX = {
  cor: spriteTex((x, s) => { x.fillStyle = "#FF6F95"; coracao(x, s / 2, s / 2, s * .34); }),
  nota: spriteTex((x, s) => { x.fillStyle = x.strokeStyle = AM; x.lineWidth = s * .06; x.beginPath(); x.ellipse(s * .3, s * .76, s * .12, s * .09, -.3, 0, 7); x.ellipse(s * .72, s * .68, s * .12, s * .09, -.3, 0, 7); x.fill(); x.beginPath(); x.moveTo(s * .4, s * .75); x.lineTo(s * .4, s * .26); x.lineTo(s * .82, s * .18); x.lineTo(s * .82, s * .67); x.stroke(); x.lineWidth = s * .11; x.beginPath(); x.moveTo(s * .4, s * .3); x.lineTo(s * .82, s * .22); x.stroke(); }),
  certo: spriteTex((x, s) => { x.fillStyle = "#2FBF71"; x.beginPath(); x.arc(s / 2, s / 2, s * .44, 0, 7); x.fill(); x.strokeStyle = "#fff"; x.lineWidth = s * .11; x.lineCap = x.lineJoin = "round"; x.beginPath(); x.moveTo(s * .29, s * .52); x.lineTo(s * .44, s * .67); x.lineTo(s * .72, s * .35); x.stroke(); }),
  papel: spriteTex((x, s) => { x.fillStyle = "#FBF6E6"; x.beginPath(); x.roundRect(s * .2, s * .1, s * .6, s * .8, s * .05); x.fill(); x.fillStyle = "#b9ac8c"; [.5, .38, .46, .3, .44, .36].forEach((w, i) => x.fillRect(s * .28, s * (.2 + i * .11), s * w * .9, s * .035)); }),
};
const sobe = (ps, t, x0, w, y0, h, v = .28) => ps.forEach((p, i) => { const k = (rnd(i + 3) + t * v * (.7 + rnd(i) * .6)) % 1; p.position.set(x0 + (rnd(i * 7 + 1) - .5) * w + .12 * Math.sin(t * 2 + i), y0 + k * h, p.userData.z ?? .9); p.material.opacity = Math.sin(k * Math.PI) ** .6; });

if (usa("trabalho")) { const e = grupo("trabalho"); degrau(e, .95, -1.5);
  [[-1.25, .95, -1.5], [-.42, .95, -1.5], [.42, .95, -1.5], [1.25, .95, -1.5]].forEach((p, i) => agente(e, i, ...p, .5)); agente(e, 4, -1.15, .1, .1, .62, .55); agente(e, 5, 1.15, .1, .1, .62, -.55);
  e.a.forEach(q => { const c = mesh(new THREE.SphereGeometry(.74, 32, 16, 0, 7, 0, Math.PI / 2), AMA, 0, .34, 0, q.cab); c.scale.set(1, .72, .92); mesh(new THREE.CylinderGeometry(.86, .86, .05, 40), AMA, 0, .36, .1, q.cab).scale.z = .95; });
  const chip = e.chip = new THREE.Group(); chip.position.set(0, .95, .35); e.g.add(chip); mesh(new RoundedBoxGeometry(1, .13, 1, 3, .04), std(0x15301f, .5), 0, 0, 0, chip); mesh(new RoundedBoxGeometry(.6, .1, .6, 3, .03), std(0xb9bcc4, .22, .9), 0, .1, 0, chip);
  const tt = spriteTex((x, s) => { x.fillStyle = "#c4c7cf"; x.fillRect(0, 0, s, s); x.fillStyle = "#222"; x.font = `900 ${s * .5}px Inter`; x.textAlign = "center"; x.fillText("IA", s / 2, s * .68); }, 200); const tm = mesh(new THREE.PlaneGeometry(.5, .5), new THREE.MeshBasicMaterial({ map: tt }), 0, .152, 0, chip, false); tm.rotation.x = -Math.PI / 2;
  for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { mesh(new THREE.BoxGeometry(.05, .03, .14), AMA, -.4 + i * .1, 0, s * .54, chip); mesh(new THREE.BoxGeometry(.14, .03, .05), AMA, s * .54, 0, -.4 + i * .1, chip); }
  brilho(AMN, 2.6, .4, 0, 0, -.2, chip);
  e.f = (t, lt) => { chip.rotation.set(.75, .45 * Math.sin(t * .9), 0); chip.position.y = 1.0 + .06 * Math.sin(t * 2.4); e.a.forEach((q, i) => anima(q, t, { pose: i % 3 === 2 ? "explica" : "digita", humor: "normal", seed: i * 1.7, fala: .35 * (Math.sin(t * 11 + i * 3) > .5), baixo: .16 })); }; }
if (usa("arte")) { const e = grupo("arte"); agente(e, 1, -1.05, .1, .1, .72, .25); agente(e, 0, 0, .1, -.7, .78); agente(e, 2, 1.05, .1, .1, .72, -.25);
  const ps = []; for (let i = 0; i < 16; i++) { const p = sprite(i % 3 ? TX.nota : TX.papel, i % 3 ? .42 : .52, e.g); p.userData.z = i % 2 ? .9 : -1.2; ps.push(p); }
  e.f = t => { sobe(ps, t, 0, 3.6, 1.4, 3, .3); e.a.forEach((q, i) => anima(q, t, { pose: ["festa", "explica", "festa"][i], humor: "feliz", seed: i * 2.1, fala: .5 + .5 * Math.sin(t * 8 + i), pulo: .1 * Math.abs(Math.sin(t * 5 + i)) })); }; }
if (usa("filha")) { const e = grupo("filha"); agente(e, 0, -1.02, .1, 0, .84, .5); agente(e, 1, 1.02, .1, 0, .84, -.5); mesh(new THREE.CylinderGeometry(.42, .48, .6, 40), ESC, 0, .3, .55, e.g); { const a = mesh(new THREE.TorusGeometry(.42, .02, 8, 48), LUZ, 0, .6, .55, e.g, false); a.rotation.x = Math.PI / 2; }
  const b = agente(e, 4, 0, .58, .55, .46); const la = std(0xff6f95, .35); for (const s of [-1, 1]) { const c = mesh(new THREE.ConeGeometry(.22, .4, 24), la, s * .2, .72, .1, b.cab); c.rotation.z = s * Math.PI / 2; } mesh(new THREE.SphereGeometry(.11, 20, 14), la, 0, .72, .1, b.cab);
  const ps = []; for (let i = 0; i < 12; i++) ps.push(sprite(TX.cor, .3, e.g));
  e.f = (t, lt) => { sobe(ps, t, 0, 3, 1.3, 2.6, .3); b.r.scale.setScalar(.46 * Math.max(.01, pop(lt, .15, .5))); e.a.forEach((q, i) => anima(q, t, { pose: i === 2 ? "festa" : "maos", humor: i === 2 ? "feliz" : "amor", seed: i * 2, baixo: i === 2 ? -.1 : .22, fala: i === 2 ? .5 : 0, pulo: i === 2 ? .14 * Math.abs(Math.sin(t * 6)) : 0 })); }; }
if (usa("casamento")) { const e = grupo("casamento"); degrau(e, .8, -2);
  [-1.55, 1.55].forEach((x, i) => { agente(e, 2 + i * 3, x, .8, -2, .5, -x * .15); }); agente(e, 4, -1.72, .1, -.5, .5, .5); agente(e, 6, 1.72, .1, -.5, .5, -.5);
  const n = agente(e, 1, -.64, .1, .35, .7, .22), o = agente(e, 0, .64, .1, .35, .7, -.22);
  const ar = new THREE.Group(); ar.position.set(0, 1.42, -1); e.g.add(ar); const arco = mesh(new THREE.TorusGeometry(1.62, .06, 10, 60, Math.PI), std(0xf5f5f5, .4), 0, 0, 0, ar); arco.scale.y = 1.08; for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.06, .06, 1.8, 14), std(0xf5f5f5, .4), s * 1.62, -.9, 0, ar);
  const fl = new THREE.SphereGeometry(.13, 14, 10), fc = [0xff8fb0, 0xffffff, AMN, 0xffc3d5].map(c => std(c, .6)); for (let i = 0; i < 46; i++) { const a = -.25 + (i / 45) * (Math.PI + .5), m = mesh(fl, fc[i % 4], Math.cos(a) * 1.62 + (rnd(i) - .5) * .16, Math.sin(a) * 1.75 + (rnd(i + 50) - .5) * .16, (rnd(i + 99) - .5) * .2 + .05, ar); m.scale.setScalar(.7 + rnd(i + 7) * .8); }
  const veu = mesh(new THREE.ConeGeometry(1.12, 2.0, 40, 1, true, Math.PI * .5, Math.PI), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .72, side: THREE.DoubleSide, roughness: .8, depthWrite: false }), 0, -.1, -.12, n.cab, false); for (let i = 0; i < 9; i++) mesh(fl, fc[i % 2 ? 0 : 1], Math.sin((i - 4) * .3) * .62, .6 + .06 * Math.cos((i - 4) * .5), .25, n.cab);
  const pr = std(0x17171c, .45); mesh(new THREE.CylinderGeometry(.62, .62, .05, 40), pr, 0, .62, 0, o.cab); mesh(new THREE.CylinderGeometry(.42, .4, .55, 40), pr, 0, .9, 0, o.cab); mesh(new THREE.CylinderGeometry(.415, .41, .1, 40), AMA, 0, .7, 0, o.cab); for (const s of [-1, 1]) { const c = mesh(new THREE.ConeGeometry(.12, .24, 20), pr, s * .12, 1.56, .42, o.corpo); c.rotation.z = s * Math.PI / 2; }
  const bq = new THREE.Group(); bq.position.set(.1, 1.02, .78); n.corpo.add(bq); for (let i = 0; i < 14; i++) mesh(fl, fc[i % 4], (rnd(i) - .5) * .42, (rnd(i + 9) - .5) * .32, (rnd(i + 20) - .5) * .25, bq);
  const ps = []; for (let i = 0; i < 12; i++) ps.push(sprite(TX.cor, .3, e.g)); const cf = []; for (let i = 0; i < 90; i++) cf.push(mesh(new THREE.PlaneGeometry(.075, .11), new THREE.MeshBasicMaterial({ color: CORES[i % 7][0], side: THREE.DoubleSide, toneMapped: false }), 0, 0, 0, e.g, false));
  e.f = (t, lt) => { sobe(ps, t, 0, 2.6, 1.7, 2.8, .3); cf.forEach((c, i) => { const k = (rnd(i) + lt * (.16 + .1 * rnd(i + 5))) % 1; c.position.set((rnd(i + 31) - .5) * 4.2 + .2 * Math.sin(t * 2 + i), 5.6 - k * 5.6, (rnd(i + 77) - .5) * 3); c.rotation.set(t * 4 + i, t * 3 + i, 0); });
    e.a.forEach((q, i) => anima(q, t, i < 4 ? { pose: "festa", humor: "feliz", seed: i, fala: .6, pulo: .14 * Math.abs(Math.sin(t * 6 + i)) } : { pose: i === 4 ? "maos" : "parado", humor: "amor", seed: i, olha: i === 4 ? .2 : -.2 })); }; }
if (usa("alerta")) { const e = grupo("alerta"); [[-1.2, .1, .5, .66, .75], [1.2, .1, .5, .66, -.75], [-.62, .1, 1.25, .5, 2.6], [.62, .1, 1.25, .5, -2.6]].slice(0, 2).forEach((p, i) => agente(e, i * 2, ...p)); degrau(e, .7, -2); [-1.2, 1.2].forEach((x, i) => agente(e, 4 + i, x, .7, -2, .5, -x * .3));
  const gl = new THREE.Group(); gl.position.set(0, 2.1, -.5); e.g.add(gl); mesh(new THREE.SphereGeometry(.86, 40, 28), std(0x2a0d10, .4, .2), 0, 0, 0, gl); const ln = luz(0xff5a4d); for (let i = 0; i < 6; i++) { const m = mesh(new THREE.TorusGeometry(.88, .012, 8, 64), ln, 0, 0, 0, gl, false); m.rotation.y = i * Math.PI / 6; } for (const y of [-.55, -.28, 0, .28, .55]) { const m = mesh(new THREE.TorusGeometry(Math.sqrt(.88 ** 2 - y * y), .012, 8, 64), ln, 0, y, 0, gl, false); m.rotation.x = Math.PI / 2; }
  const hb = brilho(0xff3b30, 4.4, .5, 0, 2.1, -.9, e.g), pl = new THREE.PointLight(0xff3b30, 0, 9); pl.position.set(0, 3.2, 1.8); e.g.add(pl);
  e.f = t => { gl.rotation.y = t * .8; const p = .5 + .5 * Math.sin(t * 9); pl.intensity = 14 + 26 * p; hb.material.opacity = .3 + .35 * p; e.a.forEach((q, i) => anima(q, t, { pose: i < 2 ? "apontaE" : "susto", humor: "surpreso", seed: i * 1.3 })); }; }
if (usa("desligados")) { const e = grupo("desligados"); degrau(e, .95, -1.5); [-1.2, 0, 1.2].forEach((x, i) => agente(e, i, x, .95, -1.5, .55)); [-1, 0, 1].forEach((x, i) => agente(e, 3 + i, x * 1.1, .1, .1, .7));
  e.f = (t, lt) => e.a.forEach((q, i) => { const off = lt > .25 + i * .16; anima(q, t, off ? { pose: "caido", antes: "parado", k: (lt - .25 - i * .16) / .4, humor: "apagado", baixo: .42 * eo((lt - .25 - i * .16) / .5), seed: i } : { pose: "parado", humor: "surpreso", seed: i }); q.lz.color.set(off ? 0x333338 : CORES[i % 7][0]); }); }

if (usa("inspecao")) { const e = grupo("inspecao"); degrau(e, .7, -2); [-1.3, 0, 1.3].forEach((x, i) => agente(e, [1, 4, 6][i], x, .7, -2, .46));
  const alvo = agente(e, 0, 0, .1, .1, .82), fis = agente(e, 3, 1.3, .1, .7, .56, -.7), po = new THREE.Group(); po.position.set(0, 0, .1); e.g.add(po);   // robô passa por um portal de vistoria; o fiscal usa uma lupa
  for (const s of [-1, 1]) mesh(new RoundedBoxGeometry(.16, 2.7, .3, 3, .05), AMA, s * 1.02, 1.35, 0, po); mesh(new RoundedBoxGeometry(2.2, .2, .3, 3, .05), AMA, 0, 2.75, 0, po);
  const feixe = mesh(new THREE.BoxGeometry(1.9, .035, .5), luz(0x7dffb0), 0, 1, 0, po, false), halo = brilho(0x7dffb0, 2.2, .35, 0, 1, .5, po), ok = sprite(TX.certo, .7, e.g); ok.position.set(0, 3.14, .3);
  const lu = new THREE.Group(); lu.position.set(0, -.12, .16); fis.br[0].m.add(lu); mesh(new THREE.TorusGeometry(.26, .05, 12, 40), ESC, 0, -.36, 0, lu); mesh(new THREE.CylinderGeometry(.035, .035, .3, 12), ESC, 0, 0, 0, lu); mesh(new THREE.CircleGeometry(.25, 40), new THREE.MeshBasicMaterial({ color: 0xbfe6ff, transparent: true, opacity: .4, side: THREE.DoubleSide }), 0, -.36, 0, lu, false);
  e.f = (t, lt) => { const y = 1.4 + 1.1 * Math.sin(t * 3.2); feixe.position.y = halo.position.y = y; const k = Math.max(.01, pop(lt, 1.1, .35)); ok.scale.set(.56 * k, .56 * k, 1);
    e.a.forEach((q, i) => anima(q, t, i === 3 ? { pose: "parado", humor: lt > 1.1 ? "feliz" : "curioso", seed: 2 } : i === 4 ? { pose: "apontaE", humor: "curioso", seed: 5, olha: -.2 } : { pose: "maos", humor: "normal", seed: i })); }; }
if (usa("teto")) { const e = grupo("teto"), q = agente(e, 0, 0, .1, 0, .5); agente(e, 1, -1.05, .1, -1.3, .5, .4); agente(e, 2, 1.32, .1, .4, .5, -.5);   // robô cresce até encostar num limite
  const ba = new THREE.Group(); ba.position.set(0, 3.3, 0); e.g.add(ba); mesh(new RoundedBoxGeometry(3.7, .34, .5, 3, .06), AMA, 0, 0, 0, ba); const fx = tela(900, 90); fx.x.fillStyle = AM; fx.x.fillRect(0, 0, 900, 90); fx.x.fillStyle = "#141414"; fx.x.font = "900 64px Inter"; fx.x.textAlign = "center"; fx.x.textBaseline = "middle"; fx.x.fillText("LIMITE", 450, 48); for (let i = 0; i < 4; i++) for (const s of [0, 640]) { fx.x.beginPath(); const a = s + 20 + i * 62; fx.x.moveTo(a, 90); fx.x.lineTo(a + 30, 0); fx.x.lineTo(a + 58, 0); fx.x.lineTo(a + 28, 90); fx.x.fill(); }
  mesh(new THREE.PlaneGeometry(3.6, .3), new THREE.MeshBasicMaterial({ map: fx.t, toneMapped: false }), 0, 0, .256, ba, false); for (const s of [-1, 1]) mesh(new THREE.CylinderGeometry(.06, .06, 3.3, 14), ESC, s * 1.78, -1.65, 0, ba); const hb = brilho(AMN, 4, 0, 0, 3.2, .3, e.g);
  e.f = (t, lt) => { const k = eo(lt / 1.1), bate = lt > 1.0 ? Math.exp(-(lt - 1.0) * 4) : 0; q.r.scale.setScalar(.45 + .55 * k); ba.position.y = 3.3 + .1 * bate * Math.sin(lt * 34); hb.material.opacity = .8 * bate;
    e.a.forEach((r, i) => anima(r, t, i ? { pose: "aponta", humor: "surpreso", seed: i * 2 } : { pose: lt > 1 ? "pensa" : "explica", humor: lt > 1 ? "surpreso" : "feliz", seed: 0 })); }; }

// ---------- 2D ----------
const quebra = (x, s, max) => { const o = []; for (const p of s.split("\n")) { let c = ""; for (const w of p.split(" ")) { const n = c ? c + " " + w : w; if (c && x.measureText(n).width > max) { o.push(c); c = w; } else c = n; } o.push(c); } return o; };
const limpa = s => s.toLowerCase().replace(/[^\wà-ú0-9%$]/g, "");
function titulo(x, s, cx, y, size, max, lt, hl = [], linhas = 3, t0 = .05) {   // palavras que pulam; devolve a altura usada
  s = s.toUpperCase(); let ls; do { x.font = `900 ${size}px Inter`; ls = quebra(x, s, max); size -= 4; } while ((ls.length > linhas || Math.max(...ls.map(l => x.measureText(l).width)) > max) && size > 30); size += 4;
  const h = new Set(hl.map(limpa)); let k = 0; x.textBaseline = "middle"; x.textAlign = "center";
  ls.forEach((l, i) => { let px = cx - x.measureText(l).width / 2; for (const w of l.split(" ")) { const ww = x.measureText(w).width, e = lt === null ? 1 : pop(lt, t0 + .06 * k++, .3); if (e > .02) { x.save(); x.translate(px + ww / 2, y + i * size * 1.08 + size / 2); x.scale(e, e); x.shadowColor = "rgba(0,0,0,.75)"; x.shadowBlur = 18; x.shadowOffsetY = 5; x.fillStyle = h.has(limpa(w)) ? AM : BR; x.fillText(w, 0, 0); x.restore(); } px += ww + x.measureText(" ").width; } });
  return ls.length * size * 1.08;
}
const chapeu = (x, s, cx, y, k = 1, size = 38, cor = AM) => { if (!s || k <= .02) return; x.save(); x.translate(cx, y); x.scale(k, k); x.font = `900 ${size}px Inter`; const w = x.measureText(s.toUpperCase()).width; x.fillStyle = cor; x.beginPath(); x.roundRect(-w / 2 - 24, -size * .8, w + 48, size * 1.6, 12); x.fill(); x.fillStyle = cor === AM ? "#141414" : "#fff"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(s.toUpperCase(), 0, 2); x.restore(); };
const cobre = (x, im, w, h, z, dx) => { const s = Math.max(w / im.width, h / im.height) * z; x.drawImage(im, w / 2 - im.width * s / 2 + dx, h / 2 - im.height * s / 2, im.width * s, im.height * s); };
function desenhaTelao(c, lt, d, t) {
  const x = tl.x, w = 1050, h = 790; x.fillStyle = "#202024"; x.fillRect(0, 0, w, h); const p = cl(lt / d), q = x.createRadialGradient(w / 2, h / 2, 20, w / 2, h / 2, 640); q.addColorStop(0, "rgba(255,199,44,.17)"); q.addColorStop(1, "rgba(255,199,44,0)"); x.fillStyle = q; x.fillRect(0, 0, w, h);
  x.fillStyle = "rgba(255,255,255,.05)"; for (let i = 0; i < 24; i++) for (let j = 0; j < 18; j++) x.fillRect(i * 46 + 8 - (t * 14) % 46, j * 46 + 8, 4, 4);
  if (c.foto) { cobre(x, FOTOS[c.foto], w, h, 1.05 + .12 * p, -24 + 48 * p); const s = x.createLinearGradient(0, h * .35, 0, h); s.addColorStop(0, "rgba(20,20,22,0)"); s.addColorStop(1, "rgba(20,20,22,.93)"); x.fillStyle = s; x.fillRect(0, 0, w, h);
    if (c.titulo) titulo(x, c.titulo, w / 2, h - (c.titulo.length > 24 ? 330 : 250), 78, w - 100, lt, c.destaque, 2, .15);
    if (c.credito) { x.font = "600 25px Inter"; const cw = x.measureText(c.credito).width; x.fillStyle = "rgba(0,0,0,.6)"; x.beginPath(); x.roundRect(w - cw - 54, 22, cw + 32, 42, 8); x.fill(); x.fillStyle = "#eee"; x.textAlign = "left"; x.textBaseline = "middle"; x.fillText(c.credito, w - cw - 38, 44); } }
  else if (c.chat) {                                   // conversa entre agentes: só barras e desenhos, sem inventar falas
    const n = 16, v = lt * 3.2 + 3; x.save(); for (let i = 0; i < n; i++) { const y = h - 40 - (v - i) * 118; if (y < 90 || i > v) continue; const e = pop(v - i, 0, .5), lado = i % 2, bw = 330 + rnd(i) * 260, cor = CORES[i % 7][1]; x.save(); x.translate(lado ? w - 40 : 40, y); x.scale(e, e); const bx = lado ? -bw : 0; x.fillStyle = "#34343b"; x.beginPath(); x.roundRect(bx, -46, bw, 92, 26); x.fill(); x.fillStyle = cor; x.beginPath(); x.roundRect(bx + 18, -26, 52, 52, 16); x.fill(); x.fillStyle = "#141414"; x.fillRect(bx + 31, -8, 7, 14); x.fillRect(bx + 50, -8, 7, 14); if (i % 3 === 2) { x.fillStyle = "#FF6F95"; coracao(x, bx + bw - 52, 0, 24); } x.fillStyle = "rgba(255,255,255,.32)"; x.beginPath(); x.roundRect(bx + 88, -20, (bw - 190) * .95, 14, 7); x.roundRect(bx + 88, 8, (bw - 190) * (.4 + .4 * rnd(i + 4)), 14, 7); x.fill(); x.restore(); } x.restore();
    const s = x.createLinearGradient(0, 0, 0, 330); s.addColorStop(0, "rgba(32,32,36,1)"); s.addColorStop(.7, "rgba(32,32,36,.95)"); s.addColorStop(1, "rgba(32,32,36,0)"); x.fillStyle = s; x.fillRect(0, 0, w, 330); titulo(x, c.titulo || "", w / 2, 50, 84, w - 90, lt, c.destaque, 2); }
  else if (c.numero) { chapeu(x, c.chapeu, w / 2, 100, pop(lt, .05)); const num = parseFloat(c.numero.replace(/\./g, "").replace(",", ".")), dec = (c.numero.split(",")[1] || "").length, s = (c.prefixo || "") + (num * eo(lt / .8)).toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (c.sufixo || ""); let z = 330; do { x.font = `900 ${z}px Inter`; z -= 10; } while (x.measureText(s).width > w - 120); x.save(); x.translate(w / 2, 330); const e = pop(lt, 0, .4); x.scale(e, e); x.fillStyle = AM; x.textAlign = "center"; x.textBaseline = "middle"; x.shadowColor = "rgba(255,199,44,.6)"; x.shadowBlur = 40; x.fillText(s, 0, 0); x.restore(); titulo(x, c.titulo || "", w / 2, 540, 74, w - 110, lt, c.destaque, 2, .35); }
  else if (c.lista) { titulo(x, c.titulo || "", w / 2, 46, 70, w - 90, lt, c.destaque || [], 1); const st = Math.min(185, 600 / c.lista.length); c.lista.forEach((s, i) => { const a = eo((lt - .35 - i * Math.min(.7, (d - 1) / c.lista.length)) / .35); if (a <= 0) return; const y = 170 + st * i + st / 2 - 10; x.save(); x.globalAlpha = a; x.translate(-90 * (1 - a), 0); x.fillStyle = "#38383f"; x.beginPath(); x.roundRect(50, y - st * .42, w - 100, st * .84, 24); x.fill(); x.fillStyle = AM; x.beginPath(); x.arc(120, y, 34, 0, 7); x.fill(); x.fillStyle = "#141414"; x.font = "900 40px Inter"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(i + 1, 120, y + 2); x.fillStyle = BR; x.textAlign = "left"; x.font = "700 46px Inter"; const ls = quebra(x, s, w - 280); ls.forEach((l, j) => x.fillText(l, 185, y + (j - (ls.length - 1) / 2) * 52)); x.restore(); }); }
  else { x.font = "900 104px Inter"; const n = Math.min(4, quebra(x, (c.titulo || "").toUpperCase(), w - 110).length); titulo(x, c.titulo || "", w / 2, h / 2 - n * 56 + (c.chapeu ? 40 : 0), 104, w - 110, lt, c.destaque, 4); chapeu(x, c.chapeu, w / 2, 100, pop(lt, .05)); }
  tl.t.needsUpdate = true;
}

// ---------- fundo real (vídeo/foto) e gráficos por cima ----------
const FH2 = 1440;
async function fundoReal(c, lt, d) {
  g.fillStyle = "#121214"; g.fillRect(0, 0, W, H); const p = cl(lt / d), z = 1.02 + .07 * p;
  const im = c.quadros ? await quadroVideo(c)(1 + Math.min(c.nq - 1, Math.floor(lt * FPS))) : FOTOS[c.foto], s = Math.max(W / im.width, FH2 / im.height) * z, w = im.width * s, h = im.height * s;
  g.save(); g.beginPath(); g.rect(0, 0, W, FH2); g.clip(); g.drawImage(im, c.quadros ? (W - w) / 2 : (W - w) * lerp(.35, .65, p), (FH2 - h) / 2, w, h); g.fillStyle = `rgba(12,12,16,${c.escurece ?? .06})`; g.fillRect(0, 0, W, FH2); g.restore();
  const q = g.createLinearGradient(0, 1000, 0, FH2); q.addColorStop(0, "rgba(18,18,20,0)"); q.addColorStop(1, "rgba(18,18,20,1)"); g.fillStyle = q; g.fillRect(0, 1000, W, FH2 - 1000);
}
const carinha = (x, cx, cy, r, cor, t, i) => { x.save(); x.translate(cx, cy); x.shadowColor = "rgba(0,0,0,.5)"; x.shadowBlur = 16; x.fillStyle = "#f4f4f2"; x.beginPath(); x.roundRect(-r, -r * .8, r * 2, r * 1.6, r * .6); x.fill(); x.shadowBlur = 0; x.fillStyle = "#08080a"; x.beginPath(); x.roundRect(-r * .8, -r * .58, r * 1.6, r * 1.16, r * .36); x.fill(); x.fillStyle = cor; const f = (t * 1.3 + i) % 3 < .12 ? .12 : 1; for (const s of [-1, 1]) { x.beginPath(); x.ellipse(s * r * .34, -r * .08, r * .13, r * .22 * f, 0, 0, 7); x.fill(); } x.fillRect(-r * .16, r * .27, r * .32, r * .08); x.restore(); };
const NOS = Array.from({ length: 30 }, (_, i) => { const l = Math.floor(i / 6), k = i % 6; return [120 + k * 168 + (l % 2 ? 70 : 0) + (rnd(i) - .5) * 60, 600 + l * 128 + (rnd(i + 40) - .5) * 50]; }).filter(q => q[0] < W - 60 && !(q[0] < 420 && q[1] > 1020));
const GR = {
  empilha(lt, t, d) {                                     // empilhar fotos do céu: as cartas se juntam, as estrelas somem e fica só o ponto que se move
    const w = 600, h = 480, cx = 610, cy = 880, junta = eo((lt - .9) / 1), some = cl((lt - 1.9) / .8), n = 5;
    for (let k = 0; k < n; k++) { const e = pop(lt, k * .13, .3); if (e <= .02) continue; const m = 1 - junta; g.save(); g.translate(cx + (k - 2) * 62 * m, cy + (k - 2) * 74 * m); g.rotate((k - 2) * .07 * m); g.scale(e, e); g.globalAlpha = k ? lerp(1, .5, junta) : 1; g.shadowColor = "rgba(0,0,0,.7)"; g.shadowBlur = 26; g.fillStyle = "#0d0f18"; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 20); g.fill(); g.shadowBlur = 0; g.strokeStyle = "#f4f4f2"; g.lineWidth = 7; g.stroke();
      g.globalAlpha *= 1 - some; g.fillStyle = "#fff"; for (let i = 0; i < 60; i++) { g.beginPath(); g.arc((rnd(i + 5) - .5) * (w - 50), (rnd(i + 90) - .5) * (h - 50), 2 + 4 * rnd(i + 200) ** 3, 0, 7); g.fill(); }
      g.globalAlpha = lerp(.55, 0, some); g.fillStyle = AM; g.beginPath(); g.arc(-150 + k * 75, 60 - k * 32, 6, 0, 7); g.fill(); g.restore(); }
    if (some > 0) { const x = cx - 150 + 300 * ((lt - 1.9) / Math.max(1.2, d - 1.9)), y = cy + 60 - 128 * ((lt - 1.9) / Math.max(1.2, d - 1.9)); g.save(); g.globalAlpha = some; g.shadowColor = AM; g.shadowBlur = 40; g.fillStyle = "#FFE9AE"; g.beginPath(); g.arc(x, y, 17, 0, 7); g.fill(); g.shadowBlur = 0; g.strokeStyle = AM; g.lineWidth = 7; g.beginPath(); g.arc(x, y, 54 + 6 * Math.sin(t * 7), 0, 7); g.stroke(); g.restore(); } },
  mira(lt, t, d, c) {                                     // mira que percorre a imagem e trava num ponto
    const k = eo((lt - .2) / 1.1), x = lerp(260, 700, k) + 120 * Math.sin(lt * 5) * (1 - k), y = lerp(620, 900, k), e = pop(lt, 0, .3), ok = lt > 1.3; g.save(); g.translate(x, y); g.scale(e, e); if (ok) { g.shadowColor = AM; g.shadowBlur = 36; g.fillStyle = "#FFE9AE"; g.beginPath(); g.arc(0, 0, 13, 0, 7); g.fill(); } g.shadowColor = "rgba(0,0,0,.7)"; g.shadowBlur = 14; g.strokeStyle = AM; g.lineWidth = 11; const r = ok ? 105 + 7 * Math.sin(t * 8) : 150; g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); for (let a = 0; a < 4; a++) { g.rotate(Math.PI / 2); g.beginPath(); g.moveTo(r - 30, 0); g.lineTo(r + 42, 0); g.stroke(); } g.restore(); },
  tamanho(lt, t, d, c) {                                  // dois astros em escala real de diâmetro: "razao" = menor / maior
    const R1 = 235, r2 = R1 * (c.razao || .33), e = pop(lt, .05, .4), f = pop(lt, .55, .4); g.save(); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 24; g.fillStyle = "rgba(15,15,18,.8)"; g.beginPath(); g.roundRect(70, 560, W - 140, 600, 36); g.fill(); g.shadowBlur = 0; g.textAlign = "center"; g.textBaseline = "middle";
    [[400, R1 * e, ["#f3e2c4", "#8a6a4c"], c.maior], [820, r2 * f, ["#fff3cf", "#c08a1c"], c.menor]].forEach(([x, r, [a, b], nome]) => { if (r < 2) return; const q = g.createRadialGradient(x - r * .4, 830 - r * .4, r * .1, x, 830, r); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.beginPath(); g.arc(x, 830, r, 0, 7); g.fill(); g.fillStyle = "rgba(60,40,20,.16)"; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(x + (rnd(i + 3) - .5) * r * 1.1, 830 + (rnd(i + 23) - .5) * r * 1.1, r * (.06 + .1 * rnd(i)), 0, 7); g.fill(); } g.fillStyle = "#fff"; g.font = "900 42px Inter"; g.fillText(nome, x, 1112); }); g.restore(); },
  porta(lt, t, d, c) {                                    // porta que vai fechando enquanto uma pessoa espera (rótulo em "placa")
    const e = pop(lt, 0, .35), k = lerp(1, .3, eo((lt - .35) / 1.3)), x0 = 590, y0 = 690, w = 330, h = 560; g.save(); g.translate(W / 2, 900); g.scale(e, e); g.translate(-W / 2, -900); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 34; g.fillStyle = "#17171b"; g.beginPath(); g.roundRect(x0 - 30, y0 - 30, w + 60, h + 30, [18, 18, 0, 0]); g.fill(); g.shadowBlur = 0;
    const q = g.createLinearGradient(x0, 0, x0 + w, 0); q.addColorStop(0, "#FFF3C9"); q.addColorStop(1, "#FFD257"); g.fillStyle = q; g.fillRect(x0, y0, w, h); const a = w * (1 - k * .9), f = 46 * k;   // folha da porta, presa no lado direito
    g.fillStyle = "#6b4a2b"; g.beginPath(); g.moveTo(x0 + w, y0); g.lineTo(x0 + w - a, y0 + f); g.lineTo(x0 + w - a, y0 + h + f * .4); g.lineTo(x0 + w, y0 + h); g.fill(); g.fillStyle = AM; g.beginPath(); g.arc(x0 + w - a + 30, y0 + h * .55, 13, 0, 7); g.fill();
    const s = c.placa || "1º EMPREGO"; g.font = "900 50px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = AM; g.beginPath(); g.roundRect(x0 + w / 2 - 195, y0 - 118, 390, 84, 14); g.fill(); g.fillStyle = "#141414"; g.fillText(s, x0 + w / 2, y0 - 74);
    const px = 400, py = y0 + h, b = 5 * Math.sin(t * 5); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 24; g.fillStyle = "#f4f4f2"; g.beginPath(); g.arc(px, py - 330 + b, 62, 0, 7); g.fill(); g.beginPath(); g.roundRect(px - 78, py - 250 + b, 156, 250 - b, [70, 70, 0, 0]); g.fill(); g.restore(); },
  falta(lt, t, d, c) {                                    // duas barras em escala real: esperado (100) x hoje (100 - numero)
    const n = +c.numero, b = 1200, H = 480, px = [420, 760], k = eo((lt - .1) / .7), h = [H * k, H * k * lerp(1, 1 - n / 100, eo((lt - .9) / .7))]; g.save(); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 24; g.fillStyle = "rgba(15,15,18,.82)"; g.beginPath(); g.roundRect(240, 570, 740, 790, 36); g.fill(); g.shadowBlur = 0; g.textAlign = "center"; g.textBaseline = "middle";
    [["ESPERADO", "#f4f4f2"], ["HOJE", AM]].forEach(([r, cor], i) => { g.fillStyle = cor; g.beginPath(); g.roundRect(px[i] - 105, b - h[i], 210, h[i], [18, 18, 0, 0]); g.fill(); g.fillStyle = "#fff"; g.font = "900 44px Inter"; g.fillText(r, px[i], b + 46); });
    const e = pop(lt, 1.4, .35); if (e > .02) { g.strokeStyle = "#FF5A4D"; g.lineWidth = 7; g.setLineDash([22, 14]); g.beginPath(); g.moveTo(px[1] - 115, b - H); g.lineTo(px[1] + 115, b - H); g.stroke(); g.setLineDash([]); g.save(); g.translate(px[1], b - H - 76); g.scale(e, e); g.fillStyle = "#FF5A4D"; g.font = "900 96px Inter"; g.fillText("-" + n + "%", 0, 0); g.restore(); }
    g.fillStyle = "rgba(255,255,255,.75)"; g.font = "600 27px Inter"; g.fillText(c.fonte || "", 610, 1322); g.restore(); },
  rede(lt, t) { const n = NOS.length, pos = NOS.map(([x, y], i) => [x + 9 * Math.sin(t * 1.6 + i), y + 9 * Math.cos(t * 1.3 + i * 2)]), v = i => lt - .12 - i * .045;
    g.lineWidth = 4; for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const dd = Math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]); if (dd < 205 && v(j) > .1) { g.strokeStyle = `rgba(255,199,44,${.75 * cl((v(j) - .1) / .2)})`; g.beginPath(); g.moveTo(...pos[i]); g.lineTo(...pos[j]); g.stroke(); const k = (t * .9 + i * .37) % 1; g.fillStyle = "#fff"; g.beginPath(); g.arc(lerp(pos[i][0], pos[j][0], k), lerp(pos[i][1], pos[j][1], k), 6, 0, 7); g.fill(); } }
    pos.forEach((q, i) => { const e = pop(v(i), 0, .3); if (e > .02) carinha(g, q[0], q[1], 46 * e, CORES[i % 7][1], t, i); }); },
  chat(lt, t) { const v = lt * 3.4 + 2.5; g.save(); g.beginPath(); g.rect(0, 520, W, 900); g.clip(); for (let i = 0; i < 24; i++) { const y = 1340 - (v - i) * 142; if (y < 470 || i > v) continue; const e = pop(v - i, 0, .5), lado = i % 2, bw = 430 + rnd(i) * 230, cor = CORES[i % 7][1]; g.save(); g.globalAlpha = cl((y - 520) / 120); g.translate(lado ? W - 50 : (y > 960 ? 380 : 60), y); g.scale(e, e); const bx = lado ? -bw : 0; if (!lado || y < 960 || true) { g.shadowColor = "rgba(0,0,0,.5)"; g.shadowBlur = 20; g.fillStyle = lado ? "#FFC72C" : "#f4f4f2"; g.beginPath(); g.roundRect(bx, -58, bw, 112, 34); g.fill(); g.shadowBlur = 0; carinha(g, bx + 66, -2, 40, cor, t, i); g.fillStyle = "rgba(20,20,20,.38)"; g.beginPath(); g.roundRect(bx + 128, -26, bw - 190, 16, 8); g.roundRect(bx + 128, 8, (bw - 190) * (.4 + .5 * rnd(i + 4)), 16, 8); g.fill(); if (i % 3 === 2) { g.fillStyle = "#FF5C88"; coracao(g, bx + bw - 26, -52, 26); } } g.restore(); } g.restore(); },
  notas: (lt, t) => solta(TX.nota, lt, t, 11, 150), papeis: (lt, t) => solta(TX.papel, lt, t, 9, 210), coracoes: (lt, t) => solta(TX.cor, lt, t, 12, 120),
  pausa(lt, t) { const e = pop(lt, .1, .4) * (1 + .03 * Math.sin(t * 6)); g.save(); g.translate(W / 2, 800); g.scale(e, e); g.shadowColor = "rgba(255,199,44,.7)"; g.shadowBlur = 60; g.fillStyle = "rgba(15,15,18,.88)"; g.beginPath(); g.arc(0, 0, 190, 0, 7); g.fill(); g.shadowBlur = 0; g.strokeStyle = g.fillStyle = AM; g.lineWidth = 18; g.beginPath(); g.arc(0, 0, 190, 0, 7); g.stroke(); g.lineWidth = 26; g.lineCap = "round"; g.beginPath(); g.arc(0, 8, 84, -Math.PI * .28, Math.PI * 1.28); g.stroke(); g.beginPath(); g.moveTo(0, -104); g.lineTo(0, -8); g.stroke(); g.restore(); },
  alerta(lt, t) { const p = .5 + .5 * Math.sin(t * 9); g.strokeStyle = `rgba(228,59,47,${.35 + .5 * p})`; g.lineWidth = 26; g.strokeRect(13, 13, W - 26, FH2 - 26); const e = pop(lt, .15, .4); g.save(); g.translate(W / 2, 820); g.scale(e, e); g.lineJoin = "round"; g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 40; g.fillStyle = g.strokeStyle = "#E43B2F"; g.lineWidth = 46; g.beginPath(); g.moveTo(0, -165); g.lineTo(190, 160); g.lineTo(-190, 160); g.closePath(); g.stroke(); g.fill(); g.shadowBlur = 0; g.fillStyle = "#fff"; g.beginPath(); g.roundRect(-20, -80, 40, 140, 18); g.fill(); g.beginPath(); g.arc(0, 108, 24, 0, 7); g.fill(); g.restore(); },
  barra(lt, t) {                                          // esquema (sem números): a IA sobe e para na linha do limite
    const px = [430, 760], b = 1190, k = eo((lt - .15) / 1), h = [300, 90 + 420 * eo((lt - .3) / 1.6)], ly = b - 530; g.save(); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 24; g.fillStyle = "rgba(15,15,18,.78)"; g.beginPath(); g.roundRect(290, 560, 700, 750, 36); g.fill(); g.shadowBlur = 0;
    [["PESSOAS", "#f4f4f2"], ["IA", AM]].forEach(([n, cor], i) => { const hh = i ? h[1] : h[0] * k; g.fillStyle = cor; g.beginPath(); g.roundRect(px[i] - 95, b - hh, 190, hh, [22, 22, 0, 0]); g.fill(); g.fillStyle = "#fff"; g.font = "900 46px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(n, px[i], b + 56); });
    carinha(g, px[1], b - h[1] + 85, 62, "#8FD3FF", t, 1); const e = pop(lt, .6, .35); if (e > .02) { g.strokeStyle = "#FF5A4D"; g.lineWidth = 10; g.setLineDash([34, 20]); g.beginPath(); g.moveTo(640 - 320 * e, ly); g.lineTo(640 + 320 * e, ly); g.stroke(); g.setLineDash([]); g.fillStyle = "#FF5A4D"; g.textAlign = "left"; g.font = "900 48px Inter"; g.fillText("LIMITE", 325, ly - 42); } g.restore(); },
  selo(lt, t, d, c) { const e = lerp(2.4, 1, eo((lt - .1) / .22)), a = cl((lt - .1) / .12); if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate(W / 2, 840); g.rotate(-.12); g.scale(e, e); g.font = "900 118px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; const s = c.selo || "PROPOSTA", w = g.measureText(s).width; g.fillStyle = "rgba(15,15,18,.82)"; g.strokeStyle = AM; g.lineWidth = 14; g.beginPath(); g.roundRect(-w / 2 - 50, -110, w + 100, 220, 26); g.fill(); g.stroke(); g.fillStyle = AM; g.fillText(s, 0, 6); g.restore(); },
  numero(lt, t, d, c) { const num = parseFloat(c.numero.replace(/\./g, "").replace(",", ".")), dec = (c.numero.split(",")[1] || "").length, s = (c.prefixo || "") + (num * eo(lt / .7)).toLocaleString("pt-BR", { minimumFractionDigits: dec, maximumFractionDigits: dec }) + (c.sufixo || ""); let z = 340; do { g.font = `900 ${z}px Inter`; z -= 10; } while (g.measureText(s).width > W - 140); const e = pop(lt, 0, .4); g.save(); g.translate(W / 2, 800); g.scale(e, e); g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.strokeStyle = "rgba(15,15,18,.9)"; g.lineWidth = 34; g.strokeText(s, 0, 0); g.fillStyle = AM; g.fillText(s, 0, 0); g.restore(); },
};
function solta(tex, lt, t, n, tam) { for (let i = 0; i < n; i++) { const k = (rnd(i + 3) + lt * .3 * (.7 + .6 * rnd(i))) % 1, x = 90 + rnd(i * 7 + 1) * (W - 180) + 40 * Math.sin(t * 2 + i), y = 1330 - k * 780, s = tam * (.7 + .6 * rnd(i + 11)); g.save(); g.globalAlpha = Math.sin(k * Math.PI) ** .6; g.translate(x, y); g.rotate(.3 * Math.sin(t * 2.2 + i)); g.shadowColor = "rgba(0,0,0,.5)"; g.shadowBlur = 18; g.drawImage(tex.image, -s / 2, -s / 2, s, s); g.restore(); } }

// ---------- câmera e direção ----------
const TOM = { normal: [AMN, 1], serio: [0xff8a3c, .6], alerta: [0xff4a3a, .8] };
const v3 = new THREE.Vector3();
function direcao(i, t) {
  const c = CENAS[i], lt = t - c.t0, d = c.t1 - c.t0, p = cl(lt / d), soco = 1 - eo(lt / .3), ant = CENAS[i - 1], fala = boca(t);
  const el = c.tipo === "elenco", tela_ = c.tipo === "telao"; for (const k in EL) EL[k].g.visible = el && c.elenco === k;
  AP.r.visible = c.tipo === "robo"; telao.visible = tela_; plat.visible = c.tipo === "robo"; const real = !!(c.quadros || (c.foto && !tela_)); S.background = real ? null : FUNDO; chao.visible = !real; barras.forEach(b => b.visible = !real); const lado = i % 2 ? 1 : -1;
  let dist, ay, ax = 0, cx, cy;
  if (tela_) { telao.position.set(0, 2.95 + .03 * Math.sin(t), -1); telao.scale.setScalar(.94 + .06 * eo(lt / .3)); dist = 11.3 - .35 * p; ay = 2.12; cx = lado * .5 * (p - .5); cy = 2.4; }
  else if (el) { dist = 11.9 - .7 * p; ay = 1.78; ax = -.12; cx = lado * (.9 - 1.8 * p); cy = 2.9; }
  else { AP.r.scale.setScalar(1); AP.r.position.set(0, .16, 0); AP.r.rotation.y = lado * .12 * Math.sin(t * .8); plat.position.x = 0; plat.scale.setScalar(1); const perto = c.plano !== "medio"; dist = (perto ? 8.0 : 10.6) - .5 * p; ay = perto ? 2.35 : 2.35; cx = lado * (.7 - 1.0 * p); cy = 2.5; }
  cam.position.set(cx, cy, dist * (1 - .12 * soco)); cam.lookAt(v3.set(ax, ay, 0));
  const [cor, ex] = TOM[c.elenco === "alerta" ? "alerta" : c.humor === "serio" ? "serio" : "normal"]; rimE.color.set(cor); R.toneMappingExposure = c.elenco === "desligados" ? lerp(1.05, .62, eo((lt - .5) / 1)) : 1.05;
  barras.forEach((b, k) => { const a = .5 + 2.4 * fala * (.35 + .65 * Math.abs(Math.sin(t * 7 + k * 1.9))) + .35 * Math.sin(t * 2 + k); b.scale.y = Math.max(.25, a) * 1.6; b.position.y = 1.2 + b.scale.y / 2; b.material.color.set(cor).multiplyScalar(.42 * ex); });
  poeira.forEach((s, k) => s.position.set((rnd(k) - .5) * 7 + .3 * Math.sin(t * .5 + k), (rnd(k + 60) * 7 + t * .16 * (1 + rnd(k + 9))) % 7, -3 + rnd(k + 20) * 4.5));
  if (el) EL[c.elenco].f(t, lt);
  else if (c.tipo === "robo") { const mesmo = ant && ant.tipo !== "elenco"; anima(AP, t, { pose: c.pose === "aponta" && lado > 0 ? "aponta" : c.pose === "aponta" ? "apontaE" : c.pose || "explica", antes: mesmo ? "parado" : null, k: lt / .4, humor: c.humor || "normal", fala, olha: 0, pulo: c.pose === "festa" ? .1 * Math.abs(Math.sin(t * 6)) : 0 }); }
  if (tela_) desenhaTelao(c, lt, d, t);
  return { c, lt, d, i };
}
function legenda(t) {
  const q = J.legendas.find(l => l[1] <= t && t < l[2]); if (!q) return; g.font = "900 66px Inter"; const ls = quebra(g, q[0].toUpperCase(), W - 180), e = .85 + .15 * cl(eb((t - q[1]) / .18), 0, 1.2), y = 1462;
  g.save(); g.translate(W / 2, y + 50 * ls.length); g.scale(e, e); g.translate(-W / 2, -(y + 50 * ls.length)); g.textAlign = "center"; g.textBaseline = "middle"; ls.forEach((l, i) => { const w = g.measureText(l).width; g.fillStyle = AM; g.beginPath(); g.roundRect(W / 2 - w / 2 - 24, y + i * 104, w + 48, 94, 18); g.fill(); g.fillStyle = "#141414"; g.fillText(l, W / 2, y + i * 104 + 49); }); g.restore();
}
function cabecalho() {
  const q = g.createLinearGradient(0, 0, 0, 240); q.addColorStop(0, "rgba(0,0,0,.45)"); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(0, 0, W, 240);
  g.save(); g.beginPath(); g.arc(104, 104, 48, 0, 7); g.clip(); g.drawImage(LOGO, 56, 56, 96, 96); g.restore(); g.textAlign = "left"; g.textBaseline = "alphabetic"; g.fillStyle = BR; g.font = "700 38px Inter"; g.fillText("Percepção I.A", 172, 102); g.fillStyle = AM; g.font = "700 24px Inter"; g.letterSpacing = "7px"; g.fillText(J.rotulo.toUpperCase(), 173, 138); g.letterSpacing = "0px";
  if (J.cotacao) { g.font = "600 26px Inter"; const w = g.measureText(J.cotacao).width; g.fillStyle = "rgba(0,0,0,.5)"; g.beginPath(); g.roundRect(W - w - 88, 80, w + 36, 48, 12); g.fill(); g.fillStyle = "#ddd"; g.fillText(J.cotacao, W - w - 70, 113); }
}
window.TOTAL = Math.floor(D * FPS);
window.quadro = async n => {
  const t = n / FPS; let i = 0; while (i + 1 < CENAS.length && CENAS[i + 1].t0 <= t) i++;
  const { c, lt, d } = direcao(i, t), real = !!(c.quadros || (c.foto && c.tipo !== "telao")); g.globalAlpha = 1; if (real) await fundoReal(c, lt, d); if (c.tipo !== "video") { if (c.tipo === "elenco" && c.mini !== false) cam.setViewOffset(W, H, -W * .09 - 62, -H * .09 + 66, W * 1.18, H * 1.18); else cam.clearViewOffset(); R.render(S, cam); g.drawImage(R.domElement, 0, 0); }
  const v = g.createLinearGradient(0, 1330, 0, H); v.addColorStop(0, "rgba(18,18,20,0)"); v.addColorStop(.45, "rgba(18,18,20,.72)"); v.addColorStop(1, "rgba(18,18,20,.96)"); g.fillStyle = v; g.fillRect(0, 1330, W, H - 1330);
  if (c.tipo !== "telao") { const q = g.createLinearGradient(0, 0, 0, 640); q.addColorStop(0, "rgba(18,18,20,.5)"); q.addColorStop(.6, "rgba(18,18,20,.45)"); q.addColorStop(1, "rgba(18,18,20,0)"); g.fillStyle = q; g.fillRect(0, 0, W, 640); chapeu(g, c.chapeu, W / 2, 252, pop(lt, 0, .3), 38, c.elenco === "alerta" || c.grafico === "alerta" ? "#E43B2F" : AM); if (c.titulo) titulo(g, c.titulo, W / 2, c.chapeu ? 312 : 262, 96, W - 120, i === 0 ? lt + .6 : lt, c.destaque, 2); }
  if (c.grafico) GR[c.grafico](lt, t, d, c);
  if (c.mini !== false && c.tipo !== "robo") mini(c, lt, t, i);
  if (c.cta) { const e = pop(lt, .9); if (e > .02) { g.save(); g.translate(W / 2, 590); g.scale(e * (1 + .03 * Math.sin(t * 8)), e * (1 + .03 * Math.sin(t * 8))); chapeu(g, c.cta, 0, 0, 1, 50); g.restore(); } }
  if (real && c.credito) { g.font = "600 24px Inter"; g.textAlign = "right"; g.textBaseline = "middle"; const w = g.measureText(c.credito).width; g.fillStyle = "rgba(0,0,0,.55)"; g.beginPath(); g.roundRect(W - w - 62, 1392, w + 32, 42, 8); g.fill(); g.fillStyle = "#eee"; g.fillText(c.credito, W - 46, 1414); }
  if (c.tipo === "elenco") { g.font = "600 24px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(255,255,255,.7)"; g.fillText("Ilustração: Percepção I.A", W / 2, 1822); }
  cabecalho(); legenda(t); g.textAlign = "center"; g.textBaseline = "middle"; g.font = "600 28px Inter"; g.fillStyle = "#aaa"; g.fillText("percepcaoia.com", W / 2, 1866);
  g.fillStyle = AM; g.fillRect(0, H - 10, W * t / D, 10);
  const fl = 1 - lt / .12; if (i && fl > 0) { g.fillStyle = `rgba(255,255,255,${.22 * fl})`; g.fillRect(0, 0, W, H); }
  return main.toDataURL("image/jpeg", .93);
};
window.pronto = true;
