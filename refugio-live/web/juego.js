// Escena del refugio: un fondo fijo + recortes en un canvas a 30 fps. Todo lo decide el servidor (refugio.py).
(async () => {
const $ = i => document.getElementById(i), esc = $('esc'), Q = new URLSearchParams(location.search);
const ajusta = () => { const k = Math.min(innerWidth / 1080, innerHeight / 1920); esc.style.transform = `translate(${(innerWidth - 1080 * k) / 2}px,0) scale(${k})`; }; ajusta(); addEventListener('resize', ajusta);
if (location.search === '?ventana') {      // ventana para capturar: 9:16 exacto y lo más grande que quepa en la pantalla
  const mide = () => { const h = Math.floor(screen.availHeight - (outerHeight - innerHeight)), a = Math.round(h * 9 / 16) + outerWidth - innerWidth; if (Math.abs(outerWidth - a) > 2 || Math.abs(outerHeight - screen.availHeight) > 2) resizeTo(a, screen.availHeight); }; setTimeout(mide, 500); setTimeout(mide, 1500);
}
const img = async s => createImageBitmap(await (await fetch('arte/' + s)).blob());
const [A, atlas, frente, puerta] = await Promise.all([fetch('arte/arte.json').then(r => r.json()), img('atlas.webp'), img('frente.webp'), img('puerta.webp')]);
const M = A.m, F = A.f, cv = $('c'), g = cv.getContext('2d'), TOP = 300; await document.fonts.ready;
const FPS = +(Q.get('fps') || 30), K = 2.3 * .9;      // alto de un personaje en metros * escala
const lerp = (a, b, k) => a + (b - a) * k, mez = (p, q, k) => ({ x: lerp(p.x, q.x, k), y: lerp(p.y, q.y, k), e: lerp(p.e, q.e, k) }), R = (a, b) => a + Math.random() * (b - a);
let T = 0;

// ---------- sonido (Web Audio; los efectos se sintetizan) ----------
const AC = new AudioContext(), sal = AC.createDynamicsCompressor(), vMus = AC.createGain(), vVoz = AC.createGain();
sal.connect(AC.destination); vMus.connect(sal); vVoz.connect(sal); vMus.gain.value = +(Q.get('musica') || .22); vVoz.gain.value = 1.25;
const boton = $('ini'); setTimeout(() => { if (AC.state !== 'running') boton.style.display = 'block'; }, 600); setTimeout(() => boton.remove(), 9000); addEventListener('pointerdown', () => AC.resume()); setInterval(() => AC.state !== 'running' && AC.resume(), 3000);      // el botón nunca se queda en pantalla en pleno directo
  boton.onclick = () => { AC.resume(); boton.remove(); };
fetch('arte/musica.ogg').then(r => r.arrayBuffer()).then(b => AC.decodeAudioData(b)).then(b => { const s = AC.createBufferSource(); s.buffer = b; s.loop = true; s.connect(vMus); s.start(); });
const ruido = AC.createBuffer(1, AC.sampleRate, AC.sampleRate); { const d = ruido.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
function tono(f0, f1, d, v = .3, tipo = 'sine', t0 = 0) { const t = AC.currentTime + t0, o = AC.createOscillator(), n = AC.createGain(); o.type = tipo; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); n.gain.setValueAtTime(v, t); n.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(n).connect(vFx); o.start(t); o.stop(t + d); }
function soplo(f, d, v = .3, t0 = 0, q = 1) { const t = AC.currentTime + t0, s = AC.createBufferSource(), b = AC.createBiquadFilter(), n = AC.createGain(); s.buffer = ruido; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; n.gain.setValueAtTime(v, t); n.gain.exponentialRampToValueAtTime(.001, t + d); s.connect(b).connect(n).connect(vFx); s.start(t, Math.random() * .3, d); }
const FX = {
  puerta() { for (let i = 0; i < 6; i++) { soplo(900, .07, .5, i * .06); tono(140, 90, .08, .2, 'square', i * .06); } }, cierra() { soplo(300, .25, 1); tono(90, 40, .3, .6); },
  bien() { [523, 659, 784, 1047].forEach((f, i) => tono(f, f, .22, .22, 'triangle', i * .07)); }, curra() { [392, 392, 587].forEach((f, i) => tono(f, f, .16, .25, 'triangle', i * .11)); soplo(2500, .06, .5, .02); soplo(2500, .06, .5, .24); },
  vip() { [[523, 0], [523, .13], [523, .26], [784, .39], [659, .62], [784, .76], [1047, .9]].forEach(([f, t], i) => { const d = i > 5 ? .7 : .18; tono(f, f, d, .2, 'square', t); tono(f / 2, f / 2, d, .2, 'triangle', t); }); },
  mal() { tono(220, 110, .45, .3, 'sawtooth'); tono(208, 100, .45, .25, 'sawtooth'); }, muelle() { tono(160, 900, .32, .5, 'triangle'); tono(900, 220, .9, .16, 'sine', .3); }, plof() { soplo(260, .3, 1); tono(120, 50, .25, .5); },
  escaner() { for (let i = 0; i < 6; i++) tono(1400, 1400, .06, .16, 'square', i * .13); }, moneda() { [988, 1319, 1568].forEach((f, i) => tono(f, f, .25, .2, 'square', i * .08)); },
  sirena() { for (let i = 0; i < 3; i++) { tono(330, 700, .55, .28, 'sawtooth', i * 1.1); tono(700, 330, .55, .28, 'sawtooth', i * 1.1 + .55); } }, grunyido() { const p = R(70, 110); tono(p, p * .7, .8, .22, 'sawtooth'); soplo(400, .7, .25); }, paso() { soplo(180, .05, .25); } };
let vFx; const nuevoFx = () => { if (vFx) vFx.disconnect(); vFx = AC.createGain(); vFx.gain.value = .5; vFx.connect(sal); }; nuevoFx();
let habla = { quien: '', fin: 0 }, sonando = null, nVoz = 0;
function calla() { nVoz++; habla = { quien: '', fin: 0 }; if (sonando) { try { sonando.stop(); } catch (e) {} sonando = null; } }
async function di(v, quien) {      // una sola voz a la vez: la nueva corta la anterior
  calla(); const yo = nVoz; habla = { quien, fin: T + v.dur }; if (!v.audio || AC.state !== 'running') return;
  try { const b = await AC.decodeAudioData(await (await fetch(v.audio)).arrayBuffer()), s = AC.createBufferSource(); if (yo !== nVoz) return; sonando = s; s.buffer = b; s.playbackRate.value = v.tono; s.connect(vVoz); s.start(); habla = { quien, fin: T + b.duration / v.tono }; } catch (e) { console.warn('voz', e); }
}

// ---------- actores ----------
const gente = new Map(), zombis = [], tablas = []; let part = [], frentePers = null, tiempos = [];
const dentroDe = (s, f) => tiempos.push([T + s, f]);
const et = $('cola');
function nuevo(d, i) {
  const p = M.cola[Math.min(i, 8)], a = { ...d, pos: { ...p, x: p.x - (i > 7 ? 120 : 40) }, ob: p, fase: R(0, 9), parp: R(0, 4), giro: 0, alfa: 0, modo: 'cola' };
  a.et = document.createElement('div'); a.et.className = 'et'; et.append(a.et); return a;
}
function borra(a) { a.et.remove(); gente.delete(a.id); }
function ponCola(L) {
  const ids = new Set(L.map(d => d.id));
  L.forEach((d, i) => { let a = gente.get(d.id); if (!a) gente.set(d.id, a = nuevo(d, i)); if (a.modo !== 'cola') return; a.ob = M.cola[i]; a.puesto = i; a.et.textContent = d.user ? '@' + d.user : ''; a.et.classList.toggle('vip', !!d.vip); a.et.style.display = d.user && i < 4 ? '' : 'none'; });
  for (const a of gente.values()) if (a.modo === 'cola' && !ids.has(a.id)) borra(a);
}
function anima(a, dur, f, fin) { a.an = { t0: T, dur, f, fin }; }
const chispas = (x, y, n, cols, v = 520) => { for (let i = 0; i < n; i++) { const a = R(0, 6.3), s = R(.2, 1) * v; part.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 240, g: 900, r: R(6, 15), c: cols[i % cols.length], t: T, d: R(.6, 1.3) }); } };

// ---------- mensajes ----------
const v = (e, on) => $(e).classList.toggle('v', on); let puertaK = 0, puertaO = 0, brazo = '', brazoFin = 0, escan = 0, horda = null, nAviso = 0, nJefe = 0, tiembla = 0;
function foto(e, url, sprite) {
  e.textContent = ''; const f = F['g' + sprite + 'n']; e.style.background = url ? '' : `#7d6fc0 url(arte/atlas.webp) -${f ? f[0] * .62 + 34 : 0}px -${f ? f[1] * .62 + 22 : 0}px/${1980 * .62}px auto`;
  if (url) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.style.cssText = 'width:100%;height:100%;object-fit:cover'; i.onerror = () => foto(e, '', sprite); i.src = url; e.append(i); }
}
const COLS = { E: '#1c9a5b', T: '#d98a00', F: '#c9252d', M: '#5c9a12' };
const MSG = {
  estado(m) {
    esc.classList.toggle('tk', !!m.menu); $('dia').textContent = m.dia; $('gente').textContent = m.gente; for (const k of ['comida', 'defensa']) { $(k).style.transform = `scaleX(${m[k] / 100})`; $(k).classList.toggle('bajo', m[k] < 25); }
    ponCola(m.cola); $('tot').textContent = 'COLA: ' + m.total; $('tot').style.display = m.total ? '' : 'none'; $('jefe').style.display = m.jefes.length ? 'block' : 'none'; if (m.jefes[0]) $('jefe').textContent = `JEFE: @${m.jefes[0][0]} · ${m.jefes[0][1]}` + (m.jefes[1] ? ` (+${m.jefes.length - 1})` : '');
    $('likes').firstElementChild.style.transform = `scaleX(${m.likes / m.meta})`; $('likes').lastElementChild.textContent = `${m.likes} / ${m.meta} likes → caja de suministros`;
  },
  turno(m) {
    let a = gente.get(m.p.id); if (!a) gente.set(m.p.id, a = nuevo(m.p, 0)); a.modo = 'marca'; a.et.style.display = 'none'; frentePers = a; const de = { ...a.pos };
    anima(a, .7, k => { a.pos = mez(de, M.marca, k); a.anda = k < 1; });
    dentroDe(.45, () => { $('user').textContent = m.p.vecino ? m.p.user : '@' + m.p.user; $('msg').textContent = m.voz.texto; $('carta').classList.toggle('l', m.voz.texto.length > 60); foto($('foto'), m.p.foto, m.p.sprite); v('carta', true); }); dentroDe(.75, () => di(m.voz, 'gente'));
  },
  espera_jefe(m) {      // cuenta atrás hasta que el jefe conteste en el chat
    const b = $('bocadillo'), n = ++nJefe; b.className = 'g v'; di(m.voz, 'portero');
    const pinta = s => { if (n !== nJefe || !b.classList.contains('g')) return; if (s <= 0) { b.className = ''; return; } b.textContent = `${m.quien}: SÍ, NO o CURRA (${s})`; dentroDe(1, () => pinta(s - 1)); }; pinta(m.seg);
  },
  veredicto(m) {
    const b = $('bocadillo'), a = gente.get(m.id) || frentePers; b.className = 'v'; b.textContent = m.voz.texto; di(m.voz, 'portero');
    if (m.v === 'M') { dentroDe(.1, () => { escan = T + 1.1; FX.escaner(); }); }
    dentroDe(Math.max(.3, m.voz.dur - .25), () => {
      const s = $('sello'); s.style.setProperty('--k', COLS[m.v]); s.textContent = { E: '¡ENTRA!', T: '¡A CURRAR!', F: '¡FUERA!', M: '¡MORDIDO!' }[m.v]; if (m.oficio) { const o = document.createElement('small'); o.textContent = m.oficio.toUpperCase(); s.append(o); } v('sello', true); tiembla = T + .22;
      brazo = m.v === 'E' || m.v === 'T' ? 's' : 'x'; brazoFin = T + 1.2; dentroDe(1.35, () => { v('sello', false); v('carta', false); b.className = ''; });
      if (!a) return; m.v === 'F' || m.v === 'M' ? echa(a, m.v === 'M') : entra(a, m.v === 'T');
    });
  },
  corta() {                              // «Cortar ya»: silencio, carteles fuera y la persona se marcha
    calla(); nuevoFx(); tiempos = []; v('sello', false); v('carta', false); v('aviso', false); $('bocadillo').className = ''; $('noche').className = $('rayos').className = ''; esc.classList.remove('n', 'gal', 'fin'); horda = null; escan = brazoFin = tiembla = puertaO = 0;
    const a = frentePers; frentePers = null; if (!a || !gente.has(a.id) || (a.modo === 'vuela' || a.trasPuerta) && a.an) return;
    const de = { ...a.pos }; anima(a, .5, k => { a.anda = 1; a.trasPuerta = false; a.pos = { x: de.x - 330 * k, y: de.y + 150 * k, e: de.e * (1 + .1 * k) }; a.alfa = 1 - k; }, () => borra(a));
  },
  llamada(m) { const b = $('bocadillo'); b.className = 'v'; b.textContent = m.voz.texto; di(m.voz, 'portero'); dentroDe(m.voz.dur + .4, () => b.className = ''); },
  aviso: muestraAviso, rotulos(m) { rotulos(m.L); }, mini(m) {
    if (m.voz) { minis.unshift(m); saleMini(); di(m.voz, 'portero'); return; }
    if (minis.some(q => q.user === m.user && q.sub === m.sub)) return;
    minis.push(m); if (minis.length > 25) minis.shift(); if (!hayMini) saleMini(); },
  noche(m) {
    esc.classList.add('n'); FX.sirena(); const n = $('noche'); n.className = 'v'; n.children[0].textContent = '¡HORDA!'; n.children[1].textContent = m.total ? `Galaxia de @${m.quien}` : 'Defensa contra zombis'; esc.classList.toggle('gal', !!m.total); dentroDe(.6, () => { const b = $('bocadillo'); b.className = 'v'; b.textContent = m.voz.texto; di(m.voz, 'portero'); });
    horda = Array.from({ length: m.total ? 26 : 11 }, (_, i) => ({ i: i % 3, t0: T + .5 + i * (m.total ? .1 : .22) + R(0, .2), y: R(m.total ? 1250 : 1400, 1640), v: R(.85, 1.2), z: R(0, 9) })).sort((a, b) => a.y - b.y); horda.bien = m.bien; horda.fin = T + 3.9; for (let i = 0; i < 5; i++) dentroDe(.7 + i * .6, FX.grunyido);
    const D = Math.max(5.2, m.voz.dur + 2.2);
    dentroDe(3.9, () => { tiembla = T + .5; FX.plof(); if (m.bien) chispas(560, 1450, 40, ['#ffd23f', '#ff8a2a', '#fff'], 900); else { puertaO = 1; dentroDe(1, () => puertaO = 0); } });
    dentroDe(D, () => { n.className = 'v' + (m.bien ? ' ok' : ''); n.children[0].textContent = m.caido ? '¡HA CAÍDO!' : m.bien ? '¡RESISTE!' : '¡HAN ENTRADO!'; n.children[1].textContent = m.total ? '¡Volvemos al día 1!' : m.caido ? 'Empezamos de cero' : (m.perdidos ? `Hemos perdido a ${m.perdidos} · ` : '') + `Llega el día ${m.dia}`; const b = $('bocadillo'); b.className = 'v'; b.textContent = m.voz2.texto; di(m.voz2, 'portero'); (m.bien ? FX.bien : FX.mal)(); esc.classList.remove('n'); esc.classList.add('fin'); });
    dentroDe(D + m.voz2.dur + .9, () => { n.className = ''; esc.classList.remove('gal', 'fin'); $('bocadillo').className = ''; horda = null; });
  } };
function entra(a, curra) {
  puertaO = 1; FX.puerta(); (curra ? FX.curra : FX.bien)(); if (curra) a.casco = 1; else chispas(540, 1000, 22, ['#ffd23f', '#8df0c4', '#fff']);
  const de = { ...a.pos }; anima(a, 1.15, k => { a.anda = 1; a.pos = k < .45 ? mez(de, M.umbral, k / .45) : mez(M.umbral, M.dentro, (k - .45) / .55); a.trasPuerta = k > .4; a.alfa = k > .85 ? (1 - k) / .15 : 1; }, () => { borra(a); puertaO = 0; FX.cierra(); });
}
function echa(a, mordido) {
  FX.mal(); if (mordido) { a.zombi = a.sprite % 3; chispas(a.pos.x, a.pos.y - 200, 18, ['#8fdc3c', '#c6ff6b']); }
  const de = { ...a.pos }, z = M.zombis[Math.floor(R(0, 3))]; a.modo = 'vuela';
  dentroDe(.18, () => { FX.muelle(); anima(a, 1.05, k => { a.pos = mez(de, z, k); a.pos.y -= Math.sin(k * Math.PI) * 300; a.giro = -k * 15; a.vuela = 1; }, () => {
    FX.plof(); chispas(z.x + 40, z.y - 40, 12, ['#a98b7a', '#7a6a80'], 260); zombis.push({ i: a.sprite % 3, x: z.x, y: z.y, e: z.e, f: R(0, 9), n: a.user && !/^Superviv/.test(a.user) ? '@' + a.user : '', t: T }); if (zombis.length > 5) zombis.shift(); borra(a); }); });
}
const ICO = { likes: '❤️', horda: '🧟', comida: '🥫', record: '🏆', varios: '🎁' };
function muestraAviso(m) {      // el servidor lo manda cuando nadie está hablando
  const e = $('aviso'), f = $('afoto'), n = ++nAviso; e.className = 'v ' + m.tipo; $('atit').textContent = m.titulo; $('ausr').textContent = m.user ? '@' + m.user : ''; $('asub').textContent = m.sub || '';
  f.className = ''; if (ICO[m.tipo]) { f.style.background = '#fff6e0'; f.textContent = ICO[m.tipo]; } else { const a = [...gente.values()].find(a => a.user === m.user); foto(f, m.foto, a ? a.sprite : [...m.user || 'a'].reduce((x, c) => x + c.charCodeAt(0), 0) % 12); }
  const vip = m.tipo.startsWith('vip'), r = $('rayos'); r.className = vip ? 'v' : ''; if (vip) { e.className = 'v vip'; $('ausr').textContent = `@${m.user} es el\u00a0VIP`; }
  vip ? FX.vip() : ['horda', 'comida'].includes(m.tipo) ? (FX.grunyido(), FX.mal()) : m.tipo === 'record' ? FX.bien() : FX.moneda();
  if (vip) for (let i = 0; i < 5; i++) dentroDe(.25 + i * .5, () => chispas(140 + (i * 370) % 800, 620, 26, ['#ffd23f', '#fff2a8', '#ffb02e', '#fff'], 800));
  else if (!['horda', 'comida'].includes(m.tipo)) chispas(540, 640, 34, ['#ffd23f', '#ffb02e', '#fff', '#8df0c4'], 700);
  dentroDe(.35, () => di(m.voz, 'portero')); dentroDe(Math.max(vip ? 3.3 : 2, m.voz.dur + .25), () => { if (n === nAviso) { e.classList.remove('v'); r.className = ''; } });
}

// avisos pequeños (seguidores, compartidos y avances): de uno en uno, abajo a la izquierda. Si el portero lo dice, pasa delante
const minis = []; let hayMini = false, relojMini = [];
function saleMini() {
  relojMini.forEach(clearTimeout); const m = minis.shift(); hayMini = !!m; if (!m) return;
  const e = $('mini'), t = m.voz ? Math.max(2300, m.voz.dur * 1000 + 200) : minis.length > 3 ? 900 : 2600; e.className = 'v ' + m.tipo; $('musr').textContent = '@' + m.user; $('msub').textContent = m.sub; foto($('mfoto'), m.foto, [...m.user].reduce((x, c) => x + c.charCodeAt(0), 0) % 12);
  relojMini = [setTimeout(() => e.classList.remove('v'), t), setTimeout(saleMini, t + 350)];
}
function rotulos(L) {      // precios: dibujo del regalo de TikTok, monedas, nombre y qué da
  $('regalos').replaceChildren(...L.map(r => {
    const d = document.createElement('div'), b = document.createElement('b'), n = document.createElement('span'), i = r.iconos.length ? new Image() : null, u = [...r.iconos]; d.className = r.monedas > 999 ? 'rg mil' : 'rg'; n.textContent = r.monedas; b.append(n);
    if (i) { i.referrerPolicy = 'no-referrer'; i.onerror = () => { const x = u.shift(); x ? i.src = x : i.remove(); }; i.src = u.shift(); b.prepend(i); }
    const g = document.createElement('small'); g.textContent = r.regalo; d.append(b, g, r.texto); return d;
  }));
}

// ---------- dibujo ----------
const som = new OffscreenCanvas(128, 40); { const x = som.getContext('2d'), h = x.createRadialGradient(64, 64, 4, 64, 64, 62); h.addColorStop(0, 'rgba(12,6,24,.62)'); h.addColorStop(1, 'rgba(12,6,24,0)'); x.scale(1, .3125); x.fillStyle = h; x.fillRect(0, 0, 128, 128); }
const lla = new OffscreenCanvas(64, 64); { const x = lla.getContext('2d'), h = x.createRadialGradient(32, 36, 2, 32, 32, 30); h.addColorStop(0, '#fff3b0'); h.addColorStop(.35, '#ffb02ecc'); h.addColorStop(1, '#ff4d1a00'); x.fillStyle = h; x.fillRect(0, 0, 64, 64); }
function rec(n, x, y, alto, o = {}) {      // recorte con los pies en (x,y)
  const f = F[n], w = alto * f[2] / f[3]; g.save(); g.translate(x, y - TOP); g.globalAlpha = o.alfa ?? 1;
  if (o.vuela) { g.translate(0, -alto * .45); g.rotate(o.giro); g.translate(0, alto * .45); } else { if (o.giro) g.rotate(o.giro); g.scale((o.esp ? -1 : 1) * (2 - (o.sy || 1)), o.sy || 1); }
  g.drawImage(atlas, f[0], f[1], f[2], f[3], -w / 2, -alto * .955, w, alto); g.restore();
}
function actor(a) {
  const p = a.pos, alto = p.e * K, an = a.anda ? Math.sin(T * 17 + a.fase) : 0; let c = 'n';
  if (a.modo === 'marca' && habla.quien === 'gente' && T < habla.fin && Math.sin(T * 23) + Math.sin(T * 37) > -.3) c = 'h'; else if ((T + a.parp) % 3.7 < .13) c = 'c';
  if (!a.vuela) g.drawImage(som, p.x - alto * .27, p.y - TOP - alto * .05, alto * .54, alto * .11);
  rec(a.zombi != null ? `z${a.zombi}a` : `g${a.sprite}${c}`, p.x, p.y - Math.abs(an) * alto * .045, alto, { alfa: a.alfa, giro: a.vuela ? a.giro : an * .05, vuela: a.vuela, sy: 1 + (a.anda ? 0 : Math.sin(T * 2.6 + a.fase) * .012) });
}
let ant = performance.now(), prox = 0, nf = 0, coste = 0; window.medir = () => { const r = { nf, ms: coste / Math.max(1, nf) }; nf = coste = 0; return r; };
function cuadro(now) {
  requestAnimationFrame(cuadro); if (now < prox - 2) return; prox = Math.max(prox + 1000 / FPS, now); const t0 = performance.now(), dt = Math.min(.1, (now - ant) / 1000); T += Math.min(2, (now - ant) / 1000); ant = now;
  if (tiempos.length) { const L = tiempos.filter(x => x[0] <= T); if (L.length) { tiempos = tiempos.filter(x => x[0] > T); L.forEach(x => x[1]()); } }
  puertaK += (puertaO - puertaK) * Math.min(1, dt * 9); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1080, 1320); if (T < tiembla) g.translate(R(-9, 9), R(-9, 9));
  // zombis al fondo
  for (const z of zombis) { z.x += Math.sin(T * .3 + z.f) * dt * 9; rec(`z${z.i}${Math.sin(T * 2 + z.f) > 0 ? 'a' : 'b'}`, z.x + 40, z.y, z.e * K, { giro: Math.sin(T * 1.7 + z.f) * .07 }); if (z.n && T - z.t < 9) { g.font = '800 24px N'; g.textAlign = 'center'; g.fillStyle = '#c6ff6b'; g.strokeStyle = '#1b2a10'; g.lineWidth = 6; const x = Math.max(110, z.x + 40), y = z.y - TOP - z.e * K - 4; g.strokeText(z.n, x, y); g.fillText(z.n, x, y); } }
  // fuego del bidón
  g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 7; i++) { const k = (T * 1.3 + i / 7) % 1, s = 70 * (1 - k) + 12; g.globalAlpha = 1 - k; g.drawImage(lla, M.fuegoTop[0] - s / 2 + Math.sin(T * 5 + i * 2) * 12, M.fuegoTop[1] - TOP - k * 105 - s / 2, s, s * 1.3); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  // movimiento de la cola
  const L = [...gente.values()]; for (const a of L) {
    if (a.an) { const n = a.an, k = Math.min(1, (T - n.t0) / n.dur); n.f(k); if (k >= 1) { if (a.an === n) a.an = null; a.anda = 0; n.fin && n.fin(); } }
    else if (a.modo === 'cola') { const d = Math.hypot(a.ob.x - a.pos.x, a.ob.y - a.pos.y); a.anda = d > 5; if (d > 1) a.pos = mez(a.pos, a.ob, Math.min(1, dt * 5)); a.alfa = Math.min(1, a.alfa + dt * 4); } else a.alfa = Math.max(a.alfa, a.modo === 'marca' ? 1 : 0); }
  // puerta e interior
  const [px, py, pX, pY] = M.puerta; g.save(); g.beginPath(); g.rect(px - 8, py - TOP, pX - px + 16, pY - py + 6); g.clip(); for (const a of L) if (a.trasPuerta && gente.has(a.id)) actor(a); if (puertaK < .99) g.drawImage(puerta, M.puertaImg[0], M.puertaImg[1] - TOP - puertaK * (pY - py + 20)); g.restore();
  // cola, de lejos a cerca
  const C = L.filter(a => a.modo === 'cola' && gente.has(a.id)).sort((a, b) => a.pos.y - b.pos.y); for (const a of C) { actor(a); if (a.et.style.display !== 'none') { const s = .55 + a.pos.e / 420, h = a.pos.e * K; a.et.style.transform = `translate(${Math.max(4, a.pos.x - 100)}px,${a.pos.y - h * .97 - 34}px) scale(${s})`; a.et.style.fontSize = '30px'; a.et.style.transformOrigin = '0 50%'; } }
  // portero
  const hb = habla.quien === 'portero' && T < habla.fin, s = Math.sin(T * 21) + Math.sin(T * 33), ph = M.portero.e * 2.42 * .82, np = T < brazoFin ? brazo : hb ? (s > .4 ? 'h' : s > -.7 ? 'i' : 'n') : T % 4.3 < .13 ? 'c' : 'n';
  const fp = F['p' + np], pw = ph * fp[2] / fp[3]; g.drawImage(atlas, fp[0], fp[1], fp[2], fp[3], M.porteroBase[0] - pw / 2, M.porteroBase[1] - TOP - ph * .84 + (hb ? Math.abs(Math.sin(T * 9)) * -5 : Math.sin(T * 2) * 2), pw, ph);
  g.drawImage(frente, 0, TOP, 1080, 1320, 0, 0, 1080, 1320);
  for (const a of L) if (a.modo !== 'cola' && !a.trasPuerta && gente.has(a.id)) actor(a);
  if (T < escan && frentePers) { const y = frentePers.pos.y - TOP - 400 * Math.abs(Math.sin((escan - T) * 5)); g.fillStyle = '#7dff4a55'; g.fillRect(frentePers.pos.x - 150, y, 300, 60); g.fillStyle = '#d6ffb0'; g.fillRect(frentePers.pos.x - 150, y + 27, 300, 6); }
  if (horda) for (const z of horda) { if (T < z.t0) continue; let k = (T - z.t0) * 330 * z.v - 180, x = Math.min(k, 470 + z.z * 12), y = z.y, o = { giro: Math.sin(T * 9 + z.z) * .08 }; if (T > horda.fin) { const q = T - horda.fin; if (horda.bien) { x -= q * 700; y += -q * 900 + q * q * 1500; o = { vuela: 1, giro: -q * 9 }; } else { x += q * 120; y -= q * 230; o.alfa = Math.max(0, 1 - q * .9); } if (y > 1900 || o.alfa === 0) continue; } rec(`z${z.i}${Math.sin(T * 8 + z.z) > 0 ? 'a' : 'b'}`, x, y - Math.abs(Math.sin(T * 9 + z.z)) * 14, 470, o); }
  part = part.filter(p => T - p.t < p.d); for (const p of part) { p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; g.globalAlpha = 1 - (T - p.t) / p.d; g.fillStyle = p.c; g.fillRect(p.x - p.r, p.y - TOP - p.r, p.r * 2, p.r * 2); } g.globalAlpha = 1;
  nf++; coste += performance.now() - t0;
}
rotulos(await fetch('/config-publica').then(r => r.json()));
requestAnimationFrame(cuadro);
let caido = false;
(function une() { const w = new WebSocket(`ws://${location.host}/ws${location.search === '?ventana' ? '?ventana' : ''}`); w.onopen = () => { if (caido) location.reload(); };      // el programa se ha reiniciado: página limpia en la misma ventana
  w.onmessage = e => { const m = JSON.parse(e.data); try { MSG[m.t] && MSG[m.t](m); } catch (x) { console.error(m.t, x); } }; w.onclose = () => { caido = true; calla(); setTimeout(une, 1000); }; })();
window.listo = 1;
})();
