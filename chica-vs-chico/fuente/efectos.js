// Lienzo 2D por encima de los muñecos: bolas con la foto de la gente, chispazos, sudor, venas, aros del giro y confeti
const TAU = Math.PI * 2, az = (a, b) => a + Math.random() * (b - a), COL = ['#ff4f9e', '#ff8a2b', '#25b07a', '#2f7df0', '#8b4fe0', '#e8433f', '#11a3a8', '#c2940a'];
const fotos = new Map();
/** foto redonda; mientras carga (o si no hay), un círculo con la inicial */
export function foto(url, nombre) {
  const k = url || 'n:' + nombre; let f = fotos.get(k); if (f) return f.c;
  if (fotos.size > 350) for (const q of [...fotos.keys()].slice(0, 120)) fotos.delete(q);
  const c = document.createElement('canvas'), g = c.getContext('2d'), n = 128; c.width = c.height = n; f = { c }; fotos.set(k, f); let h = 0; for (const x of nombre || '?') h = (h * 31 + x.codePointAt(0)) >>> 0;
  g.beginPath(); g.arc(n / 2, n / 2, n / 2, 0, TAU); g.clip(); const q = g.createLinearGradient(0, 0, n, n); q.addColorStop(0, COL[h % 8]); q.addColorStop(1, COL[(h >>> 3) % 8]); g.fillStyle = q; g.fillRect(0, 0, n, n); g.fillStyle = '#fff'; g.font = '800 70px M, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(([...(nombre || '?').replace(/^(demo_|@)/, '')][0] || '?').toUpperCase(), n / 2, n / 2 + 5);
  if (url) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onload = () => { const s = Math.min(i.width, i.height); g.drawImage(i, (i.width - s) / 2, (i.height - s) / 2, s, s, 0, 0, n, n); }; i.src = url; } return c;
}
export function copia(l, url, nombre) { const g = l.getContext('2d'), c = foto(url, nombre), p = () => { g.clearRect(0, 0, l.width, l.height); g.drawImage(c, 0, 0, l.width, l.height); }; p(); if (url) setTimeout(p, 500), setTimeout(p, 2500); }
function gota(g, x, y, r, a, c = '#bfeaff') { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(0, -r * 1.7); g.bezierCurveTo(r * .5, -r * .6, r, -r * .1, r, r * .35); g.arc(0, r * .35, r, 0, Math.PI); g.bezierCurveTo(-r, -r * .1, -r * .5, -r * .6, 0, -r * 1.7); g.fillStyle = c; g.fill(); g.strokeStyle = '#2f9fe0'; g.lineWidth = r * .28; g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(-r * .3, r * .25, r * .22, r * .4, .3, 0, TAU); g.fill(); g.restore(); }
function vena(g, x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = '#fff'; g.lineCap = 'round'; for (const [w, c] of [[9, '#ffffffcc'], [5.5, '#e0102a']]) { g.lineWidth = w; g.strokeStyle = c; for (let i = 0; i < 4; i++) { g.save(); g.rotate(i * Math.PI / 2 + .2); g.beginPath(); g.moveTo(5, -17); g.quadraticCurveTo(5, -5, 17, -5); g.stroke(); g.restore(); } } g.restore(); }

export class Efectos {
  constructor(lienzo, W, H) { this.c = lienzo; this.g = lienzo.getContext('2d'); this.W = W; this.H = H; this.bolas = []; this.minis = []; this.chis = []; this.gotas = []; this.conf = []; this.t = 0; }
  bola(e, d) { this.bolas.push({ e, ...d, img: foto(d.foto, d.nombre), x: e ? this.W + 60 : -60, y0: this.H * az(.55, .68), f: az(0, TAU), a: az(0, TAU), n: 0 }); }
  chispa(x, y, e, f = 1) { this.chis.push({ x, y, e, f, t: 0, d: az(.13, .2), a: az(0, TAU), n: 9 + (Math.random() * 5 | 0), r: az(36, 58) * f }); if (this.chis.length > 7) this.chis.shift(); }
  mini(e, img) { this.minis.push({ e, img, x: (e ? this.W - 124 : 122) + az(-75, 75), y: this.H - az(70, 120), vx: az(-9, 9), vy: -az(95, 130), t: 0, d: az(2.4, 3.2), f: az(0, TAU) }); if (this.minis.length > 50) this.minis.shift(); }
  confeti(e) { const C = e ? ['#17a7ea', '#8be6ff', '#fff', '#ffd21f'] : ['#f23d9b', '#ffb0de', '#fff', '#ffd21f']; for (let i = 0; i < 46; i++) this.conf.push({ x: this.W / 2 + az(-190, 190), y: this.H * .84, vx: az(-420, 420), vy: az(-760, -260), a: az(0, TAU), w: az(-11, 11), s: az(7, 14), c: C[i % 4], t: 0 }); }
  /** llega(e, bola) se llama cuando una bola toca la espalda del muñeco. datos: [{x, y, cabeza:[x,y], r, pose}] */
  dibuja(dt, D, llega) {
    const { g, W, H } = this; this.t += dt; g.setTransform(this.c.width / W, 0, 0, this.c.height / H, 0, 0); g.clearRect(0, 0, W, H);
    for (const m of this.minis) { m.t += dt; m.x += m.vx * dt; m.y += m.vy * dt; m.vy *= 1 - .22 * dt; const u = m.t / m.d, r = 15 * Math.min(1, m.t * 7); g.globalAlpha = Math.min(1, (1 - u) * 2.2); const x = m.x + Math.sin(m.t * 2.4 + m.f) * 9; g.drawImage(m.img, x - r, m.y - r, r * 2, r * 2); g.strokeStyle = '#ffffffb0'; g.lineWidth = 2; g.beginPath(); g.arc(x, m.y, r, 0, TAU); g.stroke(); } g.globalAlpha = 1; this.minis = this.minis.filter(m => m.t < m.d);
    D.forEach((d, e) => this.adorno(dt, d, e));
    for (const b of this.bolas) {
      const d = D[b.e], s = b.e ? -1 : 1, v = W * .86 * (b.prisa || 1); b.x += s * v * dt; b.a += s * dt * 7.5; const u = Math.min(1, Math.max(0, b.e ? (W - b.x) / Math.max(60, W - d.x) : b.x / Math.max(60, d.x))); b.y = b.y0 + (d.y - b.y0) * u * u + Math.sin(u * 7 + b.f) * 34 * (1 - u); const r = b.oro ? 53 : 51;
      if (b.e ? b.x <= d.x : b.x >= d.x) { b.n = 1; llega(b.e, b); continue; }
      g.save(); g.translate(b.x, b.y); g.rotate(b.a); g.shadowColor = '#0004'; g.shadowBlur = 8; g.fillStyle = b.oro ? '#ffb81f' : '#fff'; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fill(); g.shadowBlur = 0; const q = r - (b.oro ? 5 : 4); g.drawImage(b.img, -q, -q, q * 2, q * 2); g.restore();
      if (b.peso > 1) { g.font = '800 27px M'; g.textAlign = 'center'; g.lineWidth = 7; g.strokeStyle = '#14163a'; g.fillStyle = '#ffe14a'; g.strokeText('x' + b.peso, b.x, b.y + 40); g.fillText('x' + b.peso, b.x, b.y + 40); }
    } this.bolas = this.bolas.filter(b => !b.n);
    for (const c of this.chis) { c.t += dt; const u = c.t / c.d, R = c.r * (.55 + .75 * u); g.save(); g.translate(c.x, c.y); g.rotate(c.a); g.globalAlpha = Math.min(1, 2.2 * (1 - u)); for (const [k, col] of [[1, c.e ? '#37c6f5' : '#ff4fa8'], [.8, '#fff']]) { g.beginPath(); for (let i = 0; i < c.n * 2; i++) { const a = i * Math.PI / c.n, r = R * k * (i % 2 ? .48 : 1 + .28 * Math.sin(i * 7.3 + c.a)); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fillStyle = col; g.fill(); } g.strokeStyle = c.e ? '#8fe9ff' : '#ffb5dc'; g.lineWidth = 5; g.lineJoin = 'miter'; for (let i = 0; i < 4; i++) { const a = i * 1.57 + c.a; g.beginPath(); for (let j = 0; j < 4; j++) { const r = R * (.85 + j * .2 * (.5 + u)), q = a + (j % 2 ? .16 : -.1); g.lineTo(Math.cos(q) * r, Math.sin(q) * r); } g.stroke(); } g.restore(); } this.chis = this.chis.filter(c => c.t < c.d);
    for (const p of this.gotas) { p.t += dt; p.vy += 430 * dt; p.x += p.vx * dt; p.y += p.vy * dt; g.globalAlpha = Math.min(1, (p.d - p.t) * 5); gota(g, p.x, p.y, p.r, Math.atan2(p.vx, -p.vy) + Math.PI); } g.globalAlpha = 1; this.gotas = this.gotas.filter(p => p.t < p.d);
    for (const p of this.conf) { p.t += dt; p.vy += 900 * dt; p.vx *= 1 - .9 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.a += p.w * dt; g.save(); g.translate(p.x, p.y); g.rotate(p.a); g.scale(1, Math.cos(p.t * 9 + p.w)); g.fillStyle = p.c; g.fillRect(-p.s / 2, -p.s / 3, p.s, p.s * .66); g.restore(); } this.conf = this.conf.filter(p => p.y < H + 30);
  }
  adorno(dt, d, e) {
    const g = this.g, [x, y] = d.cabeza, r = d.r, s = e ? 1 : -1;
    if (d.pose === 'aguanta') { vena(g, x + s * r * .05, y - r * .72, r / 62 * (1 + .12 * Math.sin(this.t * 14))); if (Math.random() < dt * 7) this.gotas.push({ x: x + az(-.3, 1.1) * s * r, y: y - r * az(.3, .95), vx: s * az(20, 130), vy: -az(60, 170), r: az(5, 8.5) * Math.max(.55, r / 75), t: 0, d: .75 }); }
    if (d.lagrimas && Math.random() < dt * 11) { const q = Math.random() < .5 ? 1 : -1; this.gotas.push({ x: x + q * r * .55, y: y + r * .05, vx: q * az(70, 190), vy: -az(70, 170), r: az(5, 8) * Math.max(.5, r / 75), t: 0, d: .7 }); }
    if (d.aros) { g.save(); g.lineCap = 'round'; for (let i = 0; i < 4; i++) { const a = this.t * 17 + i * 1.7, h = d.pies + (i - 2.1) * r * .36, R = r * (1.55 + .22 * Math.sin(i * 2)); for (const [w, c] of [[11, e ? '#7fdcff' : '#ff9ad2'], [5, '#fff']]) { g.strokeStyle = c; g.lineWidth = w * r / 75; g.beginPath(); g.ellipse(d.centro, h, R, R * .17, 0, a, a + 2.6); g.stroke(); } } g.restore(); }
  }
}
