"use strict";

const net = require('net');
const readline = require('readline');
const { verificarIntegridad } = require('./enlace.js');
const { decodificarMensaje } = require('./presentacion.js');

function procesarLinea(linea) {
  const idx = linea.indexOf('|');
  const algoritmo = linea.slice(0, idx);
  const trama = linea.slice(idx + 1);

  console.log(`[receptor-js] trama recibida (${algoritmo}): ${trama}`);

  const res = verificarIntegridad(trama, algoritmo);

  if (res.errorDetectado) {
    console.log("[receptor-js] ERROR: no fue posible garantizar/corregir la integridad del mensaje.");
    return;
  }

  const mensaje = decodificarMensaje(res.datos);
  if (mensaje === null) {
    console.log("[receptor-js] ERROR: longitud de datos inválida tras la corrección.");
    return;
  }

  if (res.corregido) {
    console.log("[receptor-js] (se detectó y corrigió 1 bit de error)");
  }
  console.log(`[receptor-js] mensaje: ${mensaje}`);
}

const rl = readline.createInterface({ input: process.stdin, output: process.stdout });

rl.question("Puerto de escucha: ", (puertoStr) => {
  const puerto = parseInt(puertoStr.trim() || "5000", 10);
  rl.close();

  const server = net.createServer((conn) => {
    let buffer = "";
    conn.on('data', (chunk) => {
      buffer += chunk.toString('ascii');
      let idx;
      while ((idx = buffer.indexOf('\n')) !== -1) {
        const linea = buffer.slice(0, idx).trim();
        buffer = buffer.slice(idx + 1);
        if (linea.length > 0) procesarLinea(linea);
      }
    });
    conn.on('error', (err) => {
      console.log("[receptor-js] error de conexión:", err.message);
    });
  });

  server.listen(puerto, () => {
    console.log(`[receptor-js] escuchando en el puerto ${puerto} (Ctrl+C para detener)...`);
  });
});