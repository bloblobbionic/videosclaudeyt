// Motor de series 3D por código: raymarching en WebGL2 (cada píxel se calcula en el shader),
// voz + efectos en una pista, subtítulos, marcador LED, tarjeta de voto y botón de grabar.
// EP (datos del episodio) y GLSL_COMMON / GLSL_EP se inyectan al construir el HTML.
(function () {
  const W = 1080, H = 1920;
  const out = document.getElementById('out');
  const ctx = out.getContext('2d');
  const gl3 = document.createElement('canvas');
  const gl = gl3.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true });
  let RES = parseFloat(new URLSearchParams(location.search).get('res') || '0.33');
  const audio = document.getElementById('aud');
  const st = document.getElementById('st');
  const say = m => { st.textContent = m; st.style.display = m ? 'block' : 'none'; };

  // ---------- WebGL ----------
  const VS = `#version 300 es
  in vec2 a; out vec2 vUv; void main(){ vUv=a*.5+.5; gl_Position=vec4(a,0,1); }`;
  const FS_SCENE = `#version 300 es
  precision highp float; precision highp int;
  in vec2 vUv; out vec4 o;
  uniform vec2 uRes; uniform float uT, uLT, uDur; uniform int uScene;
  uniform vec3 uCam, uTgt; uniform float uFov, uRoll;
  uniform vec4 uP0, uP1, uP2;
  ${GLSL_COMMON}
  ${GLSL_EP}
  void main(){
    vec2 uv = (vUv-.5)*vec2(uRes.x/uRes.y,1.);
    vec3 ro = uCam; vec3 f = normalize(uTgt-uCam);
    vec3 r = normalize(cross(f, vec3(sin(uRoll),cos(uRoll),0.))); vec3 u = cross(r,f);
    vec3 rd = normalize(f*uFov + uv.x*r + uv.y*u);
    o = vec4(render(ro, rd), 1.);
  }`;
  const FS_POST = `#version 300 es
  precision highp float;
  in vec2 vUv; out vec4 o; uniform sampler2D tx; uniform float uT, uDark, uFlash, uCA, uGlitch; uniform vec2 uRes;
  float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
  void main(){
    vec2 uv=vUv;
    if(uGlitch>0.){ float b=floor(uv.y*24.+floor(uT*20.)); if(h(vec2(b,floor(uT*20.)))<uGlitch) uv.x+= (h(vec2(b,1.))-.5)*.08; }
    vec2 d=(uv-.5)*uCA;
    vec3 c=vec3(texture(tx,uv+d).r, texture(tx,uv).g, texture(tx,uv-d).b);
    float v=1.-.55*pow(length((vUv-.5)*vec2(1.,.8))*1.25, 2.2);
    c*=v;
    c+= (h(vUv*uRes+fract(uT*7.))-.5)*.05;
    c = mix(c, vec3(0), uDark); c += uFlash;
    o=vec4(c,1);
  }`;
  function sh(type, src) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { const e = gl.getShaderInfoLog(s); console.error(e); document.title = 'ERR ' + e; throw e; }
    return s;
  }
  function prog(fs) {
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
    gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p); return p;
  }
  const PS = prog(FS_SCENE), PP = prog(FS_POST);
  const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  let fbo, tex, rw, rh;
  function setRes(r) {
    RES = r; rw = Math.round(W * r); rh = Math.round(H * r); gl3.width = rw; gl3.height = rh;
    if (tex) { gl.deleteTexture(tex); gl.deleteFramebuffer(fbo); }
    tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, rw, rh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    fbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  }
  setRes(RES);
  const U = (p, n) => gl.getUniformLocation(p, n);

  // ---------- tiempo / planos ----------
  const shots = EP.shots; const TOTAL = EP.total;
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  function shotAt(t) { let i = 0; while (i < shots.length - 1 && shots[i + 1].t <= t) i++; return i; }
  function hash(n) { return (Math.sin(n * 127.1) * 43758.5453) % 1; }

  // ---------- 2D: textos ----------
  const FONT = '"Inter", system-ui, sans-serif';
  function rrect(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  // marcador LED de matriz de puntos
  const ledC = document.createElement('canvas'); const lc = ledC.getContext('2d', { willReadFrequently: true });
  function led(text, cx, cy, cell, col, panel) {
    lc.font = 'bold 9px monospace'; const lines = text.split('\n');
    const tw = Math.max(...lines.map(l => Math.ceil(lc.measureText(l).width))) + 2, th = lines.length * 9 + 1;
    ledC.width = tw; ledC.height = th; lc.font = 'bold 9px monospace'; lc.fillStyle = '#fff'; lc.textBaseline = 'top';
    lines.forEach((l, i) => lc.fillText(l, 1, i * 9));
    const d = lc.getImageData(0, 0, tw, th).data; const w = tw * cell, h = th * cell; const x0 = cx - w / 2, y0 = cy - h / 2;
    if (panel !== false) { ctx.fillStyle = '#07090c'; rrect(x0 - cell * 2, y0 - cell * 2, w + cell * 4, h + cell * 4, cell); ctx.fill();
      ctx.strokeStyle = '#2a2f36'; ctx.lineWidth = cell * .6; ctx.stroke(); }
    ctx.save(); ctx.shadowColor = col; ctx.shadowBlur = cell * 1.5;
    for (let y = 0; y < th; y++) for (let x = 0; x < tw; x++) {
      const on = d[(y * tw + x) * 4 + 3] > 100; ctx.fillStyle = on ? col : 'rgba(255,255,255,0.04)';
      ctx.beginPath(); ctx.arc(x0 + x * cell + cell / 2, y0 + y * cell + cell / 2, cell * .38, 0, 7); ctx.fill();
    }
    ctx.restore();
  }
  function wrapWords(words, maxW, font) {
    ctx.font = font; const rows = [[]]; let w = 0;
    for (const wd of words) { const ww = ctx.measureText(wd.w + ' ').width; if (w + ww > maxW && rows[rows.length - 1].length) { rows.push([]); w = 0; } rows[rows.length - 1].push(wd); w += ww; }
    return rows;
  }
  function subtitle(t) {
    const L = EP.lines.find(l => t >= l.s - .05 && t < l.e + .35); if (!L || L.nosub) return;
    let wi = L.words.findIndex(w => t < w.e); if (wi < 0) wi = L.words.length - 1;
    const ch = L.chunks.find(c => wi >= c[0] && wi <= c[1]); const ws = L.words.slice(ch[0], ch[1] + 1);
    const size = 66, fB = `800 ${size}px ${FONT}`, fR = `600 ${size}px ${FONT}`;
    const rows = wrapWords(ws, 900, fB); let y = EP.subY || 560;
    for (const row of rows) {
      let tot = 0; row.forEach(w => { ctx.font = (w === L.words[wi] ? fB : fR); tot += ctx.measureText(w.w + ' ').width; });
      let x = W / 2 - tot / 2;
      for (const w of row) {
        const act = w === L.words[wi]; ctx.font = act ? fB : fR; ctx.textBaseline = 'middle';
        ctx.lineWidth = 10; ctx.strokeStyle = 'rgba(0,0,0,.75)'; ctx.lineJoin = 'round'; ctx.strokeText(w.w, x, y);
        ctx.fillStyle = act ? (w.k ? EP.accent : '#fff') : (w.k ? EP.accent : 'rgba(255,255,255,.88)'); ctx.fillText(w.w, x, y);
        x += ctx.measureText(w.w + ' ').width;
      }
      y += size * 1.2;
    }
  }
  function badge() {
    ctx.font = `800 34px ${FONT}`; const a = EP.series.toUpperCase(), b = '  PARTE ' + EP.part;
    const wa = ctx.measureText(a).width; ctx.font = `600 34px ${FONT}`; const wb = ctx.measureText(b).width;
    const x = 56, y = H - 250; ctx.fillStyle = 'rgba(0,0,0,.55)'; rrect(x - 18, y - 34, wa + wb + 36, 68, 14); ctx.fill();
    ctx.fillStyle = EP.accent; ctx.fillRect(x - 18, y - 34, 8, 68);
    ctx.textBaseline = 'middle'; ctx.fillStyle = '#fff'; ctx.font = `800 34px ${FONT}`; ctx.fillText(a, x, y);
    ctx.font = `600 34px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.fillText(b, x + wa, y);
  }
  function hook(t) {
    const hk = EP.hook; if (t < hk.s || t > hk.e) return; const k = Math.min(1, (t - hk.s) / .25), out_ = Math.min(1, (hk.e - t) / .2);
    ctx.globalAlpha = Math.min(k, out_); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = `900 92px ${FONT}`; ctx.lineWidth = 14; ctx.strokeStyle = '#000'; ctx.strokeText('IMAGINA QUE…', W / 2, 760); ctx.fillStyle = '#fff'; ctx.fillText('IMAGINA QUE…', W / 2, 760);
    const words = hk.text.split(' '); ctx.font = `800 70px ${FONT}`; const rows = wrapWords(words.map(w => ({ w })), 920, ctx.font);
    rows.forEach((r, i) => { const s = r.map(x => x.w).join(' '); ctx.strokeText(s, W / 2, 880 + i * 84); ctx.fillStyle = i === rows.length - 1 ? EP.accent : '#fff'; ctx.fillText(s, W / 2, 880 + i * 84); });
    ctx.textAlign = 'left'; ctx.globalAlpha = 1;
  }
  function voteCard(t) {
    const v = EP.vote; if (t < v.s) return; const k = ease(Math.min(1, (t - v.s) / .4));
    const cw = 860, chh = 760, x = W / 2 - cw / 2, y = 700 + (1 - k) * 200; ctx.globalAlpha = k;
    ctx.fillStyle = 'rgba(8,12,20,.86)'; rrect(x, y, cw, chh, 40); ctx.fill(); ctx.lineWidth = 8; ctx.strokeStyle = '#fff'; ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#fff'; ctx.font = `900 62px ${FONT}`; ctx.fillText('¿QUÉ HARÍAS TÚ?', W / 2, y + 90);
    const opt = (L, txt, col, yy, tt) => {
      if (t < tt) return; const kk = ease(Math.min(1, (t - tt) / .3)); ctx.globalAlpha = k * kk;
      ctx.fillStyle = 'rgba(255,255,255,.07)'; rrect(x + 40, yy, cw - 80, 230, 28); ctx.fill();
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x + 140, yy + 115, 70, 0, 7); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.font = `900 84px ${FONT}`; ctx.fillText(L, x + 140, yy + 118);
      ctx.textAlign = 'left'; ctx.font = `800 54px ${FONT}`; const rows = wrapWords(txt.split(' ').map(w => ({ w })), 560, ctx.font);
      rows.forEach((r, i) => ctx.fillText(r.map(z => z.w).join(' '), x + 240, yy + 115 + (i - (rows.length - 1) / 2) * 60)); ctx.textAlign = 'center';
    };
    opt('A', v.a, '#f28c28', y + 170, v.ta); opt('B', v.b, '#1fa7a0', y + 430, v.tb);
    ctx.globalAlpha = k; if (t > v.tc) { ctx.font = `700 44px ${FONT}`; ctx.fillStyle = '#fff'; ctx.fillText('Comenta A o B 👇', W / 2, y + chh + 70);
      ctx.font = `600 34px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,.75)'; ctx.fillText('La opción más votada abre la parte ' + (EP.part + 1), W / 2, y + chh + 125); }
    ctx.textAlign = 'left'; ctx.globalAlpha = 1;
  }
  // tarjetas 2D dentro de un plano (hoja de normas, móvil, rótulos)
  function card(c, lt, t) {
    if (!c) return; const D = (typeof CARDS !== 'undefined') && CARDS[c.type]; if (D) D(ctx, c, lt, t, { W, H, FONT, rrect, led, wrapWords, ease });
  }

  // ---------- render ----------
  function frame(t) {
    const i = shotAt(t), S = shots[i], nt = i < shots.length - 1 ? shots[i + 1].t : TOTAL, dur = nt - S.t, lt = t - S.t;
    const k = S.ease === 'lin' ? Math.min(1, lt / dur) : ease(Math.min(1, lt / dur));
    const c0 = S.cam, c1 = S.cam2 || S.cam;
    const cam = [0, 1, 2].map(j => lerp(c0[j], c1[j], k)), tgt = [3, 4, 5].map(j => lerp(c0[j], c1[j], k));
    const shk = (S.shake || 0); if (shk) { cam[0] += Math.sin(t * 37) * shk * .02; cam[1] += Math.sin(t * 41 + 1) * shk * .02; tgt[1] += Math.sin(t * 29) * shk * .03; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo); gl.viewport(0, 0, rw, rh); gl.useProgram(PS);
    gl.uniform2f(U(PS, 'uRes'), rw, rh); gl.uniform1f(U(PS, 'uT'), t); gl.uniform1f(U(PS, 'uLT'), lt); gl.uniform1f(U(PS, 'uDur'), dur);
    gl.uniform1i(U(PS, 'uScene'), S.scene); gl.uniform3fv(U(PS, 'uCam'), cam); gl.uniform3fv(U(PS, 'uTgt'), tgt);
    gl.uniform1f(U(PS, 'uFov'), S.fov || 1.6); gl.uniform1f(U(PS, 'uRoll'), (S.roll || 0) + (S.rollT || 0) * Math.sin(t * 1.3));
    const pv = (a) => { const r = (a || [0, 0, 0, 0]).slice(); while (r.length < 4) r.push(0); return r; };
    let p0 = pv(S.p0), p1 = pv(S.p1), p2 = pv(S.p2);
    if (S.p0b) { const b = pv(S.p0b); p0 = p0.map((x, j) => lerp(x, b[j], k)); }
    if (S.p1b) { const b = pv(S.p1b); p1 = p1.map((x, j) => lerp(x, b[j], k)); }
    if (S.p2b) { const b = pv(S.p2b); const kk = S.p2lin ? Math.min(1, lt / dur) : k; p2 = p2.map((x, j) => lerp(x, b[j], kk)); }
    gl.uniform4fv(U(PS, 'uP0'), p0); gl.uniform4fv(U(PS, 'uP1'), p1); gl.uniform4fv(U(PS, 'uP2'), p2);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, rw, rh); gl.useProgram(PP);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(U(PP, 'tx'), 0);
    let dark = 0; for (const b of EP.fx) { if (b.type === 'dark' && t >= b.t && t < b.t + b.d) dark = Math.max(dark, b.v ?? 1); }
    let flash = 0; for (const b of EP.fx) if (b.type === 'flash' && t >= b.t && t < b.t + .25) flash = Math.max(flash, (1 - (t - b.t) / .25) * (b.v ?? .6));
    const cut = Math.max(0, 1 - lt / .12) * (S.co ? .5 : .0); flash = Math.max(flash, cut);
    dark = Math.max(dark, S.fadeIn ? Math.max(0, 1 - lt / S.fadeIn) : 0);
    gl.uniform1f(U(PP, 'uT'), t); gl.uniform1f(U(PP, 'uDark'), dark); gl.uniform1f(U(PP, 'uFlash'), flash);
    gl.uniform1f(U(PP, 'uCA'), S.ca ?? .006); gl.uniform1f(U(PP, 'uGlitch'), S.glitch || 0); gl.uniform2f(U(PP, 'uRes'), rw, rh);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    ctx.imageSmoothingEnabled = true; ctx.drawImage(gl3, 0, 0, W, H);
    card(S.card, lt, t);
    if (S.led) { const L = S.led; led(L.text, L.x || W / 2, L.y || 1180, L.cell || 14, L.col || '#ffb21a', L.panel); }
    if (S.stamp) { ctx.font = `700 36px ${FONT}`; ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.textBaseline = 'top'; ctx.fillText(S.stamp, 60, 120); }
    hook(t); if (t < EP.vote.s) subtitle(t); voteCard(t); if (t > EP.hook.e) badge();
  }

  // ---------- reproducción y grabación ----------
  let playing = false, t0 = 0, manualT = 0;
  const now = () => playing ? audio.currentTime : manualT;
  let lastT = -1, shown = false;
  function loop() { const t = now(); if (!playing && t === lastT) { requestAnimationFrame(loop); return; } lastT = t; frame(Math.min(t, TOTAL - .001)); if (!shown) { shown = true; say(''); } document.getElementById('tc').textContent = t.toFixed(1) + ' / ' + TOTAL.toFixed(1) + ' s';
    if (playing && (audio.ended || t >= TOTAL)) stop(); requestAnimationFrame(loop); }
  let rec = null, chunks = [];
  function stop() { playing = false; audio.pause(); if (rec) { rec.stop(); } document.body.classList.remove('rec'); }
  function play(fromStart) { if (fromStart) audio.currentTime = 0; audio.play(); playing = true; }
  let actx, dest;
  function record() {
    if (!actx) { actx = new AudioContext(); const src = actx.createMediaElementSource(audio); dest = actx.createMediaStreamDestination(); src.connect(dest); src.connect(actx.destination); }
    const vs = out.captureStream(30); const st = new MediaStream([...vs.getVideoTracks(), ...dest.stream.getAudioTracks()]);
    const types = ['video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm'];
    const mt = types.find(x => MediaRecorder.isTypeSupported(x)); chunks = [];
    rec = new MediaRecorder(st, { mimeType: mt, videoBitsPerSecond: 16e6 });
    rec.ondataavailable = e => chunks.push(e.data);
    rec.onstop = () => { const b = new Blob(chunks, { type: mt }); const a = document.createElement('a'); a.href = URL.createObjectURL(b);
      a.download = EP.file + (mt.includes('mp4') ? '.mp4' : '.webm'); a.click(); rec = null; };
    document.body.classList.add('rec'); rec.start(); play(true);
  }
  // ---------- render offline a mp4 con la gráfica del equipo (WebCodecs) ----------
  async function renderMp4() {
    if (!('VideoEncoder' in window)) { say('Este navegador no puede crear mp4. Usa Chrome o Edge actualizados.'); return; }
    stop(); const LIM = Math.min(TOTAL, +(new URLSearchParams(location.search).get('maxs') || TOTAL)); const F = 30, N = Math.floor(LIM * F), oldRes = RES; setRes(Math.max(RES, 0.75));
    document.body.classList.add('rec'); say('Preparando audio…');
    try {
      const ab = await (await fetch(audio.src)).arrayBuffer();
      const abuf = await new OfflineAudioContext(1, 1, 48000).decodeAudioData(ab);
      const vcs = ['avc1.640028', 'avc1.4d0028', 'avc1.42e028'];
      let vcodec = null, mvc = 'avc';
      for (const c of vcs) { const r = await VideoEncoder.isConfigSupported({ codec: c, width: W, height: H, bitrate: 12e6, framerate: F }); if (r.supported) { vcodec = c; break; } }
      if (!vcodec) { vcodec = 'vp09.00.40.08'; mvc = 'vp9'; }
      let acodec = 'mp4a.40.2', mac = 'aac';
      const ar = await AudioEncoder.isConfigSupported({ codec: acodec, sampleRate: 48000, numberOfChannels: 1, bitrate: 160000 });
      if (!ar.supported) { acodec = 'opus'; mac = 'opus'; }
      const muxer = new Mp4Muxer.Muxer({ target: new Mp4Muxer.ArrayBufferTarget(), video: { codec: mvc, width: W, height: H },
        audio: { codec: mac, numberOfChannels: 1, sampleRate: 48000 }, fastStart: 'in-memory' });
      let err = null;
      const venc = new VideoEncoder({ output: (c, m) => muxer.addVideoChunk(c, m), error: e => err = e });
      venc.configure({ codec: vcodec, width: W, height: H, bitrate: 12e6, framerate: F });
      const aenc = new AudioEncoder({ output: (c, m) => muxer.addAudioChunk(c, m), error: e => err = e });
      aenc.configure({ codec: acodec, sampleRate: 48000, numberOfChannels: 1, bitrate: 160000 });
      const pcm = abuf.getChannelData(0), AN = Math.min(pcm.length, Math.floor(LIM * 48000));
      for (let i = 0; i < AN; i += 4800) { const n = Math.min(4800, AN - i);
        aenc.encode(new AudioData({ format: 'f32-planar', sampleRate: 48000, numberOfFrames: n, numberOfChannels: 1, timestamp: Math.round(i / 48 * 1000), data: pcm.slice(i, i + n) })); }
      const t0 = performance.now();
      for (let i = 0; i < N; i++) {
        if (err) throw err;
        frame(i / F);
        const vf = new VideoFrame(out, { timestamp: Math.round(i * 1e6 / F), duration: Math.round(1e6 / F) });
        venc.encode(vf, { keyFrame: i % 60 === 0 }); vf.close();
        while (venc.encodeQueueSize > 4) await new Promise(r => setTimeout(r, 2));
        if (i % 5 === 0) { const el = (performance.now() - t0) / 1000, left = el / (i + 1) * (N - i - 1);
          say(`Renderizando con tu gráfica… ${Math.round(i / N * 100)} %  ·  quedan ${Math.ceil(left / 60)} min`); await new Promise(r => setTimeout(r, 0)); }
      }
      await venc.flush(); await aenc.flush(); muxer.finalize();
      const blob = new Blob([muxer.target.buffer], { type: 'video/mp4' });
      window.__mp4 = blob; const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = EP.file + '.mp4'; document.body.appendChild(a); a.click();
      say(`Listo: ${EP.file}.mp4 (${(blob.size / 1e6).toFixed(1)} MB). Si no se ha descargado, pulsa otra vez.`);
    } catch (e) { console.error(e); say('Error al renderizar: ' + (e.message || e)); }
    setRes(oldRes); document.body.classList.remove('rec');
  }
  window.SERIE = { frame, setRes, TOTAL, renderMp4, seek: t => { manualT = t; audio.currentTime = t; } };
  document.getElementById('bplay').onclick = () => playing ? stop() : play(audio.currentTime >= TOTAL - .1);
  document.getElementById('brec').onclick = record;
  document.getElementById('bmp4').onclick = renderMp4;
  document.getElementById('bres').onchange = e => { setRes(parseFloat(e.target.value)); lastT = -1; };
  document.getElementById('bres').value = String(RES);
  if (new URLSearchParams(location.search).has('noloop')) say('');
  document.getElementById('bar').oninput = e => { const t = e.target.value / 1000 * TOTAL; manualT = t; audio.currentTime = t; };
  setInterval(() => { if (playing) document.getElementById('bar').value = audio.currentTime / TOTAL * 1000; }, 250);
  document.fonts.ready.then(() => { if (!new URLSearchParams(location.search).has('noloop')) requestAnimationFrame(loop); });
})();
