// Sonidos. La voz dice el nombre del equipo en cada golpe: es lo que más engancha del formato
const B = {}, N = ['chica0', 'chica1', 'chica2', 'chico0', 'chico1', 'chico2', 'golpe', 'soplo', 'super', 'mega', 'ultra', 'gana_chica', 'gana_chico', 'musica'];
export class Sonido {
  constructor(datos) { this.datos = datos; this.c = new AudioContext(); const k = this.c.createDynamicsCompressor(); k.threshold.value = -12; k.ratio.value = 5; k.attack.value = .002; k.release.value = .12; k.connect(this.c.destination); this.sal = this.c.createGain(); this.sal.connect(k); this.mus = this.c.createGain(); this.mus.gain.value = 0; this.mus.connect(k); this.t = {}; this.i = [0, 0]; this.vol = 1; this.volm = .16; }
  async carga() { await Promise.all(N.map(async n => { try { B[n] = await this.c.decodeAudioData(this.datos ? Uint8Array.from(atob(this.datos[n]), c => c.charCodeAt(0)).buffer : await (await fetch(`son/${n}.mp3`)).arrayBuffer()); } catch (e) { console.warn('sonido', n, e); } })); this.musica(); }
  get va() { return this.c.state === 'running'; }
  ajusta(vol, mus) { this.vol = vol; this.volm = mus * .32; this.sal.gain.setTargetAtTime(vol, this.c.currentTime, .05); this.mus.gain.setTargetAtTime(this.volm * vol, this.c.currentTime, .2); }
  pon(n, g = 1, r = 1, pan = 0, hueco = .03) {
    const t = this.c.currentTime; if (!this.va || !B[n] || t - (this.t[n] || 0) < hueco) return; this.t[n] = t; const s = this.c.createBufferSource(), v = this.c.createGain(), p = this.c.createStereoPanner(); s.buffer = B[n]; s.playbackRate.value = r; v.gain.value = g; p.pan.value = pan; s.connect(v).connect(p).connect(this.sal); s.start(); return s;
  }
  golpe(e, fuerza = 0) { const n = e ? 'chico' : 'chica', k = this.i[e] = (this.i[e] + 1 + (Math.random() < .3)) % 3; this.pon(n + k, .8, 1 + fuerza * .05 + Math.random() * .03, e ? .25 : -.25, .05); this.pon('golpe', .35 + .2 * fuerza, .94 + Math.random() * .12, e ? .2 : -.2, .05); }
  musica() { if (!B.musica) return; const s = this.c.createBufferSource(); s.buffer = B.musica; s.loop = true; s.loopStart = .026; s.loopEnd = Math.min(B.musica.duration, .026 + 16 * 4 * 60 / 126); s.connect(this.mus); s.start(); this.ajusta(this.vol, this.volm / .32); }
}
