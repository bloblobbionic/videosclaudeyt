# Refugio 24 · directo interactivo para TikTok

**Todos los comentarios van a la cola**, digan lo que digan, menos los de tu propia cuenta. Los que llevan enlaces, teléfonos o palabrotas también entran, pero en pantalla sale «¡Piii!» y no se leen. Solo se quedan fuera los de alguien que habla de hacerse daño y los de quien tú hayas expulsado. Cada persona ocupa un solo sitio: si escribe otra vez mientras espera, conserva el puesto y se lee lo último que ha dicho (un «hola» no pisa un «quiero entrar porque…»). Lo que comenta el jefe también cuenta, salvo sus SÍ, NO y CURRA, que son órdenes. Una voz lo lee y el portero decide: entra, a currar, fuera o mordido.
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
4. Ten abierto el panel (`/panel.html`): arriba dice si TikTok, los comentarios, la escena, el sonido y el juego van bien (verde), regular (naranja) o mal (rojo), con el botón que lo arregla al lado.

Los seguidores y los compartidos salen en pequeño abajo a la izquierda, sin sonido y al momento. Los regalos de menos de 100 monedas salen igual, pero el portero los dice con una frase corta al acabar la conversación. Los demás avisos (regalos grandes, likes, jefe, horda, comida, récord) nunca cortan una conversación: salen al terminar el turno. Sus frases están en `frases.json`, apartado `avisos`.

**«¿En qué puesto voy?»** Debajo del cuadro COLA hay un texto pequeño que invita a preguntarlo; se quita cuando la cola está vacía o cuando sale una respuesta. Si alguien lo pregunta en el chat (o «cuánto me falta», «cuándo me toca», «cuántos hay delante», «mi puesto»…), sale unos segundos debajo del cuadro COLA: su @, su puesto y cuántos tiene delante. No lleva voz ni para el juego, y conserva lo que ya había dicho. Si aún no estaba en la cola, se le pone. Si preguntan muchos a la vez, salen de tres en tres y duran menos. En el búnker y en el barco sale en el aviso pequeño de abajo.

**La cámara esquiva los textos.** En cada plano mira dónde están los carteles (la ficha, el bocadillo, la cola, los avisos, la barra de likes…) y dónde están las caras, y se corre lo justo para que ninguna cara quede tapada. Solo no lo hace dentro de las habitaciones y en la horda gigante, que tienen su propio plano.

El portero no da las gracias por los likes ni por seguir: un seguidor nuevo, o quien llega a 100, 500, 1000, 2000… likes, solo sale en el aviso pequeño, sin voz.

Abre la escena una sola vez: en dos sitios a la vez, el sonido sale doble.

**Cómo piensa el portero** (todo en tu PC, sin inteligencia artificial de pago):
- Entiende unos 110 temas y repite tu palabra: «llevo jamón», «soy bombero», «vengo de Murcia»… Distingue ofrecer de pedir: no es lo mismo «llevo pizza» que «quiero pizza».
- Decide según lo que falta: con la muralla baja o la horda cerca, quien sabe defender entra casi siempre; con la despensa llena, un cocinero lo tiene más difícil.
- Se acuerda de lo que cada uno le contó antes (hasta que cierras el programa) y relaciona a uno con el anterior.
- No bromea ni rechaza a nadie por su país, su cuerpo, una discapacidad o una pérdida.
- Los temas están en `frases.json`, apartado `categorias`: `si` es lo que tiene que decir la persona, `p` lo probable que es entrar, currar o fuera, y `{x}` la palabra que ha usado. Mandan los de arriba.

**En pantalla:** arriba, comida, muralla y cuántos turnos faltan para la horda; a la izquierda, la cola con nombre y puesto (de cuatro en cuatro, los doce primeros).

Nadie puede estar dos veces en la cola. En cuanto el portero contesta, esa persona, haya entrado o no, puede volver a escribir al instante.

## Tres juegos: refugio zombi, búnker nuclear y barco pirata
Arriba del panel están los tres botones: **🧟 Refugio zombi**, **☢️ Búnker nuclear** y **🏴‍☠️ Barco pirata**. Puedes cambiar en pleno directo: espera a que acabe el turno y la escena se vuelve a cargar sola en la misma ventana (LIVE Studio no pierde la captura; el cambio tarda unos segundos). El programa recuerda el último que usaste.

Las reglas, los precios, el jefe, el modo exprés, los sucesos y las voces son los mismos. **La cola, los pases, los jefes y los likes siguen** al cambiar; el día, la gente, la comida y la defensa de cada juego se guardan aparte, y al volver están como los dejaste.

**El barco pirata suelto:** `python separado/empaqueta.py Barco-Pirata-24.zip` hace una instalación aparte, con su carpeta, su ventana («Barco Pirata 24»), su puerto (8064) y solo ese juego. Su instalador aprovecha las voces y el cerebro del Refugio 24 que ya haya en el PC sin cambiar nada en esa carpeta. Lo que la distingue está en su `config.json`: `nombre`, `juegos`, `tema` y `puerto`.

En el búnker manda un sargento con traje amarillo y contador de radiación. En el barco, un capitán con parche, un loro que se mete en todo y una brújula que huele maldiciones; ahí la gente escribe **qué sabe hacer a bordo** (vale cualquier otra cosa, como siempre). En los dos, cada persona es un muñeco 3D distinto según su @ (siempre el mismo para la misma persona). Cambia esto:
| Refugio zombi | Búnker nuclear | Barco pirata |
|---|---|---|
| Mensaje en un cartel | Ficha con foto y sello: APTO, ¡A CURRAR!, RECHAZADO o MUTANTE | Cartel de SE BUSCA con sello: ¡A BORDO!, ¡A FREGAR!, ¡AL AGUA! o ¡MALDITO! |
| Cola en la calle | Cola en el túnel | Cola remando en botes, cada uno con su @ |
| Horda | Tormenta radiactiva, con mutantes en el túnel | Abordaje: un barco fantasma lleno de esqueletos |
| Mordidos | Mutantes: el contador se dispara y se transforman | Malditos: se convierten en esqueleto |
| Corgi: horda gigante | Bomba atómica: arrasa la cola | El Krakorgi, medio corgi y medio kraken: arrasa los botes |
| Galaxia: el ejército | El ejército | La flota de oro |
| Defensa | Puerta | Casco |

Precios: en el zombi están siempre a la vista; en los otros dos se turnan con el contador de dentro y fuera, 12 segundos de cada 34.

Quien se queda fuera del búnker se va de nueve maneras: andando, trampilla, guante, muelle, tubo de aire, cucaracha gigante, globos, OVNI o gancho. Del barco, de diez: tablón, tiburón, cañón, patada, ola, pulpo, gaviotas, barril, ballena o red de pescar. Las frases propias están en `frases-nuclear.json` y `frases-pirata.json` (lo que no esté ahí sale de `frases.json`, con las palabras cambiadas).

El búnker y el barco dibujan en 3D de verdad: necesitan la tarjeta gráfica (cualquiera de los últimos ocho años vale). Si va justa, baja la calidad sola.

## Regalos (`config.json`, en monedas)
| Monedas | Efecto |
|---|---|
| 1 | Avanza un puesto por moneda |
| 10 | Rosa grande: avanza 20 puestos de golpe (dos Rosas grandes, 40). Con menos de 100 monedas no se pasa del puesto 4 (`tope`): los tres primeros son para el VIP o para quien llega esperando |
| 100 | Es el VIP: animación con corona y pasa el primero (detrás de quien ya pagó) |
| 200 | Jefe 5 turnos: su personaje sube a la garita con su nombre y decide escribiendo SÍ, NO o CURRA |
| 300 | Corgi: una horda gigante de zombis arrasa la cola. No queda nadie, tampoco quien había pagado por adelantar, y todos pueden volver a escribir al instante. Los pases sin usar, los jefes y el día siguen. Tiene que ser un solo regalo de 299 o más; varios sumados cuentan como mandato de jefe |
| 1000 | Galaxia: llega el ejército, salva a los supervivientes, se gana la partida y empieza otra en el día 1 (la cola, los jefes y el récord siguen). Tiene que ser un solo regalo de 1000 o más; varios que sumen 1000 no cuentan |

El dibujo y el nombre del regalo se leen de la lista oficial de TikTok al arrancar y valen justo ese precio. Para elegir otro, añade a `config.json` por ejemplo `"rotulos": { "jefe": "Medalla de oro" }`.

Los regalos de 99, 199 y 299 cuentan como 100, 200 y 300.

Mientras hay jefe, el portero le pregunta **en todos los turnos**, también cuando la persona ha pagado, y le da 15 segundos enteros desde que acaba la pregunta (`espera_jefe_seg` en `config.json`) para que escriba SÍ, NO o CURRA en el chat; a mitad le mete prisa. Solo si se acaba el tiempo decide el portero. Cada persona atendida gasta un turno, conteste o no. Lo que el jefe escribe justo al salir una persona nueva no cuenta: era para la anterior, porque TikTok va con retraso. Si hay varios jefes, van por orden.

Al acabar sus turnos, el jefe **se queda de ayudante** al lado del portero, con su nombre y sin decidir nada. Sigue ahí aunque mande otro jefe, y lo releva el siguiente que acabe. En otro directo se empieza sin ayudante. Se quita con *Quitar al ayudante*.

**Menú de regalos de TikTok:** en LIVE Studio, *Herramientas → Favorito del público* pone en pantalla los regalos que se pueden tocar. Al usarlo, pulsa en el panel *Precios: cambiar a los de TikTok*: el juego quita los suyos y deja vacío su hueco, justo debajo del título.

**Quien ha regalado algo, aunque sea una Rosa, entra seguro** en su siguiente turno: o pasa o entra a currar, nunca fuera ni mordido. Vale también si regala mientras está hablando. Si hay jefe, elige si pasa o va a currar; si dice NO, el portero le explica que ha pagado y le da otra vez su tiempo. Cada entrada segura se usa una vez: para la siguiente hace falta otro regalo. Si la horda del Corgi le echa de la cola, la conserva.

Al lado del mensaje sale un contador con los puestos que esa persona ha adelantado con regalos (si no ha adelantado ninguno, no sale).
Quien regala sin estar en la cola guarda el adelanto para cuando escriba.

## Escenas
- **Quien se queda fuera** se va de 10 maneras que se van turnando: catapulta, trampilla, bota gigante, guante con muelle, OVNI, perro, globos, bola de pinchos, nube de lluvia y zombis. Los mordidos, además, en jaula o andando con los suyos.
- **Quien entra** sale dentro del refugio, en el comedor, el dormitorio o la fiesta, con otras personas que han entrado antes y su @. **Quien va a currar** sale trabajando: cocina, muralla, huerto o letrinas.
- En modo exprés solo salen las tres salidas más rápidas, y el interior únicamente para quien ha regalado algo.
- **La hora** sigue a la horda: amanece al pasar la noche, luego es de día, atardece y se hace de noche justo antes de que lleguen los zombis.
- **El tiempo** cambia cada día, sin repetirse: despejado, lluvia, niebla o nieve. El portero lo comenta.
- **Sucesos sorpresa**, uno cada 3 minutos más o menos (cada 6 en modo exprés), siempre entre turnos y de unos 6 segundos: se escapa la gallina (la persigue alguien que ha entrado, con su @), un paquete en paracaídas, el vendedor zombi, el zombi bailarín y, cuando oscurece, un apagón. Algunos dan un poco de comida o defensa. En el panel puedes lanzarlos, cambiar el tiempo o quitar los sucesos. Para otra frecuencia, añade `"sorpresas_cada_min": 5` en `config.json`; las frases están en `frases.json`, en `sorpresas` y `clima`.
- Los letreros del interior están en `frases.json`, en `salas` (`{n}` es cuánta gente hay). Qué sala toca a cada puesto está en `SALAS`, en `juego.py`.

## Cambiar cosas
- `frases.json`: lo que dice el portero. Cada tema tiene en `si` las palabras que lo activan y sus bromas para `E` (entra), `T` (a currar) y `F` (fuera). `abre`, `vuelve` y `cierra` son los principios y finales que se combinan con ellas. `frase|oficio|comida` fija el puesto.
- `filtro.txt`: palabras que nunca se muestran ni se leen; ese comentario entra en la cola como «¡Piii!». Revísalo y amplíalo.
- `python\tools\python probar.py`: comprueba que todo cuadra después de tocar algo.
- Volumen de la música: `http://127.0.0.1:8024/?musica=0.1` (lo normal es 0.16; 0 la quita). Baja sola mientras alguien habla
- Si el PC va justo, la escena se aligera sola (quita reflejos y luces por persona). Para forzarlo: `http://127.0.0.1:8024/?ligero`
- `arte/`: decorado y personajes originales, hechos con Blender (gratis; `pip install bpy`). Orden: `pintura.py` (carteles y cielo), `decorado.py` (capas y luces), `personajes.py` (piezas de cada muñeco; `gente.py` dice cómo es cada uno y `piezas.py` tiene las telas, costuras y peinados), `fuego.py`, `salas.py` (habitaciones), `trastos.py` (OVNI, bota, perro…), `cielos.py` (los demás cielos), `empaquetar.py`, `empaquetar_extra.py` y `empaquetar_ambientes.py` (lo dejan todo en `web/arte`). Cada archivo explica arriba cómo se usa. No hacen falta para emitir.

## Arreglar fallos desde el panel
| Qué pasa | Botón |
|---|---|
| No entran comentarios o regalos | *Reconectar* |
| La imagen está congelada o rara | *Recargar*, en Escena |
| Has cerrado la ventana de la escena | *Abrir*, en Escena |
| No se oye al portero | *Probar* y, si no, *Recargar voces* |
| El portero se queda atascado | *Cortar ya* (a los 40 segundos parado, pasa solo al siguiente) |
| Alguien escribió y no salió | Su @ y *Meter en la cola* o *Poner el primero* |
| Un regalo no contó | Su @, el regalo y *Dárselo* |
| El jefe no contesta | *Quitar al jefe* |
| Nada funciona | *Reiniciar el programa*: conserva la cola, los pases, el jefe y los likes |
| No sabes qué pasa | *Copiar informe* y pégalo en el chat con Claude |

Los botones rojos delicados piden una segunda pulsación. La cola se guarda sola cada 5 segundos: si el programa se cierra y lo abres antes de media hora en el mismo directo, sigue donde estaba. Lo que va pasando por dentro queda en `registro.txt`.

## Si no entran los comentarios
El panel dice cuántos comentarios, regalos y likes ha mandado TikTok y hace cuánto llegó el último comentario. Si TikTok deja de mandar comentarios, el programa abre otra conexión solo. Prueba también en LIVE Studio: rueda del chat → desactiva «Ocultar comentarios que puedan ser spam u ofensivos» (el nombre puede variar).

## Ten en cuenta
- La lectura del chat usa [TikTokLive](https://github.com/isaackogan/TikTokLive), no oficial: gratis, con límite de conexiones por hora, y puede fallar si TikTok cambia algo. No pide tu contraseña; no se la des a nadie.
- Las voces son sintéticas: activa la etiqueta de contenido generado con IA si TikTok te la ofrece.
- **Modo exprés** (botón ⚡ del panel): turnos de unos 5 segundos en vez de 8. Las voces van algo más ágiles, el portero contesta más corto, no se lee «quiero entrar porque» (en pantalla sale entero) y hay menos saludos. Solo se activa y se quita a mano, y se recuerda al cerrar el programa.
- La voz del portero se ajusta en `voz.py`: `GRAVE` (más bajo = más grave) y `GRUNE` (más alto = más ronca).
- **El portero piensa** (fila *Cerebro* del panel): una IA gratuita que corre dentro de tu PC, sin cuentas ni internet, lee cada comentario, decide y contesta. Se descarga sola una vez (4,2 GB, o 7 GB si tu tarjeta gráfica tiene 10 GB libres y puede con la grande). Déjala bajar con `demo.bat` abierto antes de emitir: conectado al directo la descarga se para, y sigue por donde iba la próxima vez. Necesita unos 12 GB de memoria RAM.
- Mientras no está lista, si no llega a tiempo o si dice algo que no pasa el filtro, contestan las frases de siempre: el directo no se para. Los temas delicados (salud, origen, religión, duelo, insultos…) también los contestan siempre ellas. *Encender o apagar* la quita y la pone al momento; al volver a encenderla elige otra vez cómo usar el PC. En la demo con la cola vacía hablan personajes de relleno, que no usan la IA: escribe tú en «Probar comentario».
- La música casi desaparece mientras alguien habla y vuelve sola cuando se callan.
- La primera vez que se abre esta versión descarga sola las voces nuevas (unos 400 MB, gratis y sin cuenta). Mientras tanto hablan las de antes y, al acabar, cambian solas. Si el PC va justo, vuelve sola a las de antes; para darles otra oportunidad, *Recargar voces* en el panel.
- Quédate delante del directo. TikTok puede limitar los que considere desatendidos o de baja calidad.

Créditos: IA del portero [Gemma 4](https://huggingface.co/google) de Google (Apache 2.0) con [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT); voces [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) de Supertone (licencia OpenRAIL-M: hay que avisar de que son de IA; por eso sale «Voces IA» en pantalla) y, de reserva, [Piper](https://huggingface.co/rhasspy/piper-voices) *davefx* (CC0) y *sharvard* (CC BY 3.0, Universidad de Edimburgo); letras Lilita One, Nunito, Saira Stencil One, Sancreek, Piedra y Barlow Condensed (OFL) y Special Elite (Apache 2.0); dibujo en 3D con [three.js](https://threejs.org) (MIT); música y arte propios.

Si abres el programa cuando ya estaba abierto (por ejemplo la demo), la copia nueva cierra la anterior y aprovecha la ventana del juego. Si otro programa usa el puerto 8024, coge el siguiente libre.
