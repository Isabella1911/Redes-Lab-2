"""Capa de Aplicación (emisor): solicita mensaje, algoritmo y tasa de error, y lo envía."""
from presentation import codificar_mensaje
from enlace import calcular_integridad
from ruido import aplicar_ruido
from transmision import enviar_informacion

def main():
    host = input("IP del receptor (ej. 127.0.0.1): ").strip() or "127.0.0.1"
    puerto = int(input("Puerto: ").strip() or "5000")
    mensaje = input("Mensaje a enviar: ")
    algoritmo = input("Algoritmo (hamming/crc32): ").strip().lower()
    tasa_error = float(eval(input("Tasa de error (ej. 1/100 o 0): ") or "0"))

    bits = codificar_mensaje(mensaje)
    trama = calcular_integridad(bits, algoritmo)
    trama_ruidosa, flips = aplicar_ruido(trama, tasa_error)

    print(f"[emisor] bits originales : {bits}")
    print(f"[emisor] trama ({algoritmo}): {trama}")
    print(f"[emisor] trama con ruido : {trama_ruidosa}  ({flips} bits volteados)")

    enviar_informacion(host, puerto, algoritmo, trama_ruidosa)
    print("[emisor] mensaje enviado.")

if __name__ == "__main__":
    main()