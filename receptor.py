"""Capa de Aplicación (receptor): escucha, verifica integridad, decodifica y muestra."""
from presentation import decodificar_mensaje
from enlace import verificar_integridad
from transmision import recibir_informacion

def main():
    puerto = int(input("Puerto de escucha: ").strip() or "5000")
    print(f"[receptor] escuchando en el puerto {puerto}...")

    algoritmo, trama = recibir_informacion(puerto)
    print(f"[receptor] trama recibida ({algoritmo}): {trama}")

    datos, error, corregido = verificar_integridad(trama, algoritmo)

    if error:
        print("[receptor] ERROR: no fue posible garantizar/corregir la integridad del mensaje.")
        return

    mensaje = decodificar_mensaje(datos)
    if mensaje is None:
        print("[receptor] ERROR: longitud de datos inválida tras la corrección.")
        return

    if corregido:
        print("[receptor] (se detectó y corrigió 1 bit de error)")
    print(f"[receptor] mensaje: {mensaje}")

if __name__ == "__main__":
    main()