"""Capa de Ruido: simula interferencias bit a bit."""
import random

def aplicar_ruido(bits, tasa_error):
    """tasa_error: probabilidad de flip por bit, ej. 1/100 = 0.01."""
    salida = list(bits)
    flips = 0
    for i in range(len(salida)):
        if random.random() < tasa_error:
            salida[i] = '1' if salida[i] == '0' else '0'
            flips += 1
    return "".join(salida), flips