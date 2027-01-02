# Girl vs Boy

Versión en inglés de `../chica-vs-chico/`, en carpeta propia y sin nada compartido: otro puerto (8105), otra ventana, otros ajustes y otro marcador. Uso: `LEEME.txt`. El análisis del directo de referencia y las medidas del juego están en `../chica-vs-chico/README.md`.

Cambia respecto a la española:

- Todo lo que ve y oye el público está en inglés. El panel, el instalador y los avisos siguen en español porque solo los ve quien emite.
- `equipo()` en `directo.py` entiende «girl» y «boy» con faltas, letras repetidas y otros idiomas. Con 694 comentarios reales del directo de referencia que no se usaron para ajustarlo reconoció el 92 %; el resto eran sobre todo letras sueltas y risas. `probar.py` tiene los casos.
- Voces de Piper: `en_US-libritts-high`, hablante 343 (CC BY 4.0), y `en_US-john-medium` (dominio público). Se eligieron porque un reconocedor de voz las entiende en 0,3 s.
- Por dentro, los nombres de piezas, regalos y sonidos siguen siendo `chica` y `chico`.

`arte/construye.sh` junta `fuente/` en `web/juego.js`, `arte/empaqueta.py` hace el ZIP de Windows y `arte/pagina.py` la demo en un solo HTML.
