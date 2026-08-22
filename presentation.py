"""Capa de Presentación: codificación ASCII binaria."""

def codificar_mensaje(texto):
    return "".join(format(ord(c), '08b') for c in texto)

def decodificar_mensaje(bits):
    if len(bits) % 8 != 0:
        return None
    return "".join(chr(int(bits[i:i + 8], 2)) for i in range(0, len(bits), 8))