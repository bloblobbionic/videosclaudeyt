#!/bin/sh
# Junta el código de fuente/ en web/juego.js. Necesita node, three 0.188 y esbuild (npm i three esbuild); el usuario no lo necesita.
cd "$(dirname "$0")/.." && NODE_PATH="${MODULOS:-node_modules}" "${MODULOS:-node_modules}/.bin/esbuild" fuente/juego.js --bundle --minify --format=esm --target=es2022 --legal-comments=inline --outfile=web/juego.js
