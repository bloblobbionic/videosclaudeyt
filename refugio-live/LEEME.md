# Refugio 24 · directo interactivo para TikTok

El chat escribe «quiero entrar porque…», una voz lo lee y el portero decide: entra, a currar, fuera o mordido.
Todo corre en tu PC: sin IA de pago, sin ElevenLabs y sin claves.

## Probarlo (sin TikTok)
1. Extrae el ZIP entero (clic derecho → *Extraer todo*) en una carpeta de ruta corta, como `C:\refugio`.
2. Abre `instalar.bat` y espera a **TODO LISTO** (una vez; descarga unos 230 MB). No necesitas instalar Python: trae el suyo en la carpeta.
3. Abre `demo.bat`: sale la escena con chat inventado y el panel de control.

Si algo falla, el instalador abre `instalar-registro.txt` con el motivo.

## Directo real
1. En `config.json` cambia `@TU_CUENTA` por tu usuario.
2. Abre `iniciar.bat` y empieza el directo en TikTok. El programa se conecta solo y reintenta si se corta.
3. Mete la escena en el programa de emisión, lienzo vertical 1080 × 1920:
   - **OBS (lo más eficiente):** fuente *Navegador*, URL `http://127.0.0.1:8024/`, 1080 × 1920, 30 fps, «Controlar audio mediante OBS». Necesitas clave de emisión.
   - **TikTok LIVE Studio:** si no tiene fuente de navegador, usa `iniciar-con-ventana.bat` y captura esa ventana. No la minimices.
4. Ten abierto el panel (`/panel.html`): pausar, expulsar, probar regalos y avisos, y *Cortar ya* solo para emergencias.

Los avisos (regalos, seguidores, compartidos, likes, jefe, horda, comida, récord) nunca cortan una conversación: salen al terminar el turno. Sus frases están en `frases.json`, apartado `avisos`.

Abre la escena una sola vez: en dos sitios a la vez, el sonido sale doble.

## Regalos (`config.json`, en monedas)
| Monedas | Efecto |
|---|---|
| 1 | Avanza un puesto por moneda |
| 10 | Pasa el primero (detrás de quien ya pagó) |
| 99 | Caja de suministros: comida y defensa para todos |
| 199 | Jefe 3 turnos: decide escribiendo SÍ, NO o CURRA |

Los regalos compran sitio y mando, **nunca que el portero te diga que sí por azar**: así no se parece a una apuesta.
Quien regala sin estar en la cola guarda el adelanto para cuando escriba.

## Cambiar cosas
- `frases.json`: lo que dice el portero. `{q}` repite el motivo; `frase|oficio|comida` fija el puesto.
- `filtro.txt`: palabras bloqueadas. Revísalo y amplíalo.
- `python\tools\python probar.py`: comprueba que todo cuadra después de tocar algo.
- Volumen de la música: `http://127.0.0.1:8024/?musica=0.1`
- `arte/`: escena 3D original. `node arte/render.js <three> <capas>` y `python arte/empaquetar.py <capas> web/arte`.

## Ten en cuenta
- La lectura del chat usa [TikTokLive](https://github.com/isaackogan/TikTokLive), no oficial: gratis, con límite de conexiones por hora, y puede fallar si TikTok cambia algo. No pide tu contraseña; no se la des a nadie.
- Las voces son sintéticas: activa la etiqueta de contenido generado con IA si TikTok te la ofrece.
- Quédate delante del directo. TikTok puede limitar los que considere desatendidos o de baja calidad.

Créditos: voces [Piper](https://huggingface.co/rhasspy/piper-voices) *davefx* (CC0) y *sharvard* (CC BY 3.0, Universidad de Edimburgo); letras Lilita One y Nunito (OFL); música y arte propios.
