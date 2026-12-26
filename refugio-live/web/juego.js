// Escena del refugio: decorado en capas con cámara móvil + recortes en un canvas a 30 fps. Todo lo decide el servidor (refugio.py).
(async () => {
const $ = i => document.getElementById(i), esc = $('esc'), Q = new URLSearchParams(location.search);
const ajusta = () => { const k = Math.min(innerWidth / 1080, innerHeight / 1920); esc.style.transform = `translate(${(innerWidth - 1080 * k) / 2}px,0) scale(${k})`; }; ajusta(); addEventListener('resize', ajusta);
if (location.search === '?ventana') {      // ventana para capturar: 9:16 exacto y lo más grande que quepa en la pantalla
  const mide = () => { const h = Math.floor(screen.availHeight - (outerHeight - innerHeight)), a = Math.round(h * 9 / 16) + outerWidth - innerWidth; if (Math.abs(outerWidth - a) > 2 || Math.abs(outerHeight - screen.availHeight) > 2) resizeTo(a, screen.availHeight); }; setTimeout(mide, 500); setTimeout(mide, 1500);
}
const img = async s => createImageBitmap(await (await fetch('arte/' + s)).blob());
const [A, atlas, frente, cerca, puerta] = await Promise.all([fetch('arte/arte.json').then(r => r.json()), img('atlas.webp'), img('frente.webp'), img('cerca.webp'), img('puerta.webp')]);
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
  sirena() { for (let i = 0; i < 3; i++) { tono(330, 700, .55, .28, 'sawtooth', i * 1.1); tono(700, 330, .55, .28, 'sawtooth', i * 1.1 + .55); } }, grunyido() { const p = R(70, 110); tono(p, p * .7, .8, .22, 'sawtooth'); soplo(400, .7, .25); }, paso() { soplo(180, .05, .25); },
  helice(d) { for (let i = 0; i < d * 11; i++) soplo(170, .07, .28, i / 11); }, canon() { soplo(140, .6, 1.4, 0, .6); tono(110, 32, .5, .8); soplo(1800, .12, .5); }, cohete() { tono(500, 1700, .3, .07, 'sine'); soplo(2600, .4, .18, .3); } };
let vFx; const nuevoFx = () => { if (vFx) vFx.disconnect(); vFx = AC.createGain(); vFx.gain.value = .5; vFx.connect(sal); }; nuevoFx();
let habla = { quien: '', fin: 0 }, sonando = null, nVoz = 0;
function calla() { nVoz++; habla = { quien: '', fin: 0 }; if (sonando) { try { sonando.stop(); } catch (e) {} sonando = null; } }
async function di(v, quien) {      // una sola voz a la vez: la nueva corta la anterior
  calla(); const yo = nVoz; habla = { quien, fin: T + v.dur }; if (!v.audio || AC.state !== 'running') return;
  try { const b = await AC.decodeAudioData(await (await fetch(v.audio)).arrayBuffer()), s = AC.createBufferSource(); if (yo !== nVoz) return; sonando = s; s.buffer = b; s.playbackRate.value = v.tono; s.connect(vVoz); s.start(); habla = { quien, fin: T + b.duration / v.tono }; } catch (e) { console.warn('voz', e); }
}

// ---------- cámara: planos con movimiento suave, balanceo de cámara en mano y profundidad ----------
// el plano dice qué punto de la escena (x,y) queda en el centro útil de la pantalla (540,1060) y con cuánto zoom
const GEN = { x: 540, y: 1060, z: 1.02 }, PUERTA = { x: 590, y: 1040, z: 1.3 }, COLA = { x: 275, y: 1130, z: 1.42 }, DOS = { x: 660, y: 1130, z: 1.26 }, GARITA = { x: 800, y: 992, z: 1.5 }, elige = L => L[Math.floor(Math.random() * L.length)];
let cam = { ...GEN }, obj = GEN, camT = 0, camK = 2.6, tiembla = 0, ultimo = '';
function plano(o, k = 2.6) { obj = o; camK = k; camT = T; }      // k: rapidez (2 suave, 8 latigazo)
const visita = () => { const q = elige([{ x: 505, y: 1192, z: 1.44, e: .012 }, { x: 420, y: 1150, z: 1.2, e: .03 }, { x: 560, y: 1160, z: 1.3, e: .02 }, { x: 499, y: 1120, z: 1.6, e: -.02 }].filter(q => q.z !== ultimo)); ultimo = q.z; return q; };
const capas = [[$('lejos'), .5, .45], [$('medio'), 1, 1]];
function mueveCamara(dt) {
  const s = obj.s && obj.s(), k = 1 - Math.exp(-dt * camK), z = Math.max(1, obj.z + (obj.e || 0) * Math.min(7, T - camT));
  cam.z += (z - cam.z) * k; cam.x += ((s ? s.x : obj.x) - cam.x) * k; cam.y += ((s ? s.y : obj.y) - cam.y) * k;
  const Z = cam.z * (1 + Math.sin(T * .31) * .012), a = 540 / Z, X = Math.max(a - 156, Math.min(1236 - a, cam.x + Math.sin(T * .43) * 15 + Math.sin(T * 1.1) * 4)), Y = Math.max(1060 / Z - 96, Math.min(2076 - 860 / Z, cam.y + Math.sin(T * .37 + 1) * 10 + Math.sin(T * .97) * 3)), t = T < tiembla ? 11 : 0, tx = t && R(-t, t), ty = t && R(-t, t);
  for (const [e, kz, kx] of capas) { const zz = 1 + (Z - 1) * kz, x = 540 + (X - 540) * kx, y = 1060 + (Y - 1060) * kx; e.style.transform = `translate(${(540 - x * zz + tx).toFixed(2)}px,${(1060 - y * zz + ty).toFixed(2)}px) scale(${zz.toFixed(4)})`; }
  ver = { X, Y, Z };
}
let ver = { X: 540, Y: 1060, Z: 1 };

// ---------- actores ----------
const gente = new Map(), zombis = []; let part = [], frentePers = null, tiempos = [];
const dentroDe = (s, f) => tiempos.push([T + s, f]);
const et = $('cola');
function nuevo(d, i) {
  const p = M.cola[Math.min(i, 8)], a = { ...d, pos: { ...p, x: p.x - (i > 7 ? 120 : 40) }, ob: p, fase: R(0, 9), parp: R(0, 4), tic: R(2, 9), giro: 0, alfa: 0, modo: 'cola' };
  a.et = document.createElement('div'); a.et.className = 'et'; et.append(a.et); return a;
}
function borra(a) { a.et.remove(); gente.delete(a.id); }
function ponCola(L) {
  const ids = new Set(L.map(d => d.id));
  L.forEach((d, i) => { let a = gente.get(d.id); if (!a) gente.set(d.id, a = nuevo(d, i)); if (a.modo !== 'cola') return; if (a.puesto - i > 1) { a.gesto = 'v'; a.gestoFin = T + 1.4; } a.ob = M.cola[i]; a.puesto = i; a.et.textContent = d.user ? '@' + d.user : ''; a.et.classList.toggle('vip', !!d.vip); a.et.style.display = d.user && i < 4 ? '' : 'none'; });
  for (const a of gente.values()) if (a.modo === 'cola' && !ids.has(a.id)) borra(a);
}
function anima(a, dur, f, fin) { a.an = { t0: T, dur, f, fin }; }
const pon = (a, g, s) => { a.gesto = g; a.gestoFin = T + s; };
const reacciona = (g, s, parte = .7) => { for (const a of gente.values()) if (a.modo === 'cola' && Math.random() < parte) dentroDe(R(0, .35), () => pon(a, g, s * R(.7, 1.2))); };      // la cola reacciona a lo que pasa
const chispas = (x, y, n, cols, v = 520) => { for (let i = 0; i < n; i++) { const a = R(0, 6.3), s = R(.2, 1) * v; part.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 240, g: 900, r: R(6, 15), c: cols[i % cols.length], t: T, d: R(.6, 1.3) }); } };

// ---------- el jefe: baja a la garita, decide y se va ----------
let jefe = null, aparta = 0; const SITIO = { x: 806, y: 1243, e: 200 };
function ponJefe(j) {
  if (jefe && (!j || j.user !== jefe.user) && jefe.modo !== 'va') {
    const a = jefe, de = { ...a.pos }; a.modo = 'va'; FX.muelle();
    anima(a, 2.3, k => { if (k < .22) { const q = k / .22; a.pos = mez(de, { x: 690, y: 1400, e: 204 }, q); a.pos.y -= Math.sin(q * Math.PI) * 130; a.fuera = q > .4; a.anda = 0; } else { a.anda = 1; const q = (k - .22) / .78; a.izq = 1; a.pos = mez({ x: 690, y: 1400, e: 204 }, { x: -190, y: 1450, e: 212 }, q); } }, () => { if (jefe === a) jefe = null; });
  }
  if (!j) return;
  if (jefe && jefe.user === j.user && jefe.modo !== 'va') { jefe.turnos = j.turnos; return; }
  const viejo = jefe && jefe.modo === 'va', a = { ...j, pos: { ...SITIO }, fase: R(0, 9), parp: R(0, 4), giro: 0, alfa: 1, modo: 'garita' };
  if (!vistoEstado) { jefe = a; return; }
  const llega = () => { if (!quiereJefe || quiereJefe.user !== j.user || jefe && jefe.modo !== 'va') return; a.turnos = quiereJefe.turnos; jefe = a; a.modo = 'llega'; a.fuera = 1; a.pos = { x: -190, y: 1450, e: 212 }; FX.paso(); plano({ s: () => ({ x: Math.max(330, a.pos.x + 90), y: 1110 }), z: 1.16 }, 3.2);
    anima(a, 2, k => { if (k < .74) { a.anda = 1; a.pos = mez({ x: -190, y: 1450, e: 212 }, { x: 690, y: 1400, e: 204 }, k / .74); } else { a.anda = 0; const q = (k - .74) / .26; a.pos = mez({ x: 690, y: 1400, e: 204 }, SITIO, q); a.pos.y -= Math.sin(q * Math.PI) * 170; a.fuera = q < .6; } }, () => { a.modo = 'garita'; a.pos = { ...SITIO }; pon(a, 'S', 1.3); FX.bien(); chispas(830, 1000, 26, ['#ffd23f', '#ff9de6', '#fff']); plano({ x: 800, y: 985, z: 1.4 }, 3.4); }); };
  viejo ? dentroDe(2.4, llega) : llega();
}

// ---------- mensajes ----------
const v = (e, on) => $(e).classList.toggle('v', on), boca = $('bocadillo'); let puertaK = 0, puertaO = 0, brazo = '', brazoFin = 0, escan = 0, horda = null, asalto = null, nAviso = 0, nJefe = 0, vistoEstado = false, quiereJefe = null, congela = false, pendiente = null;
function bocadillo(clase, texto, de = '') { boca.className = clase; boca.textContent = texto; if (de) { const i = document.createElement('i'); i.textContent = de; boca.prepend(i); } boca.ancho = boca.offsetWidth; boca.izq = boca.offsetLeft; }
const gestoP = (g, s) => { brazo = g; brazoFin = T + s; };      // gesto del portero
function foto(e, url, sprite) {
  e.textContent = ''; e.style.background = '';
  if (url) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.style.cssText = 'width:100%;height:100%;object-fit:cover'; i.onerror = () => foto(e, '', sprite); i.src = url; e.append(i); return; }
  const c = document.createElement('canvas'), f = F['g' + sprite + 'n']; c.width = c.height = 132; c.style.cssText = 'display:block;width:100%;height:100%'; if (f) c.getContext('2d').drawImage(atlas, f[0], f[1], f[2], f[3], (f[4] - 55) * .62, (f[5] - 32) * .62, f[2] * .62, f[3] * .62); e.append(c);
}
const COLS = { E: '#1c9a5b', T: '#d98a00', F: '#c9252d', M: '#5c9a12' };
const MSG = {
  estado(m) {
    if (congela) { pendiente = m; return; }      // durante el rescate los números no cambian hasta la partida nueva
    esc.classList.toggle('tk', !!m.menu); $('dia').textContent = m.dia; $('gente').textContent = m.gente; for (const k of ['comida', 'defensa']) { $(k).style.transform = `scaleX(${m[k] / 100})`; $(k).classList.toggle('bajo', m[k] < 25); }
    ponCola(m.cola); $('tot').textContent = 'COLA: ' + m.total; $('tot').style.display = m.total ? '' : 'none';
    const j = quiereJefe = m.jefe; $('jefe').style.display = j ? 'block' : 'none'; if (j) $('jefe').textContent = `👑 @${j.user.length > 14 ? j.user.slice(0, 13) + '…' : j.user} · ${j.turnos} turno${j.turnos === 1 ? '' : 's'}` + (j.mas > 0 ? ` (+${j.mas})` : ''); ponJefe(j); vistoEstado = true;
    $('likes').firstElementChild.style.transform = `scaleX(${m.likes / m.meta})`; $('likes').lastElementChild.textContent = `${m.likes} / ${m.meta} likes → caja de suministros`;
  },
  turno(m) {
    let a = gente.get(m.p.id); if (!a) gente.set(m.p.id, a = nuevo(m.p, 0)); a.modo = 'marca'; a.et.style.display = 'none'; frentePers = a; const de = { ...a.pos }, D = m.voz.dur;
    a.guion = Array.from({ length: 12 }, (_, i) => i % 2 ? 'h' : elige(['g', 'k', 'g', 'k', 'r', 'v', 'h'])); a.desde = T + .75; anima(a, .75, k => { a.pos = mez(de, M.marca, k); a.anda = k < 1; });
    if (jefe?.modo !== 'llega') plano({ s: () => ({ x: a.pos.x + 130, y: 1130 }), z: 1.16 }, 4);
    dentroDe(.45, () => { $('user').textContent = m.p.vecino ? m.p.user : '@' + m.p.user; $('msg').textContent = m.voz.texto; $('carta').classList.toggle('l', m.voz.texto.length > 60); foto($('foto'), m.p.foto, m.p.sprite); v('carta', true); }); dentroDe(.75, () => { di(m.voz, 'gente'); plano(visita(), 5); });
    if (D > 2.6) dentroDe(.75 + D * .55, () => { if (Math.random() < .3) { reacciona('g', 1, .5); plano(COLA, 6); } else { gestoP('t', D * .45); if (jefe) pon(jefe, 'T', D * .45); plano({ ...GARITA, e: .02 }, 6); } });
    if (D > 4.4) dentroDe(.75 + D * .8, () => plano(visita(), 6));
  },
  espera_jefe(m) {      // cuenta atrás hasta que el jefe conteste en el chat
    const n = ++nJefe; di(m.voz, 'portero'); gestoP('p', 1); if (jefe) pon(jefe, 'T', m.seg); plano({ x: 790, y: 1000, z: 1.36, e: .025 }, 4);
    const pinta = s => { if (n !== nJefe || !boca.classList.contains('g') && s < m.seg) return; if (s <= 0) { boca.className = ''; return; } bocadillo('g v', `${m.quien}, escribe SÍ, NO o CURRA (${s})`); if (s < m.seg && s % 6 === 0) { const L = [DOS, { x: 505, y: 1180, z: 1.4 }, { x: 790, y: 1000, z: 1.45 }]; plano(L[(s / 6) % 3], 3); if (frentePers) pon(frentePers, elige(['r', 'k', 'r']), 2.2); } dentroDe(1, () => pinta(s - 1)); }; pinta(m.seg);
  },
  prisa(m) { di(m.voz, 'portero'); gestoP(elige(['r', 'p', 't']), m.voz.dur); plano({ ...GARITA, e: .03 }, 5); },      // el portero le mete prisa al jefe; la cuenta atrás sigue en pantalla
  veredicto(m) {
    const a = gente.get(m.id) || frentePers, D = m.voz.dur, quien = m.jefe ? 'jefe' : 'portero'; bocadillo('v' + (m.jefe ? ' j' : ''), m.voz.texto, m.jefe && `@${m.jefe} decide:`); di(m.voz, quien);
    if (m.jefe) { if (jefe) jefe.gestoFin = 0; } else gestoP(elige(['p', 'r', 'l', 't', 'p', 'r']), Math.min(1.3, D * .5));
    plano(elige([{ ...GARITA, e: .025 }, { ...GARITA, e: .025 }, { x: 740, y: 1040, z: 1.32, e: .03 }, DOS]), 5); if (a) { a.gestoFin = 0; if (Math.random() < .5) dentroDe(D * .25, () => pon(a, 'r', D * .5)); }
    if (D > 3.2 && a) dentroDe(D * .5, () => plano({ x: 520, y: 1185, z: 1.42, e: .03 }, 6));
    if (m.v === 'M') { dentroDe(.1, () => { escan = T + 1.1; FX.escaner(); plano({ x: 520, y: 1180, z: 1.4 }, 6); reacciona('d', 1.6, .8); }); }
    dentroDe(Math.max(.3, D - .25), () => {
      const s = $('sello'), si = m.v === 'E' || m.v === 'T'; s.style.setProperty('--k', COLS[m.v]); s.textContent = { E: '¡ENTRA!', T: '¡A CURRAR!', F: '¡FUERA!', M: '¡MORDIDO!' }[m.v]; if (m.oficio) { const o = document.createElement('small'); o.textContent = m.oficio.toUpperCase(); s.append(o); } v('sello', true); tiembla = T + .22;
      gestoP(m.jefe ? 'l' : si ? 's' : 'x', 1.2); if (jefe && m.jefe) pon(jefe, si ? 'S' : 'X', 1.4); dentroDe(1.35, () => { v('sello', false); v('carta', false); boca.className = ''; });
      reacciona(m.v === 'E' ? 'v' : m.v === 'F' ? elige(['d', 'k', 'v']) : m.v === 'M' ? 'd' : 'g', 1.2, .6);
      if (!a) return; si ? entra(a, m.v === 'T') : echa(a, m.v === 'M');
    });
  },
  recarga() { location.reload(); },      // botón «Recargar» del panel
  corta() {                              // «Cortar ya»: silencio, carteles fuera y la persona se marcha
    calla(); nuevoFx(); tiempos = []; v('sello', false); v('carta', false); v('aviso', false); boca.className = ''; $('noche').className = $('rayos').className = $('velo').className = ''; esc.classList.remove('n', 'gal', 'fin'); horda = asalto = null; escan = brazoFin = tiembla = puertaO = 0; plano(GEN, 3); if (jefe && jefe.modo === 'garita') jefe.gestoFin = 0; suelta();
    const a = frentePers; frentePers = null; if (!a || !gente.has(a.id) || (a.modo === 'vuela' || a.trasPuerta) && a.an) return;
    const de = { ...a.pos }; anima(a, .5, k => { a.anda = 1; a.trasPuerta = false; a.pos = { x: de.x - 330 * k, y: de.y + 150 * k, e: de.e * (1 + .1 * k) }; a.alfa = 1 - k; }, () => borra(a));
  },
  llamada(m) { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP(elige(['w', 'p', 'r']), 1.4); plano({ ...GARITA, e: .02 }, 3); dentroDe(m.voz.dur * .6, () => plano(COLA, 2.2)); dentroDe(m.voz.dur + .4, () => boca.className = ''); },
  saluda(m) { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('w', m.voz.dur + .1); reacciona('g', 1, .3); plano({ ...GARITA, e: .03 }, 6); dentroDe(m.voz.dur + .15, () => boca.className = ''); },
  aviso: muestraAviso, rotulos(m) { rotulos(m.L); }, mini(m) {
    if (m.voz) { minis.unshift(m); saleMini(); di(m.voz, 'portero'); gestoP('p', 1); if (m.tipo === 'avanza') plano({ ...COLA, e: .02 }, 4); return; }
    if (minis.some(q => q.user === m.user && q.sub === m.sub)) return;
    minis.push(m); if (minis.length > 25) minis.shift(); if (!hayMini) saleMini(); },
  noche(m) {
    esc.classList.add('n'); FX.sirena(); const n = $('noche'); n.className = 'v'; n.children[0].textContent = '¡HORDA!'; n.children[1].textContent = 'Defensa contra zombis'; plano({ x: 420, y: 1090, z: 1.2 }, 3); dentroDe(.6, () => { bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('p', 1.2); }); reacciona('d', 3, .9);
    horda = ejercitoZ(11, .22, 1400); horda.bien = m.bien; horda.fin = T + 3.9; for (let i = 0; i < 5; i++) dentroDe(.7 + i * .6, FX.grunyido); dentroDe(1.9, () => plano({ x: 560, y: 1120, z: 1.1, e: .03 }, 2));
    const D = Math.max(5.2, m.voz.dur + 2.2);
    dentroDe(3.9, () => { tiembla = T + .5; FX.plof(); if (m.bien) chispas(560, 1450, 40, ['#ffd23f', '#ff8a2a', '#fff'], 900); else { puertaO = 1; dentroDe(1, () => puertaO = 0); } });
    dentroDe(D, () => { n.className = 'v' + (m.bien ? ' ok' : ''); n.children[0].textContent = m.caido ? '¡HA CAÍDO!' : m.bien ? '¡RESISTE!' : '¡HAN ENTRADO!'; n.children[1].textContent = m.caido ? 'Empezamos de cero' : (m.perdidos ? `Hemos perdido a ${m.perdidos} · ` : '') + `Llega el día ${m.dia}`; bocadillo('v', m.voz2.texto); di(m.voz2, 'portero'); gestoP(m.bien ? 'l' : 'r', 1.6); reacciona(m.bien ? 'v' : 'r', 2.4, .9); (m.bien ? FX.bien : FX.mal)(); esc.classList.remove('n'); esc.classList.add('fin'); plano({ x: 640, y: 1080, z: 1.16, e: .02 }, 3); });
    dentroDe(D + m.voz2.dur + .9, () => { n.className = ''; esc.classList.remove('fin'); boca.className = ''; horda = null; plano(GEN); });
  },
  rescate(m) {      // Galaxia: rodeados por la horda, llega el ejército, victoria y partida nueva
    congela = true; esc.classList.add('n', 'gal'); FX.sirena(); const n = $('noche'), L = m.lucha, t0 = T; n.className = 'v'; n.children[0].textContent = '¡RODEADOS!'; n.children[1].textContent = `Día ${m.dia} · ${m.salvados} supervivientes`; plano({ x: 330, y: 1100, z: 1.25 }, 3); reacciona('d', 3, 1); if (jefe) pon(jefe, 'X', 2);
    horda = ejercitoZ(22, .07, 1340); horda.fin = 1e9; horda.tope = 380; for (let i = 0; i < 4; i++) dentroDe(.3 + i * .5, FX.grunyido); asalto = { t0: T + 1.9, dis: [], fin: 0 };
    dentroDe(1.7, () => { n.children[0].textContent = '¡EL EJÉRCITO!'; n.children[1].textContent = `Lo ha llamado @${m.quien}`; n.className = 'v ok'; esc.classList.remove('n'); esc.classList.add('fin'); FX.helice(L - 1); bocadillo('v', m.voz.texto); di(m.voz, 'portero'); gestoP('p', 1.6); plano({ x: 690, y: 1100, z: 1.12 }, 3); dentroDe(m.voz.dur + .1, () => boca.className = ''); reacciona('v', 2, .8); });
    dentroDe(3.4, () => plano({ x: 560, y: 1130, z: 1.06, e: .02 }, 3)); const N = 5, paso = (L - 3.9) / N;
    for (let i = 0; i < N; i++) dentroDe(3.7 + i * paso, () => { if (!asalto) return; asalto.dis.push(T); FX.canon(); tiembla = T + .35; const v = horda.filter(z => !z.adios && T > z.t0).slice(i === N - 1 ? 0 : -5), x = v.length ? v[0].px : 300; v.forEach(z => { z.adios = T + R(0, .15); z.gx = R(260, 700); }); chispas(x + 60, 1400, 34, ['#ffd23f', '#ff8a2a', '#ff5a2a', '#fff', '#5a4a55'], 900); });
    dentroDe(L, () => {
      horda = null; asalto.fin = T; esc.classList.remove('n', 'gal'); esc.classList.add('fin'); n.className = 'v ok'; n.children[0].textContent = '¡VICTORIA!'; n.children[1].textContent = `@${m.quien} salva a ${m.salvados} supervivientes`; bocadillo('v', m.voz2.texto); di(m.voz2, 'portero'); gestoP('l', m.fiesta); reacciona('v', m.fiesta, 1); if (jefe) pon(jefe, 'S', m.fiesta); FX.vip(); plano({ x: 560, y: 1080, z: 1.05, e: .03 }, 3); puertaO = 1;
      for (let i = 0; i < 9; i++) dentroDe(i * .45, () => { chispas(R(120, 960), R(720, 1000), 26, ['#ffd23f', '#8df0c4', '#ff6fae', '#7cc8ff', '#fff'], 700); if (i % 2) FX.cohete(); });
    });
    dentroDe(L + m.fiesta - .45, () => $('velo').className = 'v');
    dentroDe(L + m.fiesta, () => { asalto = null; puertaO = 0; suelta(); n.className = 'v ok'; n.children[0].textContent = 'DÍA 1'; n.children[1].textContent = `Refugios salvados: ${m.victorias}`; bocadillo('v', m.voz3.texto); di(m.voz3, 'portero'); gestoP('r', 1.4); cam = { x: 540, y: 960, z: 1.5 }; plano(GEN, 1.4); });
    dentroDe(L + m.fiesta + .25, () => $('velo').className = ''); dentroDe(L + m.fiesta + m.voz3.dur + .5, () => { n.className = ''; esc.classList.remove('fin'); boca.className = ''; });
  } };
function suelta() { congela = false; if (pendiente) { const m = pendiente; pendiente = null; MSG.estado(m); } }
const ejercitoZ = (n, cada, y0) => Array.from({ length: n }, (_, i) => ({ i: i % 3, t0: T + .5 + i * cada + R(0, .2), y: R(y0, 1640), v: R(.85, 1.2), z: R(0, 9), px: 0 })).sort((a, b) => a.y - b.y);
function entra(a, curra) {
  puertaO = 1; FX.puerta(); (curra ? FX.curra : FX.bien)(); if (!curra) chispas(540, 1000, 22, ['#ffd23f', '#8df0c4', '#fff']); pon(a, curra ? 'k' : 'v', .4); plano({ x: 545, y: 1130, z: 1.34, e: .06 }, 5);
  dentroDe(.32, () => { const de = { ...a.pos }; anima(a, 1.1, k => { a.anda = 1; a.espalda = 1; a.pos = k < .45 ? mez(de, M.umbral, k / .45) : mez(M.umbral, M.dentro, (k - .45) / .55); a.trasPuerta = k > .4; a.alfa = k > .85 ? (1 - k) / .15 : 1; }, () => { borra(a); puertaO = 0; FX.cierra(); if (T - camT > .5) plano(GEN, 2); }); });
}
function echa(a, mordido) {
  FX.mal(); if (mordido) { a.zombi = a.sprite % 3; chispas(a.pos.x, a.pos.y - 200, 18, ['#8fdc3c', '#c6ff6b']); }
  const de = { ...a.pos }, z = M.zombis[Math.floor(R(0, 3))]; a.modo = 'vuela'; pon(a, 'd', 9);
  dentroDe(.18, () => { FX.muelle(); plano({ s: () => ({ x: a.pos.x + 60, y: a.pos.y + 60 }), z: 1.28 }, 5); anima(a, 1.05, k => { a.pos = mez(de, z, k); a.pos.y -= Math.sin(k * Math.PI) * 300; a.giro = -k * 15; a.vuela = 1; }, () => {
    FX.plof(); tiembla = T + .12; chispas(z.x + 40, z.y - 40, 12, ['#a98b7a', '#7a6a80'], 260); zombis.push({ i: a.sprite % 3, x: z.x, y: z.y, e: z.e, f: R(0, 9), n: a.user && !/^Superviv/.test(a.user) ? '@' + a.user : '', t: T }); if (zombis.length > 5) zombis.shift(); borra(a); }); });
}
const ICO = { likes: '❤️', horda: '🧟', comida: '🥫', record: '🏆', varios: '🎁' };
function muestraAviso(m) {      // el servidor lo manda cuando nadie está hablando
  const e = $('aviso'), f = $('afoto'), n = ++nAviso; e.className = 'v ' + m.tipo; $('atit').textContent = m.titulo; $('ausr').textContent = m.user ? '@' + m.user : ''; $('asub').textContent = m.sub || '';
  f.className = ''; if (ICO[m.tipo]) { f.style.background = '#fff6e0'; f.textContent = ICO[m.tipo]; } else { const a = [...gente.values()].find(a => a.user === m.user); foto(f, m.foto, a ? a.sprite : [...m.user || 'a'].reduce((x, c) => x + c.charCodeAt(0), 0) % 12); }
  const vip = m.tipo.startsWith('vip'), r = $('rayos'); gestoP(vip ? 'p' : 'w', 1.6); if (!jefe || jefe.modo === 'garita') plano(m.tipo === 'jefe' || m.tipo === 'fin_jefe' ? { ...GARITA, z: 1.3 } : ['horda', 'comida'].includes(m.tipo) ? { x: 330, y: 1080, z: 1.2, e: .03 } : { x: 560, y: 1080, z: 1.1, e: .035 }, 3.4); if (!['horda', 'comida'].includes(m.tipo)) reacciona('v', 1.8, .7); r.className = vip ? 'v' : ''; if (vip) { e.className = 'v vip'; $('ausr').textContent = `@${m.user} es el\u00a0VIP`; }
  vip ? FX.vip() : ['horda', 'comida'].includes(m.tipo) ? (FX.grunyido(), FX.mal()) : m.tipo === 'record' ? FX.bien() : FX.moneda();
  if (vip) for (let i = 0; i < 5; i++) dentroDe(.25 + i * .5, () => chispas(140 + (i * 370) % 800, 620, 26, ['#ffd23f', '#fff2a8', '#ffb02e', '#fff'], 800));
  else if (!['horda', 'comida'].includes(m.tipo)) chispas(540, 640, 34, ['#ffd23f', '#ffb02e', '#fff', '#8df0c4'], 700);
  dentroDe(.35, () => di(m.voz, 'portero')); dentroDe(Math.max(vip || m.tipo === 'jefe' ? 3.3 : 2, m.voz.dur + .25), () => { if (n === nAviso) { e.classList.remove('v'); r.className = ''; } });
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
function rec(n, x, y, alto, o = {}) {      // recorte con los pies en (x,y); alto es el de la celda original, sin recortar
  const f = F[n]; if (!f) { fallos = 'falta el dibujo ' + n; return; } const s = alto / f[7]; g.save(); g.translate(x, y - TOP); g.globalAlpha = Math.max(0, o.alfa ?? 1);
  if (o.vuela) { g.translate(0, -alto * .45); g.rotate(o.giro); g.translate(0, alto * .45); } else { if (o.giro) g.rotate(o.giro); g.scale((o.esp ? -1 : 1) * (2 - (o.sy || 1)), o.sy || 1); }
  g.drawImage(atlas, f[0], f[1], f[2], f[3], (f[4] - f[6] / 2) * s, f[5] * s - alto * .955, f[2] * s, f[3] * s); g.restore();
}
const labios = () => Math.sin(T * 23) + Math.sin(T * 37) > -.3;
function pose(a) {      // qué hace cada persona en este instante
  if (a.anda) { const k = Math.sin(T * 13 + a.fase) > 0; return a.espalda ? k ? 'x' : 'y' : k ? 'a' : 'b'; }
  if (T < a.gestoFin) return a.gesto;
  if (a.modo === 'marca' && habla.quien === 'gente' && T < habla.fin) { const q = a.guion ? a.guion[Math.max(0, Math.floor((T - a.desde) / .62)) % 12] : 'h'; return q === 'h' ? labios() ? 'h' : 'n' : q; }
  if (a.modo === 'cola' && T > a.tic) { a.tic = T + R(4, 13); if (Math.random() < .6) { pon(a, elige(['g', 'k', 'r', 'h', 'k']), R(.6, 1.5)); return a.gesto; } }
  return (T + a.parp) % 3.7 < .13 ? 'c' : 'n';
}
function actor(a) {
  const p = a.pos, alto = p.e * K, an = a.anda ? Math.sin(T * 13 + a.fase) : 0, c = pose(a), hablando = a.modo === 'marca' && habla.quien === 'gente' && T < habla.fin;
  let salto = 0; if (!a.vuela && !a.anda) salto = c === 'v' ? Math.abs(Math.sin(T * 9 + a.fase)) * .13 : c === 'd' ? Math.abs(Math.sin(T * 14 + a.fase)) * .03 : hablando ? Math.abs(Math.sin(T * 8.5)) * .022 : 0;
  if (!a.vuela) { const q = 1 - salto * 2; g.drawImage(som, p.x - alto * .27 * q, p.y - TOP - alto * .05, alto * .54 * q, alto * .11); }
  const zc = a.zombi != null ? `z${a.zombi}${Math.sin(T * 8) > 0 ? 'a' : 'b'}` : `g${a.sprite}${c}`;
  rec(zc, p.x, p.y - Math.abs(an) * alto * .04 - salto * alto, alto, { alfa: a.alfa, giro: a.vuela ? a.giro : an * .04 + (hablando ? Math.sin(T * 4.3) * .035 : c === 'd' ? Math.sin(T * 40) * .015 : 0), vuela: a.vuela, esp: a.izq, sy: 1 + (a.anda ? 0 : hablando ? Math.sin(T * 17) * .012 : Math.sin(T * 2.6 + a.fase) * .012) });
}
function cartel(txt, x, y, tam, fondo, color, giro = 0, max = 250) {      // nombre pintado dentro de la escena
  g.save(); g.translate(x, y - TOP); g.rotate(giro); g.font = `800 ${tam}px N`; let w = g.measureText(txt).width; if (w > max - 24) { g.font = `800 ${tam * (max - 24) / w}px N`; w = max - 24; }
  g.beginPath(); g.roundRect(-w / 2 - 14, -tam * .75, w + 28, tam * 1.5, 14); g.fillStyle = fondo; g.fill(); g.lineWidth = 5; g.strokeStyle = '#2a1f33'; g.stroke(); g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 2); g.restore();
}
function dibujaJefe() {
  const a = jefe, h = habla.quien === 'jefe' && T < habla.fin, alto = a.pos.e * K; if (a.anda || a.fuera) { actor(a); cartel('@' + a.user, a.pos.x, a.pos.y - alto - 6, 32, '#c659d6', '#fff', 0, 340); return; }
  const c = h ? T % 1.9 > 1.25 ? 'S' : labios() ? 'H' : 'N' : T < a.gestoFin ? a.gesto : (T + a.parp) % 3.9 < .13 ? 'C' : 'N';
  rec(`g${a.sprite}${c.length ? c : 'N'}`, a.pos.x, a.pos.y - (h ? Math.abs(Math.sin(T * 9)) * 7 : Math.sin(T * 2) * 2), alto, { giro: h ? Math.sin(T * 4.1) * .03 : c === 'X' ? Math.sin(T * 16) * .03 : 0 });
}
function dibujaPortero(dt) {      // con jefe en la garita, el portero se aparta a un lado
  aparta += ((jefe && jefe.modo === 'garita' ? 1 : 0) - aparta) * Math.min(1, dt * 5);
  const hb = habla.quien === 'portero' && T < habla.fin, s = Math.sin(T * 21) + Math.sin(T * 33), ph = M.portero.e * 2.42 * .82 * (1 - .2 * aparta), np = T < brazoFin ? brazo : hb ? (s > .4 ? 'h' : s > -.7 ? 'i' : 'n') : T % 4.3 < .13 ? 'c' : 'n', f = F['p' + np] || F.pn, e = ph / f[7], x = M.porteroBase[0] + 118 * aparta, y = M.porteroBase[1] - TOP - 12 * aparta + (hb ? Math.abs(Math.sin(T * 9)) * -7 : Math.sin(T * 2) * 2) - (np === 'l' ? Math.abs(Math.sin(T * 15)) * 6 : 0);
  if (!hb && T > brazoFin && T > ticP) { ticP = T + R(5, 11); gestoP(elige(['t', 'r', 'l', 't']), R(.8, 1.5)); }
  g.save(); g.translate(x, y); g.rotate(hb ? Math.sin(T * 3.7) * .035 : np === 'x' ? Math.sin(T * 17) * .03 : Math.sin(T * .9) * .012); g.drawImage(atlas, f[0], f[1], f[2], f[3], (f[4] - f[6] / 2) * e, f[5] * e - ph * .84, f[2] * e, f[3] * e); g.restore();
}
let ticP = 6;
function dibujaEjercito() {      // helicóptero, tanque y soldados, todos por la derecha
  const q = T - asalto.t0; if (q < 0) return; const fin = asalto.fin ? T - asalto.fin : -1, sal = k => k < 0 ? 0 : k > 1 ? 1 : 1 - (1 - k) ** 3, h = sal(q / 2.4), hx = lerp(1500, 400, h) + Math.sin(T * 1.1) * 40, hy = lerp(800, 1075, h) + Math.sin(T * 1.9) * 14;
  if (fin < 0) { g.save(); g.globalCompositeOperation = 'lighter'; const x = hx - 60, y = hy - TOP - 120, l = g.createLinearGradient(x, y, x - 80, y + 620); l.addColorStop(0, '#fff7c055'); l.addColorStop(1, '#fff7c000'); g.fillStyle = l; const b = Math.sin(T * 1.7) * 90; g.beginPath(); g.moveTo(x - 20, y); g.lineTo(x + 20, y); g.lineTo(x + 170 + b, y + 620); g.lineTo(x - 250 + b, y + 620); g.fill(); g.restore(); }
  rec(`e${Math.floor(T * 22) % 2}`, hx, hy, 380, { esp: 1, giro: -.05 + Math.sin(T * 1.3) * .03 });
  const u = asalto.dis.length ? T - asalto.dis[asalto.dis.length - 1] : 9, tk = sal((q - .7) / 2), tx = lerp(1560, 880, tk) + (u < .5 ? Math.sin(u / .5 * Math.PI) * 34 : 0);
  [[1500, 640, 1330, 0, .9], [1650, 520, 1395, 1, 1.15], [1800, 690, 1500, 1, 1.4], [1900, 560, 1545, 0, 1.6]].forEach(([de, a, y, s, r], i) => { const k = sal((q - r) / 1.7), corre = k < .97 && k > 0; rec(`s${s}${fin >= 0 ? 'v' : corre || u < .3 ? Math.sin(T * 15 + i) > 0 ? 'a' : 'b' : 'a'}`, lerp(de, a, k), y - (fin >= 0 ? Math.abs(Math.sin(T * 8 + i)) * 44 : corre ? Math.abs(Math.sin(T * 15 + i)) * 14 : 0), 370 + (y - 1330) * .3, { esp: 1 }); if (!i) rec(`t${tk < .97 ? Math.floor(T * 14) % 2 : 0}`, tx, 1420, 560, { esp: 1, giro: u < .3 ? .03 * (1 - u / .3) : 0 }); });
  if (u < .16) { g.globalCompositeOperation = 'lighter'; const r = 280 * (1 - u / .2); g.drawImage(lla, tx - 380 - r / 2, 1420 - TOP - 262 - r / 2, r, r); g.globalCompositeOperation = 'source-over'; }
}
const frenteXY = M.frente, cercaXY = M.cerca; let cercaA = 1;
let ant = performance.now(), prox = 0, nf = 0, nl = 0, tl = ant, fallos = '', coste = 0; addEventListener('error', e => fallos = String(e.message).slice(0, 200)); window.medir = () => { const r = { nf, ms: coste / Math.max(1, nf) }; nf = coste = 0; return r; };
function cuadro(now) {
  requestAnimationFrame(cuadro); if (now < prox - 2) return; prox = Math.max(prox + 1000 / FPS, now); const t0 = performance.now(), dt = Math.min(.1, (now - ant) / 1000); T += Math.min(2, (now - ant) / 1000); ant = now;
  if (tiempos.length) { const L = tiempos.filter(x => x[0] <= T); if (L.length) { tiempos = tiempos.filter(x => x[0] > T); L.forEach(x => x[1]()); } }
  mueveCamara(dt); puertaK += (puertaO - puertaK) * Math.min(1, dt * 9); g.setTransform(1, 0, 0, 1, 160, 0); g.clearRect(-160, 0, 1400, 1720);
  // zombis al fondo
  for (const z of zombis) { z.x += Math.sin(T * .3 + z.f) * dt * 9; rec(`z${z.i}${Math.sin(T * 3 + z.f) > 0 ? 'a' : 'b'}`, z.x + 40, z.y, z.e * K, { giro: Math.sin(T * 1.7 + z.f) * .07, esp: Math.cos(T * .3 + z.f) < 0 }); if (z.n && T - z.t < 9) { g.font = '800 24px N'; g.textAlign = 'center'; g.fillStyle = '#c6ff6b'; g.strokeStyle = '#1b2a10'; g.lineWidth = 6; const x = Math.max(110, z.x + 40), y = z.y - TOP - z.e * K - 4; g.strokeText(z.n, x, y); g.fillText(z.n, x, y); } }
  // fuego del bidón
  g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 7; i++) { const k = (T * 1.3 + i / 7) % 1, s = 70 * (1 - k) + 12; g.globalAlpha = 1 - k; g.drawImage(lla, M.fuegoTop[0] - s / 2 + Math.sin(T * 5 + i * 2) * 12, M.fuegoTop[1] - TOP - k * 105 - s / 2, s, s * 1.3); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  // movimiento
  const L = [...gente.values()]; for (const a of jefe ? [...L, jefe] : L) {
    if (a.an) { const n = a.an, k = Math.min(1, (T - n.t0) / n.dur); n.f(k); if (k >= 1) { if (a.an === n) a.an = null; a.anda = 0; n.fin && n.fin(); } }
    else if (a.modo === 'cola') { const d = Math.hypot(a.ob.x - a.pos.x, a.ob.y - a.pos.y); a.anda = d > 7; if (d > 1) a.pos = mez(a.pos, a.ob, Math.min(1, dt * 4)); a.alfa = Math.min(1, a.alfa + dt * 4); } else a.alfa = Math.max(a.alfa, a.modo === 'marca' ? 1 : 0); }
  // puerta e interior
  const [px, py, pX, pY] = M.puerta; g.save(); g.beginPath(); g.rect(px - 8, py - TOP, pX - px + 16, pY - py + 6); g.clip(); for (const a of L) if (a.trasPuerta && gente.has(a.id)) actor(a);
  if (asalto && asalto.fin) for (let i = 0; i < 3; i++) { const a = { sprite: i * 4 + 1, pos: { x: 455 + i * 80, y: 1205 + i % 2 * 22, e: 160 }, fase: i, gesto: 'v', gestoFin: T + 1, alfa: puertaK, modo: 'marca' }; actor(a); }
  if (puertaK < .99) g.drawImage(puerta, M.puertaImg[0], M.puertaImg[1] - TOP - puertaK * (pY - py + 20)); g.restore();
  // cola, de lejos a cerca
  const C = L.filter(a => a.modo === 'cola' && gente.has(a.id)).sort((a, b) => a.pos.y - b.pos.y); for (const a of C) { actor(a); if (a.et.style.display !== 'none') { const s = .55 + a.pos.e / 420, h = a.pos.e * K; a.et.style.transform = `translate(${Math.max(4, a.pos.x - 100)}px,${a.pos.y - h * .97 - 34}px) scale(${s})`; } }
  // garita: portero, jefe y mostrador; después, lo que queda más cerca de la cámara
  dibujaPortero(dt); if (jefe && !jefe.fuera) dibujaJefe();
  g.drawImage(frente, frenteXY[0], frenteXY[1] - TOP); if (jefe && jefe.modo === 'garita') { cartel('JEFE · @' + jefe.user, 893, 1229, 34, '#c659d6', '#fff', .03, 292); cartel('@' + jefe.user, jefe.pos.x, jefe.pos.y - jefe.pos.e * K - 4, 28, '#2a1f33', '#ffd23f', 0, 280); }
  cercaA += ((asalto && T > asalto.t0 ? 0 : 1) - cercaA) * Math.min(1, dt * 4); if (cercaA > .02) { const k = 1 + (ver.Z - 1) * .12, dx = (540 - ver.X) * .1; g.globalAlpha = cercaA; g.drawImage(cerca, 540 + (cercaXY[0] - 540) * k + dx, 1500 + (cercaXY[1] - 1500) * k - TOP, cerca.width * k, cerca.height * k); g.globalAlpha = 1; }
  if (jefe && jefe.fuera) dibujaJefe();
  for (const a of L) if (a.modo !== 'cola' && !a.trasPuerta && gente.has(a.id)) actor(a);
  if (T < escan && frentePers) { const y = frentePers.pos.y - TOP - 400 * Math.abs(Math.sin((escan - T) * 5)); g.fillStyle = '#7dff4a55'; g.fillRect(frentePers.pos.x - 150, y, 300, 60); g.fillStyle = '#d6ffb0'; g.fillRect(frentePers.pos.x - 150, y + 27, 300, 6); }
  if (asalto && T > asalto.t0) dibujaEjercito();
  if (horda) for (const z of horda) { if (T < z.t0) continue; let x = z.px = Math.min((T - z.t0) * 330 * z.v - 180, (horda.tope || 470) + z.z * 12), y = z.y, o = { giro: Math.sin(T * 9 + z.z) * .08 }; const vuela = z.adios ? T - z.adios : horda.bien && T > horda.fin ? T - horda.fin : -1, q = T - horda.fin;
    if (vuela >= 0) { x -= vuela * (z.gx || 700); y += -vuela * 900 + vuela * vuela * 1500; o = { vuela: 1, giro: -vuela * 9 }; } else if (q > 0) { x += q * 120; y -= q * 230; o.alfa = Math.max(0, 1 - q * .9); } if (y > 2100 || o.alfa === 0 || vuela > 1.6) continue; rec(`z${z.i}${Math.sin(T * 9 + z.z) > 0 ? 'a' : 'b'}`, x, y - Math.abs(Math.sin(T * 9 + z.z)) * 14, 470, o); }
  part = part.filter(p => T - p.t < p.d); for (const p of part) { p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; g.globalAlpha = Math.max(0, 1 - (T - p.t) / p.d); g.fillStyle = p.c; g.fillRect(p.x - p.r, p.y - TOP - p.r, p.r * 2, p.r * 2); } g.globalAlpha = 1;
  // la punta del bocadillo señala a quien habla, esté donde esté en la pantalla
  if (boca.classList.contains('v') && boca.ancho) { const x = jefe && boca.classList.contains('j') ? jefe.pos.x : M.porteroBase[0] + 118 * aparta, s = (x - ver.X) * ver.Z + 540; boca.style.setProperty('--p', Math.round(Math.max(40, Math.min(boca.ancho - 80, s - boca.izq - 20))) + 'px'); }
  nf++; nl++; coste += performance.now() - t0;
}
rotulos(await fetch('/config-publica').then(r => r.json()));
requestAnimationFrame(cuadro);
let caido = false;
(function une() { const w = new WebSocket(`ws://${location.host}/ws${location.search === '?ventana' ? '?ventana' : ''}`); let pulso; w.onopen = () => { if (caido) return location.reload(); nl = 0; tl = performance.now();
    pulso = setInterval(() => { const t = performance.now(); if (w.readyState === 1) w.send(JSON.stringify({ c: 'latido', fps: nl / (t - tl) * 1000, audio: AC.state, oculta: document.hidden, fallos })); nl = 0; tl = t; }, 2000); };      // el programa se ha reiniciado: página limpia en la misma ventana
  w.onmessage = e => { const m = JSON.parse(e.data); try { MSG[m.t] && MSG[m.t](m); } catch (x) { console.error(m.t, x); } }; w.onclose = () => { clearInterval(pulso); caido = true; calla(); setTimeout(une, 1000); }; })();
window.listo = 1;
})();
