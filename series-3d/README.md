# Series 3D por código (TikTok, voto A/B)

Cada episodio es un HTML autónomo: un shader WebGL2 calcula cada píxel (raymarching de escenas low poly),
y encima van subtítulos palabra a palabra, marcador LED, tarjeta de voto y botón **Grabar vídeo**.

## Producir un episodio
1. `lines.json`: `[id, texto para la voz (con [screams]/[whispers]), subtítulo]`. `c0` = grito del arranque; `v1`/`v2` = voto.
2. `python3 motor/voces.py <ep> '{"l4":"mujer"}'` → voces ElevenLabs con tiempos (clave inyectada por el proxy).
3. `escena.glsl`: `map()`, `albedo()`, `light()`, `sky()`, `fogp()`, `reflectivity()`; personajes con `fig()` de `motor/common.glsl`.
4. `ep.py`: planos (`at` = "@seg", "l5", "l5:palabra", "l5+0.4"), cámaras, parámetros `p0/p1/p2`, efectos, voto.
5. `python3 motor/build.py <ep>` → `<ep>/<file>.html` + `pista.mp3`.
6. Revisar: `node motor/shots.js <html> cap/x 1 2 3` y `python3 motor/sheet.py hoja.jpg cap/x_*.jpg`.

Calidad del render en la propia página (Rápida/Normal/Alta/Máxima) o `?res=0.75`.
