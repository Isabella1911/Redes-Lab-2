"use strict";
const zlib = require('zlib');

function hammingCalcR(m) {
  let r = 0;
  while ((m + r + 1) > (1 << r)) {
    r++;
  }
  return r;
}

function hammingVerifyCorrect(tramaStr) {
  const n = tramaStr.length;
  const trama = new Array(n + 1).fill(0);
  for (let i = 1; i <= n; i++) {
    trama[i] = tramaStr.charCodeAt(i - 1) - 48;
  }
  let r = 0;
  while ((1 << r) < n + 1) r++;

  let syndrome = 0;
  for (let i = 0; i < r; i++) {
    const p = 1 << i;
    let xor = 0;
    for (let pos = 1; pos <= n; pos++) {
      if (pos & p) xor ^= trama[pos];
    }
    syndrome += xor * p;
  }

  let corregido = false;
  if (syndrome !== 0) {
    if (syndrome <= n) {
      trama[syndrome] ^= 1;
      corregido = true;
    } else {
      return { datos: null, corregido: false };
    }
  }

  const esParidad = new Array(n + 1).fill(false);
  for (let i = 0; i < r; i++) {
    const p = 1 << i;
    if (p <= n) esParidad[p] = true;
  }
  let datos = "";
  for (let pos = 1; pos <= n; pos++) {
    if (!esParidad[pos]) datos += trama[pos];
  }
  return { datos, corregido };
}

// ---------------- CRC-32 (detección de errores) ----------------
function bitsToBuffer(bits) {
  const pad = (8 - (bits.length % 8)) % 8;
  const padded = bits + "0".repeat(pad);
  const buf = Buffer.alloc(padded.length / 8);
  for (let i = 0; i < buf.length; i++) {
    buf[i] = parseInt(padded.substr(i * 8, 8), 2);
  }
  return buf;
}

function crc32Calc(bits) {
  const buf = bitsToBuffer(bits);
  const crcValor = zlib.crc32(buf) >>> 0;
  return crcValor.toString(2).padStart(32, '0');
}

function crc32Verify(tramaBits) {
  const datos = tramaBits.slice(0, -32);
  const crcRecibido = tramaBits.slice(-32);
  const crcCalculado = crc32Calc(datos);
  return crcRecibido === crcCalculado ? datos : null;
}

// ---------------- despachador ----------------
function verificarIntegridad(trama, algoritmo) {
  if (algoritmo === "hamming") {
    const { datos, corregido } = hammingVerifyCorrect(trama);
    if (datos === null) return { datos: null, errorDetectado: true, corregido: false };
    return { datos, errorDetectado: false, corregido };
  } else if (algoritmo === "crc32") {
    const datos = crc32Verify(trama);
    if (datos === null) return { datos: null, errorDetectado: true, corregido: false };
    return { datos, errorDetectado: false, corregido: false };
  }
  throw new Error("algoritmo desconocido: " + algoritmo);
}

module.exports = { hammingCalcR, hammingVerifyCorrect, crc32Calc, crc32Verify, verificarIntegridad };