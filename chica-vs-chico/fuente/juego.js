// Chica vs Chico: cada comentario, rosa o regalo es una bola con la foto de quien lo manda, que empuja a su muñeco contra la pared.
import { Escena } from './escena.js';
import { Efectos, foto, copia } from './efectos.js';
import { Sonido } from './sonido.js';
import { POSES } from './poses.js';

const $ = i => document.getElementById(i), az = L => L[Math.random() * L.length | 0], lim = (x, a, b) => Math.min(b, Math.max(a, x)), Qs = new URLSearchParams(location.search), DEMO = window.DEMO || Qs.has('demo');
const W = 1080, H = 656, EQ = ['CHICA', 'CHICO'], PASO = .036, CADA_COMENTARIO = 2, CADA_BOLA = .12, DURA_COMBO = 4, MAX_BOLAS = 110;      // medidas sacadas del directo de referencia
const NOTA = `<svg viewBox="0 0 48 48" width="100%" height="100%">${[['#25f4ee', -2], ['#fe2c55', 2], ['#fff', 0]].map(([c, d]) => `<path transform="translate(${d} ${d * .7})" fill="${c}" d="M26 6h6c.6 4.600 3.400 7.600 8 8v6c-3 0-5.700-.9-8-2.500V30c0 7-5.300 12-12 12S8 37 8 30.500 13.500 19 20.500 19.300v6.300C17 25 14.300 27.300 14.300 30.500c0 3 2.500 5.400 5.700 5.400s6-2.400 6-6z"/>`).join('')}</svg>`;
export const ICONOS = { chica: '🌹', chico: NOTA, super_chica: '🌹', super_chico: '📿' };
const bocadillo = c => `<svg viewBox="0 0 24 24" width="25"><path fill="${c}" d="M12 3c5.5 0 10 3.6 10 8s-4.500 8-10 8c-.9 0-1.800-.1-2.600-.3L5 21.500l.8-4C3.500 16 2 13.700 2 11c0-4.400 4.500-8 10-8z"/><g fill="#1a1b3a"><circle cx="8" cy="11" r="1.400"/><circle cx="12" cy="11" r="1.400"/><circle cx="16" cy="11" r="1.400"/></g></svg>`;
const imagen = (u, emoji, t = 'em') => u ? `<img src="${encodeURI(u)}" referrerpolicy="no-referrer" onerror="this.outerHTML=this.dataset.e" data-e='<${t}>${emoji}</${t}>'>` : `<${t}>${emoji}</${t}>`;

// ---------- dibujos del marcador ----------
const ESTRELLA = 'M55 6 C60 6 63 11 66 19 L72 33 C73 36 75 37 78 37 L94 39 C104 40 107 48 100 55 L88 67 C86 69 85 71 86 74 L89 90 C91 100 84 105 76 101 L61 93 C57 91 53 91 49 93 L34 101 C26 105 19 100 21 90 L24 74 C25 71 24 69 22 67 L10 55 C3 48 6 40 16 39 L32 37 C35 37 37 36 38 33 L44 19 C47 11 50 6 55 6Z';
function estrella(e, icono, emoji) { const c = e ? ['#bdf3ff', '#2fb4ee', '#0f7fd0'] : ['#ffd3ec', '#f760b2', '#d11c80']; return `<svg viewBox="0 0 110 110"><defs><linearGradient id="es${e}" x2="0" y2="1"><stop stop-color="${c[0]}"/><stop offset="1" stop-color="${c[1]}"/></linearGradient><clipPath id="ce${e}"><path d="${ESTRELLA}"/></clipPath></defs><path d="${ESTRELLA}" fill="url(#es${e})"/><rect class="vacia" clip-path="url(#ce${e})" width="110" height="0" fill="#fff" opacity=".72"/><path d="${ESTRELLA}" fill="none" stroke="var(--cinta)" stroke-width="10"/><path d="${ESTRELLA}" fill="none" stroke="#fff" stroke-width="5"/></svg>${imagen(icono, emoji)}`; }
function corona(e) { let h = ''; for (const s of [-1, 1]) for (let i = 0; i < 8; i++) { const a = 1.25 + i * .31, x = 78 + s * Math.sin(a) * 50, y = 84 - Math.cos(a) * 46, r = s * (a * 57 - 62); h += `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5.400" ry="12" transform="rotate(${r.toFixed(0)} ${x.toFixed(1)} ${y.toFixed(1)})" fill="${i % 2 ? '#ffcb3d' : '#f2a313'}" stroke="#9c5b00" stroke-width="1.200"/>`; } return `<svg viewBox="0 0 156 130">${h}<circle cx="78" cy="83" r="42" fill="#fff" stroke="#f2a313" stroke-width="4"/><path d="M50 40 L44 12 L61 25 L78 3 L95 25 L112 12 L106 40 Q78 33 50 40Z" fill="#ffc62e" stroke="#9c5b00" stroke-width="2.400" stroke-linejoin="round"/><path d="M51 36 Q78 29 105 36" stroke="#fff3b0" stroke-width="3" fill="none"/><g fill="${e ? '#37c6f5' : '#ff4fa8'}" stroke="#fff" stroke-width="1.300"><circle cx="78" cy="23" r="5"/><circle cx="60" cy="29" r="3.200"/><circle cx="96" cy="29" r="3.200"/></g></svg>`; }
function cartel(e) {
  const c = e ? ['#0e55b8', '#22b5f5', '#bdf4ff', '#eaffff', '#56cdfb'] : ['#9c0f63', '#ff3fa4', '#ffd0ec', '#fff0fa', '#ff86cd'], ala = s => [[0, 0], [1, 26], [2, 50]].map(([i, y]) => `<path d="M${220 + s * 120} ${62 + y * .7} L${220 + s * (218 - i * 20)} ${36 + y * 1.25} L${220 + s * (176 - i * 10)} ${78 + y * .9} L${220 + s * 110} ${100 + y * .3}Z" fill="${c[1]}" stroke="${c[2]}" stroke-width="4" stroke-linejoin="round"/>`).join('');
  return `<svg viewBox="0 0 440 170"><defs><linearGradient id="g1" x2="0" y2="1"><stop offset=".2" stop-color="${c[3]}"/><stop offset=".85" stop-color="${c[4]}"/></linearGradient><linearGradient id="g2" x2="0" y2="1"><stop offset=".15" stop-color="#fff6b8"/><stop offset=".55" stop-color="#ffcf33"/><stop offset=".95" stop-color="#ff9a0a"/></linearGradient></defs>${ala(-1)}${ala(1)}
  <path d="M62 56 L378 56 L402 90 L366 124 L268 130 L220 156 L172 130 L74 124 L38 90Z" fill="#14163a" stroke="${c[2]}" stroke-width="5" stroke-linejoin="round"/><path d="M70 63 L370 63 L390 90 L360 117 L80 117 L50 90Z" fill="${c[0]}" opacity=".55"/>
  <path d="M186 50 L178 16 L200 32 L220 4 L240 32 L262 16 L254 50 Q220 42 186 50Z" fill="#ffc62e" stroke="#8a4b00" stroke-width="3" stroke-linejoin="round"/><path d="M220 17 l9 12 -9 13 -9 -13z" fill="${c[1]}" stroke="#fff" stroke-width="2"/>
  <g font-family="K" font-weight="800" font-size="56" text-anchor="middle" paint-order="stroke" stroke="#14163a" stroke-width="11" stroke-linejoin="round"><text x="220" y="110" textLength="330" lengthAdjust="spacingAndGlyphs"><tspan fill="url(#g2)">¡GANA </tspan><tspan fill="url(#g1)">${EQ[e]}!</tspan></text></g>
  <g fill="#ffd23f" stroke="#8a4b00" stroke-width="1.500">${[[192, 134, 8], [220, 139, 12], [248, 134, 8]].map(([x, y, r]) => `<path d="M${Array.from({ length: 10 }, (_, i) => { const a = i * Math.PI / 5 - Math.PI / 2, q = i % 2 ? r * .45 : r; return (x + Math.cos(a) * q).toFixed(1) + ' ' + (y + Math.sin(a) * q).toFixed(1); }).join('L')}Z"/>`).join('')}</g></svg>`;
}

class Juego {
  constructor(buf, son) {
    this.son = son; const pr = Math.min(2, devicePixelRatio || 1) * Math.min(1, innerWidth / 1080) || 1, ca = Qs.get('calidad') || (DEMO ? 1 : 0); this.esc = new Escena(buf, W, H, +ca || lim(pr, .75, 1.5)); $('c3').replaceWith(this.esc.r.domElement); this.esc.r.domElement.id = 'c3'; const c2 = $('c2'); c2.width = W; c2.height = H; this.fx = new Efectos(c2, W, H);
    this.meta = .5; this.pared = .5; this.puntos = [0, 0]; this.top = [null, null]; this.votos = [[], []]; this.tv = [0, 1]; this.cola = [[], []]; this.tb = [0, 0]; this.combo = [0, 1].map(() => ({ n: 0, t: -1, ve: false, nivel: -1, icono: '', emoji: '' })); this.racha = [0, 0]; this.ataca = [0, 0]; this.fiesta = [0, 0]; this.ultimo = -1; this.tu = -99; this.reloj = 0; this.chapa = [{}, {}]; this.tiembla = 0; this.pausa = false; this.visto = new Map(); this.cuadros = 0; this.menu = {};
    [0, 1].forEach(e => { const f = document.querySelectorAll('.marca .foto')[e]; f.append(this.esc.retrato(e, 'espera', 192, 192), this.esc.retrato(e, 'victoria', 192, 192)); this.pon_top(e, null); });
    this.pinta(); this.antes = performance.now(); const bucle = t => { const dt = lim((t - this.antes) / 1000, 0, .1); this.antes = t; this.cuadros++; if (!window.PARADO) this.paso(dt); requestAnimationFrame(bucle); }; requestAnimationFrame(bucle);
  }
  // ---------- lo que llega ----------
  voto(e, nombre, url) { const L = this.votos[e], k = nombre; const i = L.findIndex(v => v.nombre === k); if (i >= 0) L.splice(i, 1); L.push({ nombre, url, t: this.reloj }); if (L.length > 60) L.shift(); foto(url, nombre); }
  /** n = empujones que vale; oro = regalo de los que dan combo */
  regalo(e, nombre, url, n, oro, icono, emoji) {
    const L = this.cola[e]; let bolas = n, peso = 1; const sitio = Math.max(12, MAX_BOLAS - L.length); if (n > sitio) { peso = Math.ceil(n / sitio); bolas = Math.ceil(n / peso); }
    for (let i = 0; i < bolas; i++) L.push({ nombre, foto: url, oro, peso: Math.min(peso, n - i * peso), icono, emoji });
    if (oro) { const c = this.combo[e]; if (!c.ve) { c.ve = true; c.n = 0; c.nivel = -1; this.fiesta[e] = 0; this.pose(e, 'salto', true); this.ataca[e] = this.reloj + .55; this.son?.pon('soplo', .5); this.nivel(e, 0); } c.t = this.reloj; if (icono !== c.icono || !c.puesto) { c.icono = icono; c.puesto = true; $('k' + e).querySelector('.estrella').innerHTML = estrella(e, icono, emoji); } $('k' + e).classList.add('ve'); this.cuenta(e); }
    this.pon_chapa(e, nombre, url, imagen(icono, emoji, 'span'), Math.max(1, oro ? Math.round(n / 11) : n), 'g' + icono + emoji);
  }
  // ---------- marcador ----------
  pon_chapa(e, nombre, url, html, n, clase) { const c = this.chapa[e], q = $('q' + e); if (c.nombre === nombre && c.clase === clase && this.reloj - c.t < 4) c.n += n; else { if (c.nombre !== nombre) copia(q.querySelector('canvas'), url, nombre); if (c.clase !== clase) q.querySelector('i').innerHTML = html; Object.assign(c, { nombre, clase, n }); } c.t = this.reloj; const b = q.querySelector('b'); b.textContent = 'x' + c.n; b.classList.remove('late'); void b.offsetWidth; b.classList.add('late'); q.classList.add('ve'); }
  pon_top(e, t) { this.top[e] = t; const d = $('t' + e); d.innerHTML = corona(e) + '<canvas width="156" height="156"></canvas><b></b><span>TOP 1 APOYO</span>'; d.querySelector('b').textContent = t ? t.nombre : '¿TÚ?'; copia(d.querySelector('canvas'), t?.foto, t ? t.nombre : '?'); }
  pon_menu(L) { $('menu').innerHTML = L.map(r => `<div class="${r.equipo ? 'b' : 'a'}"><span>${imagen(r.icono, ICONOS[r.clave] || '🎁')}</span><u>${+r.monedas}</u><b>${r.texto}</b></div>`).join(''); for (const r of L) this.menu[r.clave] = r; }
  pinta() { [0, 1].forEach(e => { const p = $('p' + e); p.textContent = this.puntos[e]; p.classList.toggle('lider', this.puntos[e] > this.puntos[1 - e]); p.style.fontSize = this.puntos[e] > 999 ? '27px' : ''; }); }
  cuenta(e) { const b = $('k' + e).querySelector('.num b'); b.textContent = this.combo[e].n; b.style.fontSize = this.combo[e].n > 999 ? '60px' : this.combo[e].n > 99 ? '74px' : ''; b.classList.remove('pum'); void b.offsetWidth; b.classList.add('pum'); }
  nivel(e, n) { const c = this.combo[e]; if (n === c.nivel) return; c.nivel = n; const k = $('k' + e); k.classList.toggle('mega', n === 1); k.classList.toggle('ultra', n === 2); k.querySelector('.num span').textContent = ['SÚPER COMBO', 'MEGA COMBO', 'ULTRA COMBO'][n]; this.son?.pon(['super', 'mega', 'ultra'][n], n ? .55 : .38, 1, 0, .3); if (n) { this.tiembla = 1; this.fx.confeti(e); } }
  // ---------- muñecos ----------
  pose(e, p, otra) { this.esc.m[e].haz(p, otra); }
  actua(e, b) {
    const m = this.esc.m[e], o = this.esc.m[1 - e], R = this.reloj, mio = e ? 1 - this.meta : this.meta, seguidas = R - (this.ult?.[e] ?? -9) < .55; this.ult = this.ult || [-9, -9]; this.racha[e] = seguidas ? this.racha[e] + 1 : 1; this.ult[e] = R; this.ultimo = e; this.tu = R; m.pega(b.oro ? .8 : 1);
    if (this.fiesta[e] > R && this.cola[e].length < 2) return;
    if (b.oro || this.racha[e] > 2) { if (R >= this.ataca[e]) { const n = this.combo[e].ve ? this.combo[e].nivel : 0, L = b.oro ? [['punos', 'patada'], ['giro', 'patada', 'punos'], ['giro', 'punos', 'giro', 'patada']][Math.max(0, n)] : ['empuja', 'palmada', 'patada', 'punos'], s = L.filter(p => p !== m.pose); this.pose(e, az(s), true); this.ataca[e] = R + (b.oro ? 1 : .8); } }
    else if (!seguidas && R >= this.ataca[e]) { const L = mio > .64 ? ['copa', 'copa', 'saluda'] : mio < .27 ? ['mareo', 'llora', 'sollozo'] : ['empuja', 'empuja', 'palmada']; this.pose(e, az(L), true); }
    if (this.racha[1 - e] < 3 || R - this.ult[1 - e] > .6) if (R >= this.ataca[1 - e] - .5 && this.fiesta[1 - e] < R) this.pose(1 - e, 'aguanta');
    if (o.pose === 'aguanta') o.vgolpe -= 5;
  }
  golpe(e, b) {
    const peso = b.peso || 1; this.meta += (e ? -1 : 1) * PASO * peso; this.actua(e, b); this.son?.golpe(e, this.combo[e].ve ? this.combo[e].nivel + 1 : 0); this.fx.mini(e, b.img); const x = this.pared * W + (e ? 1 : -1) * (b.oro ? 46 : 26), y = H * (.57 + Math.random() * .08); this.fx.chispa(x, y, e, b.oro ? 1.08 : 1); if (b.oro || peso > 1) this.tiembla = Math.max(this.tiembla, .45);
    if (b.oro) { const c = this.combo[e]; c.ve = true; $('k' + e).classList.add('ve'); c.n += peso; c.t = this.reloj; this.cuenta(e); this.nivel(e, c.n >= 66 ? 2 : c.n >= 33 ? 1 : 0); }
    let v = 0; while (e ? this.meta <= .012 : this.meta >= .988) { v++; this.meta += e ? .488 : -.488; } if (v) this.gana(e, v);
  }
  gana(e, v) {
    this.puntos[e] += v; this.pinta(); const p = $('p' + e); p.classList.remove('sube'); void p.offsetWidth; p.classList.add('sube'); this.pared = e ? .004 : .996; this.fx.confeti(e); this.tiembla = 1; this.son?.pon(e ? 'gana_chico' : 'gana_chica', .6, 1, 0, 1.2);
    const g = $('gana'); if (this.carteles !== e || !g.classList.contains('ve')) g.innerHTML = cartel(e); this.carteles = e; g.classList.remove('ve'); void g.offsetWidth; g.classList.add('ve'); const M = document.querySelectorAll('.marca'); M[e].classList.add('gana'); M[1 - e].classList.remove('gana'); clearTimeout(this.tg); this.tg = setTimeout(() => M[e].classList.remove('gana'), 3700);
    if (this.cola[e].length < 3) { this.pose(e, 'victoria', true); this.fiesta[e] = this.reloj + 1.7; this.pose(1 - e, az(['llora', 'sollozo', 'mareo'])); this.fiesta[1 - e] = this.reloj + 1.2; } manda({ c: 'gana', e, n: v });
  }
  paso(dt) {
    if (this.pausa) dt = 0; const R = this.reloj += dt;
    for (const e of [0, 1]) {
      this.tv[e] -= dt; while (this.votos[e].length && R - this.votos[e][0].t > 25) this.votos[e].shift();
      if (this.tv[e] <= 0 && this.votos[e].length) {      // de los que esperan, sale quien lleve más tiempo sin salir
        const L = this.votos[e], i = L.reduce((a, v, j) => (this.visto.get(v.nombre) || 0) < (this.visto.get(L[a].nombre) || 0) ? j : a, 0), v = L.splice(i, 1)[0]; this.visto.set(v.nombre, R); if (this.visto.size > 800) for (const k of [...this.visto.keys()].slice(0, 300)) this.visto.delete(k);
        this.fx.bola(e, { nombre: v.nombre, foto: v.url }); this.pon_chapa(e, v.nombre, v.url, bocadillo(e ? '#55cdf7' : '#ff7cc3'), 1, 'c'); this.tv[e] = CADA_COMENTARIO;
      }
      this.tb[e] -= dt; if (this.cola[e].length && this.tb[e] <= 0) { this.fx.bola(e, { ...this.cola[e].shift(), prisa: this.cola[e].length > 30 ? 1.25 : 1 }); this.tb[e] = CADA_BOLA * (this.cola[e].length > 40 ? .75 : 1) * (.85 + Math.random() * .3); }
      const c = this.combo[e]; if (c.ve) { const u = (R - c.t) / DURA_COMBO; $('k' + e).querySelector('.vacia')?.setAttribute('height', (110 * lim(u, 0, 1)).toFixed(1)); if (this.cola[e].some(b => b.oro) || this.fx.bolas.some(b => b.e === e && b.oro)) c.t = Math.max(c.t, R - DURA_COMBO * .3); if (u >= 1) { c.ve = false; c.n = 0; c.nivel = -1; $('k' + e).classList.remove('ve'); } }
      if (this.chapa[e].t && R - this.chapa[e].t > 6) $('q' + e).classList.remove('ve');
    }
    // cuando se acaba una racha o nadie empuja, vuelven a algo tranquilo
    const q = R - this.tu; [0, 1].forEach(e => {
      const m = this.esc.m[e], aire = ['punos', 'patada', 'giro', 'salto'].includes(m.pose), mio = e ? 1 - this.meta : this.meta; if (this.fiesta[e] > R) return;
      if (aire && R - (this.ult?.[e] ?? -9) > .5 && R > this.ataca[e] - .35) this.pose(e, mio > .6 ? 'copa' : 'empuja'); else if (m.pose === 'victoria') this.pose(e, e === this.ultimo ? 'empuja' : 'aguanta'); else if (['llora', 'sollozo', 'mareo'].includes(m.pose) && mio >= .27 && e !== this.ultimo) this.pose(e, 'aguanta'); else if (q > 5) { const k = Math.floor(R / 2.6) % 2; this.pose(e, mio > .64 ? (k ? 'copa' : 'saluda') : mio < .27 ? (k ? 'mareo' : 'sollozo') : k === e ? 'empuja' : 'aguanta'); }
    });
    this.pared += (this.meta - this.pared) * (1 - Math.exp(-dt * 13)); this.esc.pared = this.pared; this.tiembla = Math.max(0, this.tiembla - dt * 3.2); this.esc.dibuja(dt);
    const x = this.pared * W; $('fa').style.transform = `translateX(${(x - W).toFixed(1)}px)`; $('fb').style.transform = $('muro').style.transform = `translateX(${x.toFixed(1)}px)`; const k = this.tiembla * this.tiembla * 7; $('franja').style.transform = k > .1 ? `translate(${((Math.random() - .5) * k).toFixed(1)}px,${((Math.random() - .5) * k).toFixed(1)}px)` : '';
    const D = this.esc.m.map((m, e) => { const c = this.esc.punto(e, m.cab), o = POSES[m.pose](m.t, m), r = 80 * m.escala, p = this.esc.punto(e, m.torso.position); return { x: p[0] + (e ? 30 : -30) * m.escala, y: p[1] - 20 * m.escala, cabeza: c, r, pose: m.pose, lagrimas: o.lagrimas, aros: o.aros, centro: p[0], pies: p[1] + 10 }; }); this.fx.dibuja(dt, D, (e, b) => this.golpe(e, b));
  }
}

// ---------- conexión con el programa ----------
let ws = null, j = null; const manda = o => { if (ws?.readyState === 1) ws.send(JSON.stringify(o)); };
function llega(m) {
  if (m.t === 'voto') j.voto(m.e, m.nombre, m.foto); else if (m.t === 'regalo') j.regalo(m.e, m.nombre, m.foto, m.n, m.oro, m.icono, m.emoji || '🎁');
  else if (m.t === 'rotulos') j.pon_menu(m.L); else if (m.t === 'recarga') location.reload();
  else if (m.t === 'estado') { if (j.puntos.join() !== m.puntos.join()) { j.puntos = m.puntos; j.pinta(); } [0, 1].forEach(e => { const a = j.top[e], b = m.top[e]; if (a?.nombre !== b?.nombre) j.pon_top(e, b); }); j.pausa = m.pausa; j.son?.ajusta(m.volumen, m.musica); }
}
function conecta() { ws = new WebSocket(`ws://${location.host}/ws${Qs.has('ventana') ? '?ventana' : ''}`); ws.onmessage = e => { try { llega(JSON.parse(e.data)); } catch (x) { console.error(x); } }; ws.onclose = () => setTimeout(conecta, 1200); }
const MENU = [{ clave: 'chica', equipo: 0, monedas: 1, texto: 'CHICA' }, { clave: 'chico', equipo: 1, monedas: 1, texto: 'CHICO' }, { clave: 'super_chico', equipo: 1, monedas: 10, texto: 'SÚPER CHICO' }, { clave: 'super_chica', equipo: 0, monedas: 10, texto: 'SÚPER CHICA' }];

function escala() { const e = Math.min(innerWidth / 1080, innerHeight / 1920); $('escena').style.transform = `scale(${e}) translate(-50%,-50%)`; }
addEventListener('resize', escala); escala();
(async () => {
  const buf = window.MUNECOS ? Uint8Array.from(atob(window.MUNECOS), c => c.charCodeAt(0)).buffer : await (await fetch('munecos.bin')).arrayBuffer(); await document.fonts.load('800 40px K'); await document.fonts.load('800 40px M');
  let son = null; try { son = new Sonido(window.SONIDOS); son.carga(); } catch (e) { console.warn(e); }
  j = window.JUEGO = new Juego(buf, son); j.pon_menu(MENU);
  const arranca = () => son?.c.resume().then(() => $('entra')?.remove()); addEventListener('pointerdown', arranca);
  setTimeout(() => { if (son && !son.va && !window.MUDO) { const b = document.createElement('button'); b.id = 'entra'; b.textContent = 'Pulsa para activar el sonido'; b.onclick = arranca; document.body.append(b); } }, 900);
  if (DEMO) (await import('./demo.js')).demo(j, son, ICONOS); else conecta();
  let c0 = 0; setInterval(() => { manda({ c: 'latido', fps: (j.cuadros - c0) / 2, audio: son ? son.c.state : 'sin', meta: +j.meta.toFixed(3), oculta: document.hidden }); c0 = j.cuadros; }, 2000);
  window.LISTO = 1;
})();
