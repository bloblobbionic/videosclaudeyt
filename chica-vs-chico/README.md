# Chica vs Chico

Directo interactivo de TikTok: dos muñecos empujan una pared y el público decide quién gana. Mismo formato que el directo de referencia (@shenfrick, 2-ene-2027), con personajes, dibujos, música y voces propios. Uso: `LEEME.txt`.

## Qué hace el directo de referencia (5 min grabados y 1.540 comentarios leídos a la vez)

| Qué | Medido | Aquí |
|---|---|---|
| Golpe | mueve la pared un 3,6 % del ancho en unos 0,3 s, frenando | igual |
| Comentario | una bola por equipo cada 2 s, por muchos que lleguen | igual; sale antes quien lleva más sin salir |
| Regalo de 1 moneda | 1 bola por moneda, sin esperar a que acabe la racha | igual |
| Regalo de 10 monedas | 11 bolas con borde dorado y combo | igual |
| Combo | SUPER desde 0, MEGA desde 33, ULTRA desde 66; la estrella se vacía al acabar | igual |
| Bola | foto girando, cruza a 0,85 anchos por segundo, unas 8 por segundo en racha | igual |
| Tras el golpe | la foto reaparece pequeña junto al top 1 y sube flotando | igual |
| Ganar | la pared llega al borde, suma 1, cartel de unos 3,5 s y vuelve al centro sin parar | igual |
| Poses | cambian según quién va ganando: empuja, copa, mareo, llanto, aguanta de espaldas, puños, patada, giro | igual |
| Muñeco | encoge cuando le queda poco sitio | igual |
| Sonido | una voz dice «boy» (unos 104 Hz) o «girl» (unos 350 Hz), 0,25 s, en cada golpe; fanfarria al ganar | «chico» y «chica» |
| Regalos en pantalla | 4 filas arriba a la derecha, pegadas a la franja de juego | igual, más «Comenta CHICA o CHICO» a la izquierda |

## Archivos

- `directo.py` lee TikTok, decide el equipo y guarda el marcador. `lector.py` viene del Refugio 24.
- `fuente/` es el código de la escena; `arte/construye.sh` lo junta en `web/juego.js`.
- `arte/esculpe.py` crea los muñecos (`web/munecos.bin`), `arte/sonidos.py` los sonidos, `arte/empaqueta.py` el ZIP de Windows y `arte/pagina.py` la demo en un solo HTML.
- `probar.py` comprueba las reglas.

Las medidas del juego están al principio de `fuente/juego.js`.
