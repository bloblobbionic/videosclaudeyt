// Búnker 7: el juego del apocalipsis nuclear. Todo lo decide el servidor (refugio.py); aquí se representa.
import * as H from './three.js';
import { SARGENTO, azar, PI, sin, cos, min, max, abs } from './modelo.js';
import * as TR from './trastos.js';
import { creaEscena, SITIO, Particulas } from './escena.js';
import { creaYermo } from './yermo.js';
import { AC, FX, di as decir, calla, nuevoFx, musica, mudo, volumen, tono, soplo } from './sonido.js';
import { Actor, vivos, muneco, prepara, copia, reloj, dentroDe, anima, para, cancela, avanzaReloj, lerp, tope, suave, frena, acel, rebota, R, elige } from './actores.js';
const $ = i => document.getElementById(i), esc = $('esc'), Q = new URLSearchParams(location.search), cv = $('c'), v = (i, si) => $(i).classList.toggle('v', si);
let fallos = ''; addEventListener('error', e => fallos = String(e.message).slice(0, 200)); addEventListener('unhandledrejection', e => fallos = String(e.reason?.message || e.reason).slice(0, 200));
// ---------- tamaño de la ventana ----------
let E = null; const ajusta = () => { const k = min(innerWidth / 1080, innerHeight / 1920); esc.style.transform = `translate(${(innerWidth - 1080 * k) / 2}px,0) scale(${k})`; if (E) { const r = tope(k * devicePixelRatio * 1.5, .6, 1); E.mide(1080 * r, 1920 * r); } }; ajusta(); addEventListener('resize', ajusta);
if (location.search === '?ventana') {      // ventana para capturar: 9:16 exacto y lo más grande que quepa en la pantalla
  const mide = () => { const h = Math.floor(screen.availHeight - (outerHeight - innerHeight)), a = Math.round(h * 9 / 16) + outerWidth - innerWidth; if (abs(outerWidth - a) > 2 || abs(outerHeight - screen.availHeight) > 2) resizeTo(a, screen.availHeight); }; setTimeout(mide, 500); setTimeout(mide, 1500);
}
try { E = await creaEscena(cv, Q.has('ligero') ? +Q.get('ligero') || 2 : 0); } catch (e) { fallos = 'La tarjeta gráfica no deja dibujar en 3D: ' + e.message; const d = document.createElement('div'); d.style.cssText = 'inset:0;display:flex;align-items:center;justify-content:center;text-align:center;padding:90px;font:54px/1.3 N;background:#14181a'; d.textContent = 'Este juego necesita la aceleración gráfica de Edge. Actívala en edge://settings/system y recarga, o vuelve al juego zombi desde el panel.'; esc.append(d); }
if (E) { ajusta(); await document.fonts.ready; }
const S = SITIO, T = () => reloj.T, di = (voz, q) => decir(voz, q, T);
const GP = E && new Particulas(E.gente.s), PP = E && new Particulas(E.puesto.s, 160); let YP = null, Y = null;

// ---------- cámara ----------
const GEN = { x: 540, y: 960, z: 1 }, CAM = { ...GEN }, SAR = { x: 440, y: 1015, z: 1.13 }, VIS = { x: 690, y: 1120, z: 1.18 }, DOS = { x: 560, y: 1040, z: 1.07 }, PUE = { x: 650, y: 1030, z: 1.10 }; let camD = GEN, camV = 3, camT = 0, tiembla = 0, fuerza = 9;
const plano = (q, vel = 3) => { camD = q; camV = vel; camT = T(); }, golpe = (s, f = 9) => { tiembla = T() + s; fuerza = f; };
function mueveCam(dt) {
  const q = camD.s ? { ...camD, ...camD.s() } : camD, t = T(), z = max(1, q.z * (1 + (q.e || 0) * min(6, t - camT))), k = 1 - Math.exp(-dt * camV); CAM.z += (z - CAM.z) * k; CAM.x += (q.x - CAM.x) * k; CAM.y += (q.y - CAM.y) * k;
  const b = E.vista; b.z = CAM.z + .006 * sin(t * .5); b.x = CAM.x + 5 * sin(t * .31); b.y = CAM.y + 5 * sin(t * .43); if (t < tiembla) { const f = fuerza * min(1, (tiembla - t) * 5); b.x += f * sin(t * 71); b.y += f * sin(t * 83 + 1); }
  b.z = max(1.002, b.z); b.x = tope(b.x, -56 + 540 / b.z, 1136 - 540 / b.z); b.y = tope(b.y, -56 + 960 / b.z, 1976 - 960 / b.z);
}

// ---------- carteles ----------
const corta_ = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s, arroba = p => p.vecino ? p.user : '@' + p.user;
let nDice = 0; function dice(cls, quien, texto, dura) {
  const e = $('dice'), n = ++nDice; e.className = 'v ' + cls; $('quien').textContent = quien; $('texto').textContent = texto; $('texto').className = texto.length > 92 ? 'l' : ''; if (dura) dentroDe(dura, () => { if (n === nDice) e.classList.remove('v'); });
}
const calladice = () => { nDice++; v('dice', false); };
const habla_ = (voz, extra = .5) => { dice('', 'SARGENTO', voz.texto, voz.dur + extra); di(voz, 'portero'); };
function alerta(t, s, ok) { const e = $('alerta'); e.className = 'v' + (ok ? ' ok' : ''); e.children[0].textContent = t; e.children[1].textContent = s || ''; }
const finAlerta = () => $('alerta').className = '';
let nRad = { v: 0, a: 0, mide: 0, t: 0 }; function pintaRad() {
  if (T() < nRad.t) return; nRad.t = T() + .09; const f = nRad.mide ? nRad.base * R(.6, 1.5) + R(0, 9) : nRad.a * R(.985, 1.015); nRad.v += (f - nRad.v) * (nRad.mide ? .6 : .45); const x = Math.round(nRad.v); $('rad').textContent = x; $('rad').style.fontSize = x > 999 ? '64px' : ''; $('ticket').querySelector('.med i').style.left = tope(Math.log10(1 + x) / 3.5) * 94 + '%';
}
function radiacion(n, cls, txt) { nRad.a = n; nRad.mide = 0; $('ticket').className = 'v ' + cls; $('est').textContent = txt; }
function suma(s) { for (const k in s || {}) { if (s[k] <= 0 || k === 'gente') continue; const p = $(k)?.closest('.mu'); if (!p) continue; const e = document.createElement('em'); p.querySelectorAll('em').forEach(x => x.remove()); e.textContent = '+' + s[k]; p.append(e); setTimeout(() => e.remove(), 2400); } }
let nCuenta = 0; function cuenta(n) {      // puestos adelantados: suben de 0 al total junto a la foto. Sin regalos no sale
  const e = $('sube'), b = e.firstElementChild, t0 = T() + .3, d = min(1.1, .25 + n * .05), yo = ++nCuenta; e.classList.remove('v'); if (!n) return; e.lastElementChild.textContent = n === 1 ? 'PUESTO' : 'PUESTOS'; b.textContent = '+0';
  const paso = () => { if (yo !== nCuenta) return; const k = tope((T() - t0) / d); b.textContent = '+' + Math.round(n * (1 - (1 - k) ** 2)); if (k < 1) dentroDe(.04, paso); }; dentroDe(.2, () => { e.classList.add('v'); paso(); });
}
let nFicha = 0; function ficha(m, a) {
  const u = $('user'), t = m.voz.texto; u.textContent = arroba(m.p); u.style.transform = ''; u.style.transform = `scaleX(${min(1, 376 / max(1, u.scrollWidth)).toFixed(3)})`; $('msg').textContent = t; $('msg').className = t.length > 84 ? 'x' : t.length > 48 ? 'l' : '';
  $('num').textContent = 'N.º ' + String(1000 + (++nFicha * 7 + Math.floor(azar(m.p.user)() * 8000)) % 9000); $('ficha').className = 'v' + (m.p.vip ? ' vip' : ''); $('ficha').querySelector('header b').textContent = m.p.vip ? 'PASE VIP' : 'FICHA DE ACCESO'; $('sello').className = ''; cuenta(m.p.sube || 0); if (E) E.retrato(a.p, $('retrato'), { boca: elige(['s', 'n', 'f']), fondo: m.p.vip ? '#d8a83a' : '#7fa89a' });
  const av = $('avatar'); av.style.display = 'none'; av.replaceChildren(); if (m.p.foto) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onload = () => av.style.display = 'block'; i.src = m.p.foto; av.append(i); } FX.papel();
}
const fichaFuera = () => { $('ficha').classList.remove('v'); $('ticket').classList.remove('v'); $('sube').classList.remove('v'); };

// ---------- placa de la mesa: quién manda ----------
const lp = document.createElement('canvas'); lp.width = 720; lp.height = 300; let tp = null; if (E) { tp = new H.CanvasTexture(lp); tp.colorSpace = H.SRGBColorSpace; const m = new H.Mesh(new H.PlaneGeometry(.70, .29), new H.MeshBasicMaterial({ map: tp, transparent: true })); m.position.set(-.68, .80, .612); m.rotation.z = .03; m.renderOrder = -5; E.puesto.s.add(m); }
let placaPuesta = ''; function placa(a, b, c) {
  const f = a + b + c; if (!E || f === placaPuesta) return; placaPuesta = f; const g = lp.getContext('2d'); g.clearRect(0, 0, 720, 300); g.fillStyle = '#2a1a10'; g.textAlign = 'center'; const pinta = (t, y, k, fu) => { g.font = `${k}px ${fu}`; const w = g.measureText(t).width; if (w > 610) g.font = `${k * 610 / w}px ${fu}`; g.fillText(t, 360, y); };
  c ? (pinta(a, 98, 62, 'P'), pinta(b, 178, 72, 'M'), g.fillStyle = '#9a2a18', pinta(c, 246, 52, 'P')) : (pinta(a, 142, 108, 'P'), pinta(b, 226, 56, 'M')); tp.needsUpdate = true;
}

// ---------- decorado: puerta, luces, trastos ----------
let anP = null, anA = null; const puerta = (a, d = .55) => { para(anP); const de = E.puerta; if (a ? de < .5 : de > .5) a ? FX.puerta() : FX.cierra(); anP = anima(d * abs(a - de) || .01, k => E.puerta = lerp(de, a, k), () => { if (!a) golpe(.16, 6); }); };
const alarma = (a, d = .35) => { para(anA); const de = E.alarma; anA = anima(d, k => E.alarma = lerp(de, a, k)); }, fogonazo = (d = .8, k0 = 1) => anima(d, k => $('fogonazo').style.opacity = k0 * (1 - k) ** 1.5);
const cajon = {}, cosas = new Set(); function cosa(n, grupo = E.gente) {      // un trasto en escena; se quita solo al acabar el suceso
  const t = cajon[n] ||= TR[n](); t.raiz.position.set(0, 0, 0); t.raiz.rotation.set(0, 0, 0); t.raiz.scale.setScalar(1); t.raiz.visible = true; for (const h in t.h) if (h !== 'raiz') t.h[h].rotation.set(0, 0, 0); grupo.s.add(t.raiz); const c = { t, r: t.raiz, h: t.h, tag: reloj.tag, quita() { t.raiz.parent?.remove(t.raiz); cosas.delete(c); } }; cosas.add(c); return c;
}
const rayo = (() => { if (!E) return null; const m = new H.Mesh(new H.CylinderGeometry(.16, .62, 1, 32, 1, true), new H.MeshBasicMaterial({ color: '#4aff9a', transparent: true, opacity: .15, side: H.DoubleSide, depthWrite: false, blending: H.AdditiveBlending })); m.geometry.translate(0, -.5, 0); return m; })();
const anillo = (() => { if (!E) return null; const m = new H.Mesh(new H.TorusGeometry(1, .05, 12, 70), new H.MeshBasicMaterial({ color: '#8aff5a' })); m.visible = false; E.puesto.s.add(m); return m; })();
const limpia = tag => { cancela(tag); for (const c of [...cosas]) if (tag === undefined || c.tag === tag) c.quita(); for (const a of [...vivos]) if (a.tag && (tag === undefined || a.tag === tag)) a.fuera(); rayo?.parent?.remove(rayo); if (anillo) anillo.visible = false; };
const con = (tag, f) => { const g = reloj.tag; reloj.tag = tag; try { return f(); } finally { reloj.tag = g; } };

// ---------- los de siempre: el sargento, los mutantes de la reja, quien manda y quien ayuda ----------
let sarg, jefe = null, ayuda = null, visita = null, vistoEstado = false; const reja = [], sello_ = E && TR.sello();
if (E) {
  sarg = new Actor(muneco('sargento', SARGENTO), '', { voz: 'portero', ryM: .52, tag: '' }).en(E.puesto).en_(S.mesa.x, S.mesa.y, S.mesa.z); sarg.p.coge(TR.varita(), 'L'); sarg.base = M => { M.aL = .62; M.cL = -1.05; M.bL = .34; M.aR = .72 + .05 * sin(T() * 1.3); M.cR = -.62; M.bR = .26; M.hy += .20; M.mx += .25; };
  [[-1.60, .84, -2.35], [-1.16, .70, -2.8], [-1.98, .72, -2.9]].forEach(([x, y, z], i) => { const a = new Actor(muneco('mut' + i, { mutante: true }), '', { ryM: .35 - i * .12, tag: '' }).en(E.mutantes).en_(x, y, z); a.base = (M, t) => { const f = reja.furia || 0, u = t * (1.6 + 5 * f); M.aL = 1.9 + (.18 + .5 * f) * sin(u); M.aR = 1.8 + (.18 + .5 * f) * sin(u + 1.6); M.cL = M.cR = -.55; M.bL = M.bR = .22; M.hz = .16 * sin(u * .6); M.x = .05 * sin(u * .4); M.y = .02 * sin(u); M.mx = .35 * sin(t * .5); }; a.cara = i % 2 ? 'd' : 'a'; if (i % 2 === 0) a.extra = (M, t, b) => sin(t * .7) > .55 ? 'd' : 'n'; reja.push(a); });
}
const mandaSello = a => { if (!E) return; a.p.h.manoR.add(sello_.raiz); sello_.raiz.rotation.x = PI / 2; sello_.raiz.position.set(0, -.045, .03); sello_.raiz.visible = a.p !== sarg.p || !jefe; }; if (E) mandaSello(sarg);
const quien = () => jefe || sarg, REPOSO = [['t', 1.6], ['k', 1.2], ['n', .9], ['h', 1]]; let ocio = 4;
const sentado = M => { M.aL = .60; M.cL = -.75; M.bL = .30; M.aR = .72; M.cR = -.62; M.bR = .26; M.hy += .22; M.mx += .25; };
function coloca() {      // cada uno a su sitio
  const pon = (a, s, base) => { if (!a) return; a.base = base; if (a.sitio === s) return; const lejos = a.sitio; a.sitio = s; a.va(s, lejos ? .55 : .8, null, { mira: s === S.rincon ? .62 : .52 }); }; pon(sarg, jefe ? S.lado : S.mesa, sarg.base); pon(jefe, S.mesa, sentado); pon(ayuda, jefe ? S.rincon : S.lado, null); mandaSello(quien());
}
if (sarg) sarg.sitio = S.mesa;
const sale_ = a => { a.sitio = null; a.base = null; a.pon('w', 1.1); dentroDe(.5, () => a.va({ x: -2.3, z: -1.0 }, 1.0, () => a.fuera()), true); };
function ponMando(j, h) {
  if (!E) return; const u = j?.user, w = h?.user;
  if (jefe && jefe.user !== u) { const a = jefe; jefe = null; if (w === a.user && !ayuda) { ayuda = a; a.voz = ''; a.pon('v', 1.4); a.gorra = 0; } else sale_(a); }
  if (ayuda && ayuda.user !== w) { const a = ayuda; ayuda = null; if (u === a.user && !jefe) { jefe = a; a.voz = 'jefe'; a.pon('S', 1.3); } else sale_(a); }
  const nace = (user, voz) => con('', () => { const a = new Actor(muneco(user, { gorro: 'oficial' }), user, { voz, tag: '', ryM: .5 }).en(E.puesto).en_(-2.3, .34, -1.0); if (!vistoEstado) a.en_(S.mesa.x, S.mesa.y, S.mesa.z); return a; });
  if (u && !jefe) { jefe = nace(u, 'jefe'); if (vistoEstado) dentroDe(.8, () => { jefe?.pon('S', 1.3); FX.bien(); PP.chispas(-.8, 1.9, -.2, 26, ['#ffd23f', '#ff9de6', '#ffffff']); }); } if (w && !ayuda && w !== u) ayuda = nace(w, '');
  coloca(); u ? placa('MANDA', '@' + corta_(u, 18), `${j.turnos} TURNO${j.turnos === 1 ? '' : 'S'}` + (j.mas > 0 ? ` · Y ${j.mas} MÁS` : '')) : placa('SARGENTO', 'aquí mando yo', '');
}

// ---------- la visita: llega, habla y se va ----------
const llega_ = (a, P) => a.va(S.marca, P, null, { mira: -.52, ritmo: 17 });
const alSuelo = (a, x = 1.95, d = .5) => a.va({ x, y: 0, z: .7 }, d, () => a.fuera(), { ritmo: 18 });
function libera() { const a = visita; visita = null; if (a && vivos.has(a) && !a.yendo) { a.yendo = 1; a.quieto(); alSuelo(a, 1.95, .55); } }
const color = k => ({ verde: ['#8aff4a', '#5ac02a', '#c8ff8a'], tierra: ['#b8a88c', '#a08f74', '#cbbda2'], blanco: ['#f4f0e8', '#dcd6ca', '#ffffff'] })[k];
const nube = (x, y, z, k = 'tierra', n = 12, P = GP) => { for (let i = 0; i < n; i++) P.humo(x, y, z, 1, { color: elige(color(k)) }); };
const vuela = (a, d, vx, vy, gz, spin, fin) => a.mueve(d, (k, p) => { const t = k * d; a.pos.x = p.x + vx * t; a.pos.y = max(-3, p.y + vy * t - 6.2 * t * t); a.pos.z = p.z + gz * t; a.rot.z = -spin * t; a.rot.x = spin * .35 * t; }, fin || (() => a.fuera()));
const pata = (c, t) => { for (let i = 0; i < 3; i++) for (const s of 'LR') { const h = c.h[`p${i}${s}`], f = t * 34 + i * 2.1 + (s === 'L' ? PI : 0); h.rotation.set(0, .5 * sin(f), .25 * cos(f)); } };
const IDA = {      // cómo se va quien no entra. Todas empiezan medio segundo después del sello
  andando(a) { a.pon('a', 4); a.p.suelta(); a.va({ x: 1.9, z: .75 }, 1.75, () => a.fuera(), { ritmo: 8, anda: .75 }); GP.humo(.47, 1.7, .1, 3, { color: '#6a7078', vy: .1 }); },
  trampilla(a) {
    const c = cosa('trampa'); c.r.position.set(.47, .002, .09); const abre = k => { c.h.tL.rotation.z = -1.5 * k; c.h.tR.rotation.z = 1.5 * k; }; FX.golpe(); anima(.12, abre); a.pon('e', 3); a.p.suelta(); E.suelo = true; dentroDe(.42, () => { FX.muelle(); a.mueve(.5, (k, p) => { a.pos.y = -2.4 * k * k; }, () => a.fuera()); }); dentroDe(1.0, () => anima(.16, k => abre(1 - k), () => { FX.golpe(); nube(.47, .05, .3, 'tierra', 7); E.suelo = false; dentroDe(.3, () => c.quita()); }));
  },
  guante(a) {
    const c = cosa('guante'); c.r.rotation.y = PI; c.r.position.set(-1.7, .88, .12); quien().pon('s', .5); dentroDe(.22, () => { FX.muelle(); anima(.16, k => c.r.position.x = lerp(-1.7, .12, k * k), () => { FX.golpe(); golpe(.2, 14); GP.chispas(.32, 1.0, .3, 16, ['#ffffff', '#ffd23f']); a.pon('d', 3); vuela(a, .95, 4.6, 3.4, .5, 11); anima(.5, k => c.r.position.x = lerp(.12, -2.2, suave(k)), () => c.quita()); }); });
  },
  muelle(a) { const c = cosa('trampa'); c.r.position.set(.47, .002, .09); a.p.suelta(); anima(.24, k => a.est = 1 - .5 * k, () => { FX.muelle(); golpe(.15, 8); nube(.47, .1, .2, 'tierra', 9); a.pon('d', 3); anima(.18, k => a.est = lerp(.5, 1.25, k)); anima(.10, k => c.r.position.y = .30 * k, () => anima(.4, k => c.r.position.y = .30 * (1 - k), () => c.quita())); a.mueve(.62, (k, p) => { a.pos.y = 5.2 * frena(k); a.rot.z = -9 * k; }, () => { a.fuera(); tono(1800, 2600, .25, .16, 'triangle'); }); }); },
  tubo(a) {
    const c = cosa('tuboAire'); c.r.position.set(.47, 5.2, .10); FX.puerta(); anima(.38, k => c.r.position.y = lerp(5.2, 1.72, rebota(k)), () => { golpe(.12); FX.aspira(); a.p.suelta(); a.pon('e', 3); anima(.45, k => a.est = 1 + .22 * k); a.mueve(.95, (k, p) => { const q = tope((k - .3) / .7); a.pos.y = 4.4 * q * q + .05 * sin(k * 60) * (1 - q); a.giro = q * 9; }, () => a.fuera()); dentroDe(1.15, () => anima(.45, k => c.r.position.y = lerp(1.72, 5.6, acel(k)), () => c.quita())); });
  },
  cucaracha(a) {
    const c = cosa('cucaracha'), r = c.r; r.scale.setScalar(1.12); r.rotation.y = PI; r.position.set(2.9, 0, .22); FX.patas(2.3); quien().pon('d', 1.2); a.pon('d', 1); const mov = q => anima(q, () => pata(c, T())); mov(2.6); anima(.6, k => r.position.x = lerp(2.9, .95, frena(k)), () => {
      FX.golpe(); a.p.suelta(); a.mueve(.34, (k, p) => { a.pos.x = lerp(p.x, .82, k); a.pos.y = .56 * k + .55 * sin(k * PI); }, () => { a.cabalga = 1; a.ryM = PI / 2; a.pon('v', 3); anima(.35, k => r.rotation.y = PI * (1 - suave(k))); const x0 = r.position.x; a.mueve(1.15, k => { const e = k < .25 ? 0 : acel((k - .25) / .75); r.position.x = x0 + 2.9 * e; a.pos.x = r.position.x - .10; a.pos.y = .56 + .05 * abs(sin(k * 40)); }, () => { a.fuera(); c.quita(); }); }); });
  },
  globos(a) { const c = cosa('globos'); a.p.suelta(); a.pon('v', .5); c.r.scale.setScalar(1.05); const x0 = a.pos.x; FX.cohete(); a.extra = M => { M.aR = 3.0; M.cR = 0; M.bR = -.10; M.aL = 1.2; M.pL = .5 * sin(T() * 5); M.pR = -.5 * sin(T() * 5); M.ojo = 1.3; return T() % 2 < 1 ? 'f' : 'd'; }; a.ryM = 0; const sigue = () => { const w = a.pos.x - x0; c.r.position.set(a.pos.x - .22, a.pos.y + 1.16, a.pos.z); c.r.rotation.z = -.12 * sin(T() * 3); }; anima(.3, k => { c.r.scale.setScalar(.2 + .85 * k); }); a.mueve(2.3, (k, p) => { const q = max(0, k - .12) / .88; a.pos.y = 4.6 * q ** 1.6; a.pos.x = p.x + .22 * sin(q * 7); a.rot.z = .10 * sin(q * 9); sigue(); }, () => { a.fuera(); c.quita(); }); },
  ovni(a) {
    const c = cosa('ovni'), o = c.r; o.position.set(2.6, 4.6, .10); FX.ovni(2.4); anima(2.7, () => { c.h.lu.rotation.y += .12; }); anima(.62, k => { o.position.set(lerp(2.6, .47, frena(k)), lerp(4.6, 2.14, frena(k)), .1); o.rotation.z = -.5 * (1 - k); }, () => {
      o.add(rayo); rayo.scale.set(1, .1, 1); anima(.16, k => rayo.scale.set(1, 2.1 * k, 1)); a.p.suelta(); a.pon('e', 3); a.mueve(1.0, k => { const q = suave(k); a.pos.y = 1.85 * q; a.esca = 1 - .80 * q ** 3; a.giro = q * 10; }, () => { a.fuera(); rayo.parent?.remove(rayo); FX.cohete(); anima(.5, k => { o.position.set(lerp(.47, 3.6, acel(k)), lerp(2.14, 5.0, acel(k)), .1); o.rotation.z = -.6 * k; }, () => c.quita()); }); });
  },
  gancho(a) {
    const c = cosa('gancho'); const dedos = k => { for (let i = 0; i < 3; i++) c.h['g' + i].rotation.set(cos(i * PI * 2 / 3) * -.5 * k, 0, sin(i * PI * 2 / 3) * .5 * k); }; dedos(1); c.r.position.set(.47, 4.4, .10); tono(220, 180, .6, .14, 'square'); anima(.5, k => c.r.position.y = lerp(4.4, 1.60, frena(k)), () => { FX.golpe(); anima(.12, k => dedos(1 - k)); a.p.suelta(); a.pon('e', 3); dentroDe(.2, () => { tono(180, 300, 1, .12, 'square'); a.mueve(1.15, k => { const y = 3.8 * acel(k); a.pos.y = y; c.r.position.y = 1.60 + y; a.rot.z = .16 * sin(k * 14); c.r.rotation.z = .05 * sin(k * 14); }, () => { a.fuera(); c.quita(); }); }); });
  },
  corre(a) { a.pon('z', 9); a.va({ x: .15, z: .62 }, .5, () => { FX.grunyido(); quien().pon('d', 1); dentroDe(.25, () => a.va({ x: 2.1, z: .8 }, .95, () => a.fuera(), { ritmo: 20 })); }, { ritmo: 18 }); },
  baila(a) { a.ryM = 0; a.pon('b', 1.5); for (let i = 0; i < 7; i++) { tono(i % 2 ? 330 : 220, i % 2 ? 330 : 220, .11, .16, 'square', i * .19); soplo(6000, .04, .2, i * .19); } dentroDe(1.45, () => { a.pon('w', 2); a.va({ x: 2.0, z: .7 }, .8, () => a.fuera(), { ritmo: 18 }); }); }
};
const MUTA = { m_gancho: 'gancho', m_tubo: 'tubo', m_trampilla: 'trampilla', m_corre: 'corre', m_baila: 'baila' };
function echa(a, mut, escena) {
  a.yendo = 1; const f = IDA[MUTA[escena] || escena] || IDA[elige(mut ? ['gancho', 'tubo', 'corre'] : ['andando', 'trampilla', 'guante'])];
  if (!mut) { a.pon(elige(['d', 'a', 'h']), .6); dentroDe(.45, () => vivos.has(a) && f(a)); return; }
  a.p.suelta(); a.pon('d', .5); FX.muta(); anima(.42, k => { a.pos.x = S.marca.x + .03 * sin(k * 70); a.est = 1 + .10 * sin(k * 30); }, () => { a.est = 1; nube(.47, .9, .35, 'verde', 16); GP.chispas(.47, 1.1, .4, 18, ['#b8ff5a', '#8aff4a', '#ffffff']); a.cambia(muneco(a.user || 'x', { mutante: true })); a.cara = 'd'; a.pon('z', .9); FX.grunyido(); golpe(.2, 10); quien().pon('d', .9); E.retrato(a.p, $('retrato'), { boca: 'd', fondo: '#5a7a2a', pose: { ojo: 1.3 } }); dentroDe(.62, () => vivos.has(a) && f(a)); });
}
const RES = [{ x: -.36, z: -3.35 }, { x: 1.24, z: -3.3 }, { x: .86, z: -4.5 }];
function entra(a, curra, sala, oficio) {
  a.yendo = 1; limpia('sala'); a.pon('v', .55); GP.confeti(.47, 1.2, .2, 26, 3.4); con('sala', () => {
    if (!sala) {      // modo exprés: la puerta se abre lo justo para pasar
      puerta(1, .3); plano(PUE, 3); dentroDe(.3, () => { if (!vivos.has(a)) return; a.quieto(); a.va(S.umbral, .42, () => a.va(S.dentro, .42, null, { ritmo: 18 }), { ritmo: 18 }); }); dentroDe(1.15, () => puerta(0, .35)); dentroDe(1.5, () => vivos.has(a) && a.fuera()); return;
    }
    const L = (sala.amigos || []).map(q => q.user).slice(0, 3); while (L.length < 2) L.push('vecino' + (L.length + 1 + (nFicha % 3) * 2)); L.forEach((u, i) => { if ([...vivos].some(q => q.user === u && q !== a)) u += '·'; const p = RES[i], q = new Actor(muneco(u), u, { cara: 'f', ryM: -.2 * p.x }).en(E.dentro).en_(p.x, .32, p.z); dentroDe(.25 + i * .12, () => q.pon(i % 2 ? 'w' : 'v', 2.6)); });
    dentroDe(.1, () => { puerta(1); plano(PUE, 3); }); dentroDe(.45, () => { if (curra && vivos.has(a)) { const n = TR.utilDe(oficio || '', () => 1); if (n) a.p.coge(TR.UTIL[n]()); } });
    dentroDe(.62, () => { if (!vivos.has(a)) return; a.quieto(); a.va(S.umbral, .62, () => a.va(S.dentro, .62, () => { a.ryM = 0; a.cara = 'f'; a.pon(curra ? 'S' : 'w', 1.2); FX.bien(); }, { ritmo: 13 }), { ritmo: 14 }); });
    dentroDe(2.85, () => puerta(0, .5)); dentroDe(3.4, () => { for (const q of [...vivos]) if (q.tag === 'sala') q.fuera(); vivos.has(a) && a.fuera(); });
  });
}

// ---------- la cola y las cifras ----------
let laLista = { lista: [], total: 0 }, pag = 0, firmaC = ''; function pintaCola() {
  const { lista, total } = laLista, e = $('cola'), p = lista.length ? pag % (1 + Math.ceil(min(9, lista.length) / 3)) : 0, f = JSON.stringify([p, total, p ? lista.slice((p - 1) * 3, p * 3) : 0]); if (f === firmaC) return; firmaC = f;
  if (!p) { const b = document.createElement('b'); b.textContent = total; e.replaceChildren(b, total ? 'EN EL CHAT ESPERANDO' : 'EN COLA · ¡ESCRIBE Y PASAS YA!'); return; }
  e.replaceChildren(...lista.slice((p - 1) * 3, p * 3).flatMap((q, i) => { const n = document.createElement('i'), s = document.createElement('span'); n.textContent = (p - 1) * 3 + i + 1; n.className = q.vip ? 'vip' : ''; s.textContent = corta_(q.user, 16) + (q.sube > 0 ? ' +' + q.sube : ''); return [n, s]; }));
}
setInterval(() => { pag++; pintaCola(); }, 4000);
const cifra = (i, n) => { const e = $(i), a = +e.textContent; if (a === n) return; e.textContent = n; if (vistoEstado && n > a) { const c = e.parentElement; c.classList.remove('pum'); void c.offsetWidth; c.classList.add('pum'); } };
let turnoTab = 0; setInterval(() => { turnoTab = (turnoTab + 1) % 17; $('tablero').classList.toggle('g', turnoTab > 10 && !!$('regalos').childElementCount); const r = [...$('regalos').children]; r.forEach((e, i) => e.classList.toggle('brilla', i === turnoTab % r.length)); }, 2000);      // los precios salen 12 segundos de cada 34
function rotulos(L) {      // precios: dibujo del regalo de TikTok, monedas y qué da
  $('regalos').replaceChildren(...L.map(r => {
    const d = document.createElement('div'), b = document.createElement('b'), n = document.createElement('span'), i = r.iconos.length ? new Image() : null, u = [...r.iconos]; d.className = 'rg'; n.textContent = r.monedas; b.append(n); if (i) { i.referrerPolicy = 'no-referrer'; i.onerror = () => { const x = u.shift(); x ? i.src = x : (i.remove(), d.classList.add('sin')); }; i.src = u.shift(); b.prepend(i); } else d.classList.add('sin');
    const g = document.createElement('small'); g.textContent = r.regalo; d.append(b, g, r.texto); return d;
  }));
}
const HORA = { amanecer: '#ffd0b0', dia: '#ffffff', tarde: '#ffa070', noche: '#50688c' }, CLIMA = { lluvia: '#a8c8a0', niebla: '#d8d8b0', nieve: '#c8d8f0' };
function ambiente(h, c) { if (!E) return; const a = E.tinteFuera.clone(), b = new H.Color(HORA[h] || '#ffffff'); if (CLIMA[c]) b.multiply(new H.Color(CLIMA[c])); con('', () => anima(2, k => E.tinteFuera.copy(a).lerp(b, k))); }
let congela = false, pendiente = null, ambP = ''; const suelta = () => { congela = false; if (pendiente) { const m = pendiente; pendiente = null; MSG.estado(m); } };

// ---------- avisos ----------
const MALOS = ['horda', 'comida', 'zombis'], ICO = { likes: '❤️', horda: '☢️', comida: '🥫', record: '🏆', varios: '🎁' }; let nAviso = 0;
const cara = (e, url, user, o) => { e.replaceChildren(); const pon = () => { const c = document.createElement('canvas'); c.width = 290; c.height = 290; e.append(c); if (E && user) { const viva = [...vivos].find(a => a.user === user && a.p.k); E.retrato(viva ? viva.p : muneco(user, o), c, { boca: 'f', ...o?.foto }); } }; if (!url) return pon(); const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onerror = () => { i.remove(); pon(); }; i.src = url; e.append(i); };
function muestraAviso(m) {
  const e = $('aviso'), n = ++nAviso, vip = m.tipo.startsWith('vip'), malo = MALOS.includes(m.tipo); $('atit').textContent = m.titulo; $('atit').style.fontSize = m.titulo.length > 15 ? '66px' : ''; $('ausr').textContent = m.user ? vip ? `@${m.user} es el\u00a0VIP` : '@' + m.user : ''; $('asub').textContent = m.sub || '';
  if (ICO[m.tipo]) $('aim').textContent = ICO[m.tipo]; else cara($('aim'), m.foto, m.user, vip ? { corona: 1 } : m.tipo.includes('jefe') ? { gorro: 'oficial' } : undefined); e.className = 'v ' + m.tipo + (malo ? ' malo' : '') + (vip ? ' vip' : '');
  sarg?.pon(malo ? 'd' : vip ? 'v' : 'l', 1.6); plano(DOS, 3); vip ? FX.vip() : malo ? (FX.sirena(1), FX.mal()) : m.tipo === 'record' ? FX.bien() : FX.moneda(); if (E && !malo) { for (let i = 0; i < (vip ? 5 : 1); i++) dentroDe(.2 + i * .45, () => { PP.confeti(R(-.9, .9), .7, 1.0, 34, 5.2); }); }
  dentroDe(.35, () => di(m.voz, 'portero')); dentroDe(max(vip || m.tipo === 'jefe' ? 3.3 : 2, m.voz.dur + .25), () => { if (n === nAviso) { e.className = ''; plano(GEN, 2.4); } });
}
// avisos pequeños (seguidores, compartidos y avances): de uno en uno. Si el sargento lo dice, pasa delante
const minis = []; let hayMini = false, relojMini = [];
function saleMini() {
  relojMini.forEach(clearTimeout); const m = minis.shift(); hayMini = !!m; if (!m) return; const e = $('mini'), t = m.voz ? max(2300, m.voz.dur * 1000 + 200) : minis.length > 3 ? 900 : 2600; e.className = 'v ' + m.tipo; $('musr').textContent = '@' + m.user; $('msub').textContent = m.sub;
  const f = $('mfoto'); f.replaceChildren(); f.textContent = m.foto ? '' : (m.user[0] || '?').toUpperCase(); if (m.foto) { const i = new Image(); i.referrerPolicy = 'no-referrer'; i.onerror = () => { i.remove(); f.textContent = (m.user[0] || '?').toUpperCase(); }; i.src = m.foto; f.append(i); } relojMini = [setTimeout(() => e.classList.remove('v'), t), setTimeout(saleMini, t + 350)];
}

// ---------- multitudes y exterior ----------
const MUTS = ['horda1', 'horda3', 'horda4', 'horda6', 'horda9'], MOLDE = {}, molde = u => MOLDE[u] ||= muneco(u, { mutante: true }), mutante = (i, grupo, x, y, z) => new Actor(copia(molde(MUTS[i % 5])), '', { cara: 'd' }).en(grupo).en_(x, y, z);      // cinco moldes para siempre; la multitud son copias baratas
const etiquetas = new Map(); function etiqueta(a, texto, cls = '') { const e = document.createElement('div'); e.className = 'et ' + cls; e.textContent = texto; $('nombres').append(e); etiquetas.set(a, e); }
function pintaEtiquetas() { for (const [a, e] of etiquetas) { if (!vivos.has(a)) { e.remove(); etiquetas.delete(a); continue; } const { x, y } = E.aPantalla(a.pos.x, a.pos.y + (a.p.q.corona ? 1.95 : 1.72) * a.p.q.alto * a.esca, a.pos.z); e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`; } }
const cargaYermo = async () => { if (!Y && E) { const y = await creaYermo(E); YP = new Particulas(y.gente.s, 300); Y = y; } return Y; };
const corte = f => { $('velo').style.transition = 'opacity .16s'; $('velo').className = 'v'; dentroDe(.2, () => { f(); dentroDe(.08, () => $('velo').className = ''); }); };
const aFuera = () => { esc.classList.add('ev'); E.otra = Y.pinta; Y.seta = Y.onda = -1; Y.brillo = 1; Y.azul = 0; Y.tinte.set('#ffffff'); Y.tinteCielo.set('#ffffff'); Y.sol = null; for (const a of vivos) if (!a.tag) a.p.raiz.visible = true; CAM.x = 540; CAM.y = 960; CAM.z = 1.12; plano(GEN, 1.2); }, aDentro = () => { E.otra = null; esc.classList.remove('ev'); etiquetas.forEach(e => e.remove()); etiquetas.clear(); };
const SITIOS = [[-.62, -.5], [.52, -.9], [-.10, -1.9], [.95, -2.4], [-1.05, -2.9], [.40, -3.8], [-.45, -4.6], [.95, -5.2], [-.10, -6.2]];

// ---------- sucesos sorpresa ----------
const SUCESOS = {
  apagon(m) {
    const z = new Actor(muneco('colado', { mutante: true }), '', { cara: 'n' }).en(E.gente).en_(1.9, 0, .4); tono(300, 40, .7, .4, 'sawtooth'); FX.luz(); anima(.5, k => E.apagon = sin(k * 50) > 0 ? .4 : 1, () => E.apagon = 1); musica(.1); sarg.pon('d', 1.2); dentroDe(1.2, () => z.va({ x: .05, z: .35 }, m.t2 - 1.5, null, { mira: -.7, ritmo: 6, anda: .5 })); dentroDe(1.9, FX.grunyido);
    dentroDe(m.t2 + .05, () => { FX.luz(); anima(.35, k => E.apagon = sin(k * 60) > 0 ? .8 : 0, () => E.apagon = 0); z.pon('w', .7); z.cara = 'f'; golpe(.2); sarg.pon('d', .8); plano(DOS, 4); dentroDe(.75, () => { FX.muelle(); z.pon('d', 2); z.va({ x: 2.1, z: .7 }, .8, () => z.fuera(), { ritmo: 20 }); sarg.pon('x', 1.2); }); }); return () => { E.apagon = 0; musica(1); };
  },
  gallina(m) {
    const c = cosa('gallina', E.puesto), r = c.r, y = 1.0, persigue = new Actor(muneco(m.user || 'vecino1'), m.user || '', {}).en(E.puesto).en_(2.4, 0, y); r.position.set(2.2, 0, y); r.scale.setScalar(1.5); let sen = -1; const corre = (de, a, d, t) => dentroDe(t, () => { sen = Math.sign(a - de); r.rotation.y = sen > 0 ? 0 : PI; anima(d, k => { r.position.x = lerp(de, a, k); r.position.y = .12 * abs(sin(k * d * 15)); c.h.alL.rotation.x = -.9 * abs(sin(k * d * 26)); c.h.alR.rotation.x = .9 * abs(sin(k * d * 26)); c.h.paL.rotation.z = .8 * sin(k * d * 26); c.h.paR.rotation.z = -.8 * sin(k * d * 26); }); });
    corre(1.7, -1.9, 1.5, 0); persigue.pon('v', .1); dentroDe(.45, () => { persigue.pon('p', 1.5); persigue.va({ x: -2.2, z: y }, 1.5, null, { ritmo: 19 }); }); for (const s of [.1, .9, m.t2 + .1, m.t2 + 1]) dentroDe(s, FX.gallina); dentroDe(.8, () => { const h = cosa('huevo', E.puesto); h.r.position.set(.15, 0, y + .05); h.r.scale.setScalar(.01); anima(.2, k => h.r.scale.setScalar(.8 * k)); FX.moneda(); dentroDe(m.t2 + 1.1, () => { suma(m.suma); PP.chispas(.15, .3, y, 18, ['#a8ff5a', '#ffffff']); FX.bien(); h.quita(); }); });
    dentroDe(m.t2 - .25, () => { persigue.cara = 'd'; persigue.va({ x: 2.3, z: y }, 1.45, () => persigue.fuera(), { ritmo: 21 }); persigue.pon('d', 2); sarg.pon('l', 1.8); }); corre(-2.2, 2.2, 1.7, m.t2 + .12);
  },
  paquete(m) {
    const c = cosa('paquete'), p = cosa('paracaidas'), x = .50, z = .15, cae = max(1.6, m.t2 - .55); for (let i = 0; i < 16; i++) tono(92 + i % 2 * 5, 88, .16, .16 * (1 - i / 18), 'sawtooth', i * .13); sarg.pon('i', 1.8); p.r.scale.setScalar(.85); anima(cae, k => { const w = .14 * sin(k * 9) * (1 - k * .6), y = lerp(4.6, 0, k); c.r.position.set(x + w, y, z); c.r.rotation.z = -w * .9; p.r.position.set(x + w * .6, y + .46, z); p.r.rotation.z = -w * .5; }, () => { FX.plof(); FX.golpe(); golpe(.2, 12); nube(x, .1, z + .2, 'tierra', 12); anima(.5, k => { p.r.position.set(x + .9 * k, .46 + .3 * sin(k * PI) - .5 * k, z - .2); p.r.scale.set(.85, .85 * (1 - .8 * k), .85); }, () => p.quita()); });
    dentroDe(m.t2 + .1, () => { anima(.2, k => c.h.ta.rotation.x = -2.1 * frena(k)); FX.golpe(); FX.moneda(); GP.chispas(x, .6, z, 30, ['#ffd23f', '#8df0c4', '#ffffff'], 4); sarg.pon('v', 1.5); for (let i = 0; i < 6; i++) dentroDe(i * .09, () => { const l = TR.UTIL[['lata', 'agua', 'lata', 'pan', 'martillo', 'lata'][i]](), q = { r: l.raiz, h: {}, tag: reloj.tag, quita() { l.tira(); cosas.delete(q); } }; cosas.add(q); E.gente.s.add(l.raiz); const vx = R(-1.2, 1.0); anima(.9, k => { l.raiz.position.set(x + vx * k, .5 + 3.2 * k - 1.0 * k * k, z + .3); l.raiz.rotation.set(k * 7, k * 5, 0); l.raiz.scale.setScalar(1.5 * (1 - k * .5)); }, () => q.quita()); }); }); dentroDe(m.t2 + .8, () => { suma(m.suma); FX.bien(); });
  },
  vendedor(m) {
    const c = cosa('carrito'), z = new Actor(muneco('vendedor', { mutante: '#7ab04a', gorro: 'paja', traje: 'chaleco' }), '', { voz: 'zombi', cara: 's' }).en(E.gente).en_(2.6, 0, .02); let x = 2.4; const lleva = () => { c.r.position.set(z.pos.x - .62, 0, z.pos.z + .34); c.r.rotation.y = -.12; }; for (let i = 0; i < 12; i++) soplo(400, .05, .3, i * .09); z.mueve(1.1, k => { z.pos.x = lerp(2.6, .84, frena(k)); lleva(); }, () => { z.ryM = -.45; }); z.ryM = -PI / 2; anima(1.1, () => { z.anda = .8; }, () => z.anda = 0); dentroDe(1.2, () => { z.pon('g', m.voz.dur); FX.moneda(); plano(DOS, 3); });
    const si = Object.keys(m.suma || {}).length; dentroDe(m.t2, () => { sarg.pon(si ? 'n' : 'x', 1.4); }); dentroDe(m.t2 + m.voz2.dur * .6, () => { suma(m.suma); si ? FX.bien() : FX.mal(); z.pon(si ? 'v' : 'h', .8); }); dentroDe(m.t2 + max(.9, m.voz2.dur * .75), () => { z.ryM = PI / 2; z.anda = .8; z.mueve(.9, (k, p) => { z.pos.x = lerp(.84, 3.1, acel(k)); lleva(); }, () => { z.fuera(); c.quita(); }); });
  },
  bailon(m) {
    const z = new Actor(muneco('bailon', { mutante: true, gafas: 'sol', gorro: '' }), '', { cara: 'f' }).en(E.gente).en_(1.9, 0, .3), c = cosa('radio'), fin = m.dura - 1.0, notas = [0, 0, 7, 0, 5, 3, 0, 10], luces = ['#ff4ac0', '#40c8ff', '#ffc040'].map(q => new H.Color(q)); c.r.scale.setScalar(1.15); c.r.position.set(2.4, 0, .5); z.va({ x: .42, z: .12 }, 1.0, () => { z.ryM = -.1; z.pon('b', 99); mudo(0); }); dentroDe(.55, () => { sarg.pon('d', .8); }); dentroDe(1.0, () => { c.r.position.set(1.0, 0, .45); FX.golpe(); });
    for (let i = 0, t = 1.2; t < fin; t += .2, i++) dentroDe(t, () => { if (i % 2 === 0) tono(150, 46, .13, .55); else soplo(7000, .04, .22); const f = 110 * 2 ** (notas[i % 8] / 12); tono(f, f, .15, .10, 'square'); if (i % 4 === 2) soplo(1900, .1, .35); if (i % 8 === 6) tono(f * 4, f * 4, .12, .06, 'square'); c.r.scale.set(1.15 * (i % 2 ? 1 : .95), 1.15 * (i % 2 ? 1 : 1.08), 1.15); if (i % 3 === 0) E.gente.sol.color.copy(luces[i / 3 % 3]); });
    dentroDe(m.t2 - .9, () => { for (const a of [sarg, jefe, ayuda, ...reja]) if (a) { a.antes = a.base; a.base = null; a.pon('b', fin - m.t2 + .9); } }); const acaba = () => { mudo(1); E.gente.sol.color.set('#ffd9ac'); for (const a of [sarg, jefe, ayuda, ...reja]) if (a && a.antes) { a.base = a.antes; a.antes = null; a.quieto(); } }; dentroDe(fin, () => { acaba(); PP.confeti(.4, .6, .9, 30, 4); z.pon('w', 2); z.va({ x: 2.2, z: .6 }, .9, () => z.fuera(), { ritmo: 17 }); c.quita(); }); return acaba;
  }
};
let suc = null; function finSorpresa() { if (!suc) return; const s = suc; suc = null; esc.classList.remove('sc'); s.fin && s.fin(); limpia('suc'); calladice(); finAlerta(); plano(GEN, 2.4); }
function abreSorpresa(m) {
  finSorpresa(); fichaFuera(); libera(); if (!SUCESOS[m.n]) return; suc = { m }; esc.classList.add('sc'); alerta(m.titulo, m.user ? '@' + m.user : ''); plano({ x: 560, y: 1010, z: 1.03 }, 2.5); con('suc', () => { suc.fin = SUCESOS[m.n](m); const vende = m.n === 'vendedor'; dentroDe(m.t1, () => { dice(vende ? 'z' : '', vende ? 'VENDEDOR RARO' : 'SARGENTO', m.voz.texto, m.voz.dur + .2); di(m.voz, vende ? 'zombi' : 'portero'); if (!vende) sarg.pon(elige(['p', 'g']), m.voz.dur); }); dentroDe(m.t2, () => { habla_(m.voz2, .3); }); dentroDe(1.9, finAlerta); dentroDe(m.dura, finSorpresa); });
}

// ---------- lo que manda el servidor ----------
let nJefe = 0; const MSG = {
  estado(m) {
    if (congela) { pendiente = m; return; } if (m.amb && m.amb + '' !== ambP) { ambP = m.amb + ''; ambiente(...m.amb); }
    esc.classList.toggle('tk', !!m.menu); $('dia').textContent = m.dia; cifra('gente', m.gente); cifra('fuera', m.fuera || 0); for (const k of ['comida', 'defensa']) { $(k).style.transform = `scaleX(${m[k] / 100})`; $(k).classList.toggle('bajo', m[k] < 25); } $('faltan').textContent = m.noche; $('tor').classList.toggle('ya', m.noche < 3);
    laLista = { lista: m.lista || [], total: m.total ?? (m.lista || []).length }; pintaCola(); ponMando(m.jefe, m.ayudante); vistoEstado = true; $('likes').firstElementChild.style.transform = `scaleX(${m.likes / m.meta})`; $('likes').lastElementChild.textContent = `❤ ${m.likes} / ${m.meta} LIKES = CAJA DE SUMINISTROS`; porHacer = laLista.lista.slice(0, 2).map(q => [q.user, q.vip ? { corona: 1 } : undefined]);
  },
  turno(m) {
    libera(); fichaFuera(); calladice(); finAlerta(); esc.classList.remove('sc'); if (!E) return; const P = m.llega || .75, D = m.voz.dur, jefa = jefe; reja.furia = 0; const a = visita = con('visita', () => new Actor(muneco(m.p.user, m.p.vip ? { corona: 1 } : undefined), m.p.user, { voz: 'gente', cara: elige(['n', 's', 's', 'n']), ryM: -PI / 2 }).en(E.gente).en_(S.entrada.x, 0, S.entrada.z)); const u = TR.utilDe(m.voz.texto, azar(m.p.user + m.voz.texto)); if (u) a.p.coge(TR.UTIL[u]());
    llega_(a, P); plano({ x: 600, y: 1000, z: 1.05 }, 3); con('turno', () => {
      dentroDe(P * .62, () => { ficha(m, a); nRad = { v: 0, a: 0, mide: 1, base: R(8, 60), t: 0 }; $('ticket').className = 'v'; $('est').textContent = 'MIDIENDO'; });
      dentroDe(P, () => { di(m.voz, 'gente'); plano({ ...VIS, e: .006 }, 2.4); for (let t = 0, i = 0; t < D - .4; t += 1.5, i++) dentroDe(t, () => a.gf < T() && a.pon(i % 3 === 2 ? elige(['h', 'k', 'n']) : 'g', min(1.4, D - t))); });
      if (D > 1.6) dentroDe(P + D * .5, () => { if (!jefa) { sarg.pon('m', D * .4); FX.geiger(D * .4, 9 + Math.round(D * 3)); } else { jefe?.pon('t', D * .45); sarg.pon('m', D * .4); FX.geiger(D * .4, 9); } plano({ ...DOS, e: .008 }, 2.4); });
    });
  },
  espera_jefe(m) {      // cuenta atrás hasta que el jefe conteste en el chat
    const n = ++nJefe; di(m.voz, 'portero'); sarg?.pon('p', 1); jefe?.pon('t', m.seg); plano({ ...SAR, e: .006 }, 2.4);
    const pinta = s => { if (n !== nJefe) return; if (s <= 0) return calladice(); dice('g', 'DECIDE @' + corta_(m.quien.replace(/^@/, ''), 20), `Escribe ${m.pago ? 'SÍ o CURRA' : 'SÍ, NO o CURRA'} `); const b = document.createElement('b'); b.className = 'nu'; b.textContent = s; $('texto').append(b); if (s < m.seg && s % 6 === 0) { plano([DOS, VIS, SAR][s / 6 % 3], 2.2); visita?.pon(elige(['h', 'k', 't']), 2); } if (s <= 5) tono(880, 880, .07, .12, 'square'); dentroDe(s === m.seg ? m.voz.dur + 1.2 : 1, () => pinta(s - 1)); }; con('turno', () => pinta(m.seg));      // el tiempo corre desde que acaba la pregunta
  },
  prisa(m) { di(m.voz, 'portero'); sarg?.pon(elige(['r', 'p', 'g']), m.voz.dur); plano({ ...SAR, e: .008 }, 3); },
  veredicto(m) {
    nJefe++; if (!E) return; const a = visita && vivos.has(visita) ? visita : null, D = m.voz.dur, manda = m.jefe && jefe ? jefe : sarg, si = m.v === 'E' || m.v === 'T'; dice(m.jefe ? 'j' : '', m.jefe ? 'JEFE · @' + corta_(m.jefe, 20) : 'SARGENTO', m.voz.texto); di(m.voz, m.jefe ? 'jefe' : 'portero'); jefe?.quieto(); manda.pon(elige(['g', 'g', 'n']), max(.2, D - .6)); plano({ ...(Math.random() < .6 ? SAR : DOS), e: .008 }, 2.6); if (a) dentroDe(D * .3, () => a.pon(elige(['n', 'h', 't']), D * .4)); if (m.v === 'M' && a) prepara(a.user || 'x', { mutante: true });
    con('turno', () => {
      if (m.v === 'M') { sarg.pon('m', D * .8); FX.geiger(D, 34); nRad.base = 900; dentroDe(D * .45, () => { nRad.base = 2400; FX.pita(); $('ticket').className = 'v mal'; $('est').textContent = '¡PELIGRO!'; }); }
      dentroDe(max(.05, D - .60), () => manda.pon('s', .95));
      dentroDe(max(.3, D - .25), () => {
        const s = $('sello'); s.style.setProperty('--k', { E: '#1f7a3a', T: '#1c5a9a', F: '#b8261c', M: '#5a8a0a' }[m.v]); s.textContent = { E: 'APTO', T: '¡A CURRAR!', F: 'RECHAZADO', M: 'MUTANTE' }[m.v]; if (m.oficio) { const o = document.createElement('small'); o.textContent = m.oficio.toUpperCase(); s.append(o); } s.style.fontSize = { E: 72, T: 54, F: 50, M: 56 }[m.v] + 'px'; void s.offsetWidth; s.className = 'v'; FX.sello(); golpe(.14, 6); dentroDe(.12, () => m.v === 'E' ? FX.bien() : m.v === 'T' ? FX.curra() : m.v === 'F' ? FX.mal() : 0); suma(m.suma); nRad.mide = 0;
        if (m.v === 'M') radiacion(Math.round(R(2600, 9400)), 'mal', '¡BRILLA!'); else if (m.v === 'F') { const n = Math.round(R(14, 420)); radiacion(n, n > 150 ? 'du' : '', n > 280 ? 'TIBIO' : n > 150 ? 'REGULAR' : 'LIMPIO'); } else radiacion(Math.round(R(2, 60)), '', 'LIMPIO');
        if (ayuda) ayuda.pon(m.v === 'M' ? 'd' : si ? 'v' : 'h', 1.3); if (m.jefe) sarg.pon(si ? 'n' : 'x', 1.1); plano(si ? PUE : DOS, 3); reja.furia = m.v === 'M' ? 1 : 0; dentroDe(1.4, () => { reja.furia = 0; }); dentroDe(1.1, calladice);
        dentroDe(.28, () => esc.classList.add('sc')); dentroDe(si ? (m.sala ? 3.0 : 1.3) : max(1.2, (m.dura || 2.4) - .2), () => esc.classList.remove('sc'));      // el tablero se aparta para que se vea de cuerpo entero
        if (a) si ? entra(a, m.v === 'T', m.sala, m.oficio) : con('visita', () => echa(a, m.v === 'M', m.escena)); dentroDe(3.4, () => plano(GEN, 1.6)); });
    });
  },
  recarga() { location.reload(); },
  corta() {      // «Cortar ya»: silencio, carteles fuera y la persona se marcha
    calla(); nuevoFx(); mudo(1); nJefe++; if (!E) return; suc = null; const a = visita && vivos.has(visita) ? visita : null; if (a) a.tag = ''; limpia(); visita = null; aDentro(); for (const x of ['aviso', 'alerta']) $(x).className = ''; $('velo').className = ''; $('fogonazo').style.opacity = 0; calladice(); fichaFuera(); esc.classList.remove('sc', 'ev'); Object.assign(E, { apagon: 0, suelo: false, alarma: 0 }); reja.furia = 0; E.gente.sol.color.set('#ffd9ac'); if (E.puerta > 0) puerta(0, .4); for (const q of [sarg, jefe, ayuda, ...reja]) if (q) { q.quieto(); if (q.antes) { q.base = q.antes; q.antes = null; } } plano(GEN, 3); GP.vacia(); PP.vacia(); congela = false; suelta();
    if (a) { a.rot = { x: 0, z: 0 }; a.est = a.esca = 1; a.giro = 0; a.extra = null; a.grupo === E.gente && a.pos.y < .5 && a.pos.y > -.1 ? (a.quieto(), a.va({ x: 1.95, y: 0, z: .7 }, .5, () => a.fuera(), { ritmo: 18 })) : a.fuera(); }
  },
  tiempo(m) { habla_(m.voz); sarg?.pon(elige(['g', 'p']), m.voz.dur); plano({ ...SAR, e: .006 }, 2.4); dentroDe(m.voz.dur + .3, () => plano(GEN)); }, sorpresa: m => E && abreSorpresa(m), llamada(m) { habla_(m.voz); sarg?.pon(elige(['w', 'p', 'g']), min(2.4, m.voz.dur)); plano({ ...SAR, e: .006 }, 2.4); dentroDe(m.voz.dur + .4, () => plano(GEN, 2)); },
  puesto(m) { minis.unshift({ tipo: 'puesto', user: m.user, sub: !m.n ? '¡Te toca ahora mismo!' : m.n === 1 ? '¡Eres el siguiente!' : `Vas el ${m.n}.º · ${m.n - 1} delante` }); if (!hayMini) saleMini(); },
  aviso: muestraAviso, rotulos(m) { rotulos(m.L); }, mini(m) {
    if (m.voz) { minis.unshift(m); saleMini(); di(m.voz, 'portero'); sarg?.pon('p', 1); return; } if (minis.some(q => q.user === m.user && q.sub === m.sub)) return; minis.push(m); if (minis.length > 25) minis.shift(); if (!hayMini) saleMini(); },
  noche(m) {      // tormenta radiactiva: salta la alarma y los mutantes cargan contra el puesto
    if (!E) return; libera(); fichaFuera(); limpia('noche'); esc.classList.add('sc'); con('noche', () => {
      const D = max(5.2, m.voz.dur + 2.2), L = []; alarma(1); FX.sirena(2); reja.furia = 1; alerta('¡TORMENTA RADIACTIVA!', 'Vienen los mutantes'); plano(DOS, 2.4); sarg.pon('d', .8); jefe?.pon('d', 3); ayuda?.pon('d', 3); dentroDe(.6, () => { habla_(m.voz, .2); sarg.pon('p', 1.6); }); for (const t of [.4, 1.5, 2.6]) dentroDe(t, () => { fogonazo(.35, .35); FX.trueno(); }); for (let i = 0; i < 6; i++) dentroDe(.7 + i * .5, FX.grunyido);
      for (let i = 0; i < 8; i++) dentroDe(1.25 + i * .17, () => { const z = .95 + (i % 3) * .28, a = mutante(i, E.puesto, 2.3, 0, z); L.push(a); a.pon('z', 9); a.va({ x: -.2 + (i % 4) * .34, z }, 3.75 - 1.25 - i * .17, null, { ritmo: 17, sinGiro: 1, curva: k => k }); a.ryM = a.ry = -.95; }); dentroDe(2.2, () => { for (let i = 0; i < 8; i++) dentroDe(i * .2, FX.paso); });
      dentroDe(3.9, () => { golpe(.6, 22); if (m.bien) { sarg.pon('s', .6); FX.boom(); fogonazo(.5, .7); anillo.visible = true; anillo.position.set(-.3, .9, .7); anima(.7, k => anillo.scale.setScalar(.2 + 4.2 * frena(k)), () => anillo.visible = false); L.forEach((a, i) => { a.pon('d', 9); vuela(a, 1.25, R(2.6, 5), R(3, 5), R(.2, 1.0), R(8, 13)); }); PP.chispas(-.2, 1.0, .9, 40, ['#8aff5a', '#ffffff', '#ffd23f'], 6); } else { FX.golpe(); FX.mal(); L.forEach((a, i) => a.va({ x: -2.6 - i * .1, z: a.pos.z }, 1.0 + i * .08, () => a.fuera(), { ritmo: 20, sinGiro: 1 })); for (let i = 0; i < 5; i++) dentroDe(i * .12, () => nube(R(-1, .8), .2, 1.2, 'tierra', 6, PP)); sarg.pon('d', 1.6); } });
      dentroDe(D, () => { esc.classList.remove('sc'); alarma(0, .8); reja.furia = 0; alerta(m.caido ? '¡HA CAÍDO!' : m.bien ? '¡AGUANTAMOS!' : '¡HAN ENTRADO!', m.caido ? 'Empezamos de cero' : (m.perdidos ? `Hemos perdido a ${m.perdidos} · ` : '') + `Llega el día ${m.dia}`, m.bien); habla_(m.voz2); for (const a of [sarg, jefe, ayuda]) a?.pon(m.bien ? 'v' : 'a', 2.2); (m.bien ? FX.bien : FX.mal)(); if (m.bien) PP.confeti(0, .6, 1, 50, 5.4); }); dentroDe(D + m.voz2.dur + .9, () => { finAlerta(); plano(GEN); limpia('noche'); });
    });
  },
  arrasa(m) {      // Corgi: cae la bomba atómica y la onda se lleva a toda la cola
    if (!E) return; libera(); fichaFuera(); limpia('arrasa'); congela = true; esc.classList.add('ev'); con('arrasa', () => {
      const L = m.paso, gente = []; alarma(1); FX.sirena(1); reja.furia = 1; alerta('¡BOMBA ATÓMICA!', `La ha lanzado @${m.quien}`); plano(SAR, 3); for (const a of [sarg, jefe, ayuda]) a?.pon('d', 1.6); dentroDe(.4, () => { dice('', 'SARGENTO', m.voz.texto, m.voz.dur + .4); di(m.voz, 'portero'); }); const nom = laLista.lista.slice(0, 9).map(q => q.user); while (nom.length < 6) nom.push('cola' + nom.length); nom.forEach((u, i) => dentroDe(.15 + i * .12, () => prepara(u)));
      dentroDe(1.45, () => { if (!Y) return; corte(() => {
        aFuera(); alarma(0, .01); nom.forEach((u, i) => { const [x, z] = SITIOS[i], a = new Actor(muneco(u), u, { ryM: Math.atan2(-1.4 - x, -8 - z) + R(-.2, .2) + (i < 3 ? 2.2 : 0) }).en(Y.gente).en_(x, 0, z); gente.push(a); if (!u.startsWith('cola') && i < 6) etiqueta(a, '@' + corta_(u, 14)); }); FX.silbido(1.9); const b = cosa('bomba', Y.lejos); b.r.scale.setScalar(2.6); b.r.rotation.x = PI; dentroDe(.35, () => gente.forEach((a, i) => { a.ryM = .3 * sin(i * 3) + (a.pos.x < 0 ? .4 : -.2); dentroDe(R(0, .4), () => a.pon('i', 1.0)); })); anima(1.95, k => { b.r.position.set(lerp(-3.5, Y.X, k), lerp(17, 1.0, k * k * .6 + k * .4), Y.Z + 4); b.r.rotation.z = .5 - .4 * k; }, () => b.quita());
        dentroDe(.35, finAlerta); dentroDe(1.3, () => gente.forEach(a => a.pon('d', 9)));
        dentroDe(1.95, () => { fogonazo(1.3); FX.boom(); golpe(2.2, 26); Y.brillo = 2.6; anima(1.5, k => Y.brillo = lerp(2.6, 1, frena(k))); const t0 = T(); Y.tinteCielo.set('#ffb060'); anima(9, () => Y.seta = T() - t0); anima(1.15, k => Y.onda = k, () => Y.onda = -1); dentroDe(1.7, () => plano({ x: 480, y: 800, z: 1.14, e: .02 }, 1.1)); });
        gente.forEach((a, i) => dentroDe(1.95 + .62 + (a.pos.z + 7) * .055, () => { a.pon('e', 9); a.p.suelta(); FX.muelle(); vuela(a, R(1.5, 1.9), R(-1.6, 1.6), R(5, 7.4), R(1.6, 3.4), R(-9, 9)); })); dentroDe(1.95 + .5, () => { for (let j = 0; j < 9; j++) dentroDe(j * .07, () => { for (let i = 0; i < 9; i++) YP.mas('b', { x: R(-3.4, 3.4), y: R(.05, .5), z: -8 + j * 1.15, vx: R(-.6, .6), vy: R(.4, 1.6), vz: 6, f: 1.3, r0: .18, r1: R(.4, .8), dura: R(.8, 1.4), color: elige(['#d8b284', '#c49a6c', '#e8c89c']) }); }); }); }); });
      dentroDe(L, () => corte(() => { gente.forEach(a => vivos.has(a) && a.fuera()); aDentro(); reja.furia = 0; laLista = { lista: [], total: 0 }; pintaCola(); alerta('¡COLA ARRASADA!', (m.n > 1 ? `${m.n} fuera · ` : '') + 'Comenta y vuelves a la cola', true); CAM.z = 1.2; plano(DOS, 2); golpe(.5, 10); nube(0, .3, 1.0, 'tierra', 16, PP); FX.mal(); habla_(m.voz2); sarg.pon('h', 1.8); }));
      dentroDe(L + .95, () => suelta()); dentroDe(L + 1.0 + max(2.4, m.voz2.dur), () => { finAlerta(); plano(GEN); limpia('arrasa'); });
    });
  },
  rescate(m) {      // Galaxia: rodeados de mutantes, llega el ejército, victoria y partida nueva
    if (!E) return; libera(); fichaFuera(); limpia('rescate'); congela = true; esc.classList.add('ev'); con('rescate', () => {
      const L = m.lucha, Z = []; alarma(1); FX.sirena(1); reja.furia = 1; alerta('¡RODEADOS!', `Día ${m.dia} · ${m.salvados} supervivientes`); plano(SAR, 3); for (const a of [sarg, jefe, ayuda]) a?.pon('d', 1.4); for (let i = 0; i < 4; i++) dentroDe(.3 + i * .4, FX.grunyido); prepara(m.quien, { corona: 1 });
      dentroDe(1.45, () => { if (!Y) return; corte(() => {
        aFuera(); alarma(0, .01); Y.tinteCielo.set('#c87a5a'); for (let i = 0; i < 15; i++) { const an = -1.1 + 2.2 * (i % 8) / 7, d = 1.9 + Math.floor(i / 8) * 1.3, a = mutante(i, Y.gente, -.2 + sin(an) * d * 1.05, 0, -6.2 + cos(an) * d); a.ryM = Math.atan2(-1.45 - a.pos.x, -8 - a.pos.z); a.pon('z', 99); a.va({ x: a.pos.x * .93 - .05, z: a.pos.z - .5 }, 4, null, { ritmo: 5, anda: .5 }); Z.push(a); dentroDe(R(1.3, 2.0), () => { if (a.yendo) return; para(a.an); a.anda = 0; a.ryM = R(-.5, .7); a.pon('d', 99); }); }
        alerta('¡EL EJÉRCITO!', `Lo ha llamado @${m.quien}`, true); dice('', 'SARGENTO', m.voz.texto, m.voz.dur + .4); di(m.voz, 'portero'); FX.helice(L - 1.5); const h = cosa('helicoptero', Y.gente), t = cosa('tanque', Y.gente), an = L + m.fiesta; h.r.scale.setScalar(1.25); h.r.rotation.y = PI + .35; anima(an, () => { h.h.he.rotation.y += .9; h.h.co.rotation.z += .9; h.r.position.y += .004 * sin(T() * 3); }); anima(2.0, k => { h.r.position.set(lerp(5.5, .75, frena(k)), lerp(5.2, 3.5, frena(k)), -5.5); h.r.rotation.z = .25 * (1 - k); }); t.r.scale.setScalar(1.15); t.r.rotation.y = 2.35; anima(2.0, k => t.r.position.set(lerp(3.6, 1.0, frena(k)), 0, lerp(.2, -1.4, frena(k)))); dentroDe(1.1, finAlerta);
        const N = 5, paso = (L - 1.65 - 2.3) / N; for (let i = 0; i < N; i++) dentroDe(2.1 + i * paso, () => { FX.canon(); golpe(.35, 16); fogonazo(.18, .3); anima(.3, k => t.h.ca.position.x = .34 - .22 * sin(k * PI)); YP.humo(.45, 1.0, -2.0, 6, { color: '#f0e4d0' }); const v = i === N - 1 ? Z.filter(a => !a.yendo) : Z.filter(a => !a.yendo).slice(-3); v.forEach((a, j) => { a.yendo = 1; dentroDe(.08 + j * .04, () => { YP.chispas(a.pos.x, .8, a.pos.z, 9, ['#ffd23f', '#ff8a2a', '#ffffff'], 5); YP.humo(a.pos.x, .3, a.pos.z, 5); a.pon('e', 9); vuela(a, 1.5, R(-3, 3), R(5, 8), R(-1, 2), R(-10, 10)); }); }); }); }); });
      dentroDe(L, () => { alerta('¡VICTORIA!', `@${m.quien} salva a ${m.salvados} supervivientes`, true); dice('', 'SARGENTO', m.voz2.texto, m.voz2.dur + .4); di(m.voz2, 'portero'); FX.vip(); if (!Y) return; const t0 = Y.tinte.clone(); anima(1.4, k => { Y.azul = suave(k); Y.tinte.copy(t0).lerp(new H.Color('#eef4d8'), k); Y.sol = new H.Color('#ffd0a0').lerp(new H.Color('#fff4dc'), k); }); plano({ x: 545, y: 1050, z: 1.10 }, 1.2);
        const he = new Actor(muneco(m.quien, { corona: 1 }), m.quien, { cara: 'f', ryM: .05 }).en(Y.gente).en_(-.35, 0, -1.7); he.pon('v', 99); etiqueta(he, '@' + corta_(m.quien, 18), 'o'); he.esca = .01; anima(.35, k => he.esca = max(.01, 1.12 * rebota(k))); [[-1.15, -3.2, 'vecino1'], [.35, -4.2, 'vecino2'], [-.55, -4.8, 'vecino3']].forEach(([x, z, u], i) => { const a = new Actor(muneco(u), '', { cara: 'f' }).en(Y.gente).en_(-1.45, 0, -7.4); a.va({ x, z }, .9 + i * .1, () => a.pon(i % 2 ? 'b' : 'v', 99), { mira: 0, ritmo: 17 }); }); for (let i = 0; i < 9; i++) dentroDe(i * .42, () => { YP.confeti(R(-1.4, 1.4), .3, R(-3, -.5), 40, 6.4); if (i % 2) FX.cohete(); }); });
      dentroDe(L + m.fiesta - .3, () => { $('velo').style.transition = 'opacity .28s'; $('velo').className = 'v'; }); dentroDe(L + m.fiesta, () => { for (const a of [...vivos]) if (a.tag === 'rescate') a.fuera(); aDentro(); reja.furia = 0; suelta(); alerta('DÍA 1', `Búnkeres salvados: ${m.victorias}`, true); habla_(m.voz3); sarg.pon('g', 1.6); CAM.z = 1.3; plano(GEN, 1.4); $('velo').className = ''; }); dentroDe(L + m.fiesta + m.voz3.dur + .5, () => { finAlerta(); limpia('rescate'); });
    });
  }
};

// ---------- a rodar: 30 fotogramas por segundo, los mismos que tiene el directo ----------
let porHacer = [], ocioT = 3; const FPS = +(Q.get('fps') || 30); let ant = performance.now(), prox = 0, nl = 0, tl = ant, lentos = 0;
function vida(dt) {
  avanzaReloj(dt); if (!E) return; const t = T(), vol = volumen(t); if (t > ocioT) { ocioT = t + R(3, 7); const a = elige([sarg, jefe, ayuda].filter(Boolean)); if (a.gf < t && !a.an) { const [g, d] = elige(REPOSO); a.pon(g, d); } }
  for (const a of [...vivos]) { if (a.grupo === E.gente && a.pos.z < -1.42) a.en(E.dentro); a.vive(dt, vol); } GP.mueve(dt); PP.mueve(dt); YP && YP.mueve(dt); mueveCam(dt); if ($('ticket').classList.contains('v')) pintaRad();
}
const pinta = () => { if (!E) return; E.pinta(T()); pintaEtiquetas(); };
function cuadro(now) {
  requestAnimationFrame(cuadro); if (now < prox - 2) return; prox = max(prox + 1000 / FPS, now); let dt = min(2, (now - ant) / 1000); ant = now; while (dt > .1) { vida(.1); dt -= .1; } vida(dt); pinta(); nl++;
  if (porHacer.length && (!visita || visita.yendo) && !congela) { const [u, o] = porHacer.shift(); prepara(u, o); }      // se va vistiendo a quien viene detrás, de uno en uno
}
rotulos(await fetch('/config-publica').then(r => r.json())); placa('SARGENTO', 'aquí mando yo', '');
if (E) { MUTS.forEach(molde); for (const c of Object.values(E.capas)) for (const u of ['tB', 'tV', 'tR', 'tC', 'tD']) c.u[u]?.value && E.r.initTexture(c.u[u].value); setTimeout(() => cargaYermo().catch(e => fallos = 'exterior: ' + e.message), Q.has('pasos') ? 0 : 1500); }
if (Q.has('pasos')) window.paso = (s, dib = true) => { for (let k = 0; k < s - 1e-6; k += 1 / 30) vida(min(1 / 30, s - k)); if (dib) pinta(); }; else requestAnimationFrame(cuadro);
Object.assign(window, { G: { E, MSG, T, vivos, get Y() { return Y; } } });
let caido = false;
(function une() { const w = new WebSocket(`ws://${location.host}/ws${location.search === '?ventana' ? '?ventana' : ''}`); let pulso; w.onopen = () => { if (caido) return location.reload(); nl = 0; tl = performance.now();
    pulso = setInterval(() => { const t = performance.now(), f = nl / (t - tl) * 1000; lentos = !document.hidden && T() > 8 && f < 21 ? lentos + 1 : 0; if (lentos > 3 && !Q.get('fps') && E && E.ligero < 2) { E.ligero++; lentos = 0; ajusta(); reja.forEach((a, i) => a.p.raiz.visible = i < 2 - E.ligero + 1); } if (w.readyState === 1) w.send(JSON.stringify({ c: 'latido', fps: f, audio: AC.state, oculta: document.hidden, fallos: window.fallo || fallos })); nl = 0; tl = t; }, 2000); };      // si va justo de fotogramas, baja la calidad sola
  w.onmessage = e => { const m = JSON.parse(e.data); if (suc && ['noche', 'rescate', 'arrasa', 'turno', 'sorpresa'].includes(m.t)) finSorpresa(); try { MSG[m.t] && MSG[m.t](m); } catch (x) { console.error(m.t, x); fallos = m.t + ': ' + x.message; } }; w.onclose = () => { clearInterval(pulso); caido = true; calla(); setTimeout(une, 1000); }; })();
window.listo = 1;
