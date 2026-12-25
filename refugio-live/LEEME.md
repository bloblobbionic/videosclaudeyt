# Refugio 24 · directo interactivo para TikTok

El chat escribe «quiero entrar porque…», una voz lo lee y el portero decide: entra, a currar, fuera o mordido.
Todo corre en tu PC: sin IA de pago, sin ElevenLabs y sin claves.

## Probarlo (sin TikTok)
1. Extrae el ZIP entero (clic derecho → *Extraer todo*) en una carpeta de ruta corta, como `C:\refugio`.
2. Abre `instalar.bat` y espera a **TODO LISTO** (una vez; descarga unos 230 MB). No necesitas instalar Python: trae el suyo en la carpeta.
3. Abre `demo.bat`: sale la escena con chat inventado y el panel de control.

Si algo falla, el instalador abre `instalar-registro.txt` con el motivo.

## Directo real
1. **TikTok LIVE Studio:** abre `iniciar-con-ventana.bat`. La primera vez te pregunta tu usuario de TikTok y lo guarda en `config.json`.
   - Imagen: escena vertical, *Añadir fuente → Captura de ventana → Refugio 24*, sin cursor. Recorta la barra de título (Alt + arrastrar el borde) y ajusta a pantalla. No minimices la ventana.
   - Sonido: la captura de ventana no lo lleva. En el mezclador añade el audio de la aplicación Microsoft Edge, o el audio del escritorio, pero no los dos.
   - La fuente *Link* con `http://127.0.0.1:8024/` puede no admitirse: hay versiones que rechazan direcciones locales.
2. **OBS:** abre `iniciar.bat` y añade una fuente *Navegador* con `http://127.0.0.1:8024/`, 1080 × 1920, 30 fps y «Controlar audio mediante OBS».
3. Empieza el directo. El programa se conecta solo y reintenta si se corta. Quédate delante: TikTok puede retirar los regalos a directos automáticos sin participación del creador.
4. Ten abierto el panel (`/panel.html`): pausar, expulsar, probar regalos y avisos, y *Cortar ya* solo para emergencias.

Los seguidores y los compartidos salen en pequeño abajo a la izquierda, sin sonido y al momento. Los regalos de menos de 100 monedas salen igual, pero el portero los dice con una frase corta al acabar la conversación. Los demás avisos (regalos grandes, likes, jefe, horda, comida, récord) nunca cortan una conversación: salen al terminar el turno. Sus frases están en `frases.json`, apartado `avisos`.

Abre la escena una sola vez: en dos sitios a la vez, el sonido sale doble.

Nadie puede estar dos veces en la cola. Quien ha sido rechazado puede volver a escribir al instante; quien ha entrado espera 60 segundos (`espera_repetir_seg` en `config.json`).

## Regalos (`config.json`, en monedas)
| Monedas | Efecto |
|---|---|
| 1 | Avanza un puesto por moneda |
| 30 | Entra en el top 10 de la cola, y se queda en él mientras quepa |
| 100 | Es el VIP: animación con corona y pasa el primero (detrás de quien ya pagó) |
| 200 | Caja de suministros (comida y defensa para todos) y además pasa el primero |
| 300 | Jefe 3 turnos: decide escribiendo SÍ, NO o CURRA |
| 1000 | Galaxia: horda gigante que arrasa el refugio y vuelve al día 1. Tiene que ser un solo regalo de 1000 o más; varios que sumen 1000 no cuentan |

El dibujo y el nombre del regalo se leen de la lista oficial de TikTok al arrancar y valen justo ese precio. Para elegir otro, añade a `config.json` por ejemplo `"rotulos": { "suministros": "Medalla de oro" }`.

Los regalos de 99, 199 y 299 cuentan como 100, 200 y 300.

El portero pregunta al jefe en cada turno y espera hasta 25 segundos (`espera_jefe_seg` en `config.json`) a que escriba SÍ, NO o CURRA en el chat. Cada decisión suya gasta un turno. Si hay varios jefes, van por orden. Si uno deja pasar dos turnos sin contestar, decide el portero y no se le gastan turnos hasta que vuelva a escribir.

**Menú de regalos de TikTok:** en LIVE Studio, *Herramientas → Favorito del público* pone en pantalla los regalos que se pueden tocar. Al usarlo, pulsa en el panel *Precios: cambiar a los de TikTok*: el juego quita los suyos y deja vacío su hueco, justo debajo de «quiero entrar porque…».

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

Si abres el programa cuando ya estaba abierto (por ejemplo la demo), la copia nueva cierra la anterior y aprovecha la ventana del juego. Si otro programa usa el puerto 8024, coge el siguiente libre.
