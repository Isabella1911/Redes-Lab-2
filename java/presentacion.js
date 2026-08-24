"use strict";

function decodificarMensaje(bits) {
  if (bits.length % 8 !== 0) return null;
  let texto = "";
  for (let i = 0; i < bits.length; i += 8) {
    const codigo = parseInt(bits.substr(i, 8), 2);
    texto += String.fromCharCode(codigo);
  }
  return texto;
}

module.exports = { decodificarMensaje };