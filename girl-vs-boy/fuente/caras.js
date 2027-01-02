// Caras dibujadas: cada expresión se pinta una vez en un lienzo y se pega sobre la cabeza
import { CanvasTexture, SRGBColorSpace } from 'three';
const N = 768, K = N / 2.1, TAU = Math.PI * 2;      // la cara cubre de -1.05 a 1.05 en los dos ejes
const guardadas = {};

// ojos, boca y cejas de cada expresión. rojo = cara colorada por el esfuerzo
export const CARAS = {
  normal: { ojo: 'abierto', boca: 'sonrisa', ceja: 0 }, decidida: { ojo: 'abierto', boca: 'dientes', ceja: .3 }, seria: { ojo: 'abierto', boca: 'morro', ceja: .42 }, alegre: { ojo: 'abierto', boca: 'risa', ceja: -.12 },
  aguanta: { ojo: 'apretado', boca: 'apretada', ceja: .5, rojo: 1 }, feliz: { ojo: 'feliz', boca: 'risa', ceja: -.15 }, guino: { ojo: 'guino', boca: 'sonrisota', ceja: -.1 }, estrellas: { ojo: 'estrella', boca: 'risa', ceja: -.1 },
  mareo: { ojo: 'espiral', boca: 'ondas', ceja: -.35 }, llora: { ojo: 'llanto', boca: 'puchero', ceja: -.5 }, berrea: { ojo: 'llanto', boca: 'grito', ceja: -.55 }, parpadeo: { ojo: 'cerrado', boca: 'sonrisa', ceja: 0 },
};

function estrella(g, x, y, r, r2, n = 5, a0 = -Math.PI / 2) { g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = a0 + i * Math.PI / n, q = i % 2 ? r2 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); }

function pinta(g, e, chica) {
  const iris = chica ? ['#0f5f3c', '#1fa35f', '#7cf0a4'] : ['#3a1a08', '#8a4a1a', '#e09a4a'], linea = '#2a1410', pelo = chica ? '#9c3a14' : '#33180e';
  g.clearRect(0, 0, N, N); g.save(); g.translate(N / 2, N / 2); g.scale(K, -K); g.lineCap = g.lineJoin = 'round';
  // colorete; si aguanta, colorada entera
  const mancha = (x, y, r, c, a) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, c + a + ')'); q.addColorStop(1, c + '0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); };
  for (const s of [-1, 1]) mancha(s * .58, -.3, .3, e.rojo ? 'rgba(255,40,30,' : 'rgba(255,90,90,', e.rojo ? .55 : chica ? .5 : .32);
  if (!chica && !e.rojo) for (const s of [-1, 1]) for (const [x, y] of [[.5, -.22], [.58, -.27], [.66, -.21]]) { g.fillStyle = 'rgba(190,100,60,.55)'; g.beginPath(); g.arc(s * x, y, .016, 0, TAU); g.fill(); }
  for (const s of [-1, 1]) {
    const x = s * .4, y = -.02; let t = e.ojo; if (t === 'guino') t = s < 0 ? 'guinado' : 'abierto';
    g.save(); g.translate(x, y); g.strokeStyle = linea; g.fillStyle = linea;
    if (t === 'abierto') {
      const w = .185, h = .25; g.save(); g.beginPath(); g.ellipse(0, 0, w, h, 0, 0, TAU); g.fillStyle = '#fffdf8'; g.fill(); g.clip();
      const q = g.createRadialGradient(s * -.02, -.1, .02, s * -.02, 0, .2); q.addColorStop(0, iris[2]); q.addColorStop(.55, iris[1]); q.addColorStop(1, iris[0]); g.fillStyle = q; g.beginPath(); g.ellipse(s * -.025, -.012, .145, .205, 0, 0, TAU); g.fill();
      g.fillStyle = '#160a06'; g.beginPath(); g.ellipse(s * -.025, 0, .078, .115, 0, 0, TAU); g.fill();
      g.fillStyle = 'rgba(30,10,0,.28)'; g.beginPath(); g.ellipse(0, .24, .24, .1, 0, 0, TAU); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(-.065, .085, .052, .068, 0, 0, TAU); g.fill(); g.beginPath(); g.arc(.05, -.1, .027, 0, TAU); g.fill(); g.restore();
      g.lineWidth = chica ? .05 : .042; g.beginPath(); g.ellipse(0, 0, w, h, 0, .12 * Math.PI, .88 * Math.PI); g.stroke(); g.lineWidth = .014; g.beginPath(); g.ellipse(0, 0, w, h, 0, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke();
      if (chica) for (const [a, b, c, d] of [[.15, .14, .25, .2], [.1, .21, .17, .3]]) { g.lineWidth = .036; g.beginPath(); g.moveTo(s * a, b); g.quadraticCurveTo(s * (a + c) / 2 + s * .03, b, s * c, d); g.stroke(); }
    } else if (t === 'apretado') { g.lineWidth = .062; g.beginPath(); g.moveTo(s * .17, .14); g.lineTo(s * -.12, 0); g.lineTo(s * .17, -.13); g.stroke(); }
    else if (t === 'feliz' || t === 'guinado') { g.lineWidth = .056; g.beginPath(); g.moveTo(-.17, -.05); g.quadraticCurveTo(0, .2, .17, -.05); g.stroke(); }
    else if (t === 'cerrado' || t === 'llanto') {
      if (t === 'llanto') { const q = g.createLinearGradient(0, 0, 0, -.55); q.addColorStop(0, 'rgba(120,205,255,.95)'); q.addColorStop(1, 'rgba(190,235,255,.55)'); g.fillStyle = q; g.beginPath(); g.moveTo(-.1, -.04); g.quadraticCurveTo(s * .06 - .11, -.3, s * .1 - .1, -.58); g.lineTo(s * .1 + .09, -.58); g.quadraticCurveTo(s * .06 + .1, -.3, .1, -.04); g.fill(); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = .02; g.beginPath(); g.moveTo(-.05, -.08); g.quadraticCurveTo(s * .06 - .06, -.3, s * .1 - .05, -.5); g.stroke(); g.strokeStyle = linea; }
      g.lineWidth = .05; g.beginPath(); g.moveTo(-.17, .04); g.quadraticCurveTo(0, -.12, .17, .04); g.stroke();
    } else if (t === 'espiral') { g.fillStyle = '#fffdf8'; g.beginPath(); g.ellipse(0, 0, .2, .23, 0, 0, TAU); g.fill(); g.lineWidth = .018; g.stroke(); g.lineWidth = .03; g.beginPath(); for (let i = 0; i <= 90; i++) { const a = i / 90 * TAU * 2.6, r = .175 * i / 90; g.lineTo(s * Math.cos(a) * r, Math.sin(a) * r * 1.12); } g.stroke(); }
    else if (t === 'estrella') { const q = g.createLinearGradient(0, .25, 0, -.25); q.addColorStop(0, '#fff3a0'); q.addColorStop(.5, '#ffd21f'); q.addColorStop(1, '#ff9a0a'); estrella(g, 0, 0, .27, .13, 5, Math.PI / 2); g.fillStyle = q; g.fill(); g.strokeStyle = '#b35a00'; g.lineWidth = .026; g.stroke(); g.fillStyle = '#fffbe0'; g.beginPath(); g.ellipse(-.05, .09, .03, .045, .4, 0, TAU); g.fill(); }
    // ceja
    g.restore(); g.save(); g.translate(s * .41, .34 + (e.ceja < 0 ? .03 : -.03)); g.rotate(s * e.ceja); g.strokeStyle = pelo; g.lineWidth = chica ? .05 : .08; g.beginPath(); g.moveTo(-.16, -.015); g.quadraticCurveTo(0, .055, .16, -.015); g.stroke(); g.restore();
  }
  // boca
  g.save(); g.translate(0, -.43); g.strokeStyle = linea; g.fillStyle = linea; const b = e.boca, dentro = () => { g.fillStyle = '#7a1420'; g.fill(); }, lengua = y => { g.fillStyle = '#ff7c86'; g.beginPath(); g.ellipse(0, y, .13, .09, 0, 0, TAU); g.fill(); };
  if (b === 'sonrisa') { g.lineWidth = .038; g.beginPath(); g.moveTo(-.16, .05); g.quadraticCurveTo(0, -.11, .16, .05); g.stroke(); }
  else if (b === 'morro') { g.lineWidth = .042; g.beginPath(); g.moveTo(-.1, -.03); g.quadraticCurveTo(0, .05, .1, -.03); g.stroke(); }
  else if (b === 'sonrisota' || b === 'risa') {
    const w = b === 'risa' ? .24 : .21, h = b === 'risa' ? .25 : .15, f = () => { g.beginPath(); g.moveTo(-w, .08); g.quadraticCurveTo(0, .03, w, .08); g.bezierCurveTo(w * .95, -h, -w * .95, -h, -w, .08); g.closePath(); };
    f(); dentro(); g.save(); f(); g.clip(); if (b === 'risa') lengua(-.13); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(0, .09, w * .85, b === 'risa' ? .075 : .14, 0, 0, TAU); g.fill(); g.restore(); f(); g.lineWidth = .026; g.stroke();
  } else if (b === 'dientes' || b === 'apretada') {
    const w = b === 'dientes' ? .2 : .235, h = b === 'dientes' ? .075 : .1; g.beginPath(); g.roundRect(-w, -h, w * 2, h * 2, h * .8); g.fillStyle = '#fff'; g.fill(); g.lineWidth = .034; g.stroke(); g.lineWidth = .013; g.globalAlpha = .55; g.beginPath(); g.moveTo(-w, 0); g.lineTo(w, 0); for (let i = -2; i <= 2; i++) { g.moveTo(i * w * .36, -h); g.lineTo(i * w * .36, h); } g.stroke(); g.globalAlpha = 1;
  } else if (b === 'ondas') { g.lineWidth = .042; g.beginPath(); for (let i = 0; i <= 40; i++) g.lineTo(-.2 + i * .01, .035 * Math.sin(i * .48)); g.stroke(); }
  else if (b === 'puchero') { g.lineWidth = .042; g.beginPath(); g.moveTo(-.12, -.06); g.quadraticCurveTo(0, .09, .12, -.06); g.stroke(); }
  else if (b === 'grito') { const f = () => { g.beginPath(); g.ellipse(0, -.04, .2, .17, 0, 0, TAU); }; f(); dentro(); g.save(); f(); g.clip(); lengua(-.17); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(0, .13, .17, .06, 0, 0, TAU); g.fill(); g.restore(); f(); g.lineWidth = .026; g.stroke(); }
  g.restore();
  if (e.rojo) { g.strokeStyle = '#d4122a'; g.lineWidth = .026; for (const s of [-1, 1]) { g.save(); g.translate(s * .7, .22); g.beginPath(); g.moveTo(-.09, .05); g.lineTo(-.02, .0); g.lineTo(.01, .06); g.moveTo(-.02, 0); g.lineTo(.03, -.06); g.lineTo(.1, -.03); g.stroke(); g.restore(); } }
  g.restore();
}
export function cara(nombre, chica) {
  const k = nombre + chica; if (guardadas[k]) return guardadas[k];
  const c = document.createElement('canvas'); c.width = c.height = N; pinta(c.getContext('2d'), CARAS[nombre], chica); const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return guardadas[k] = t;
}
