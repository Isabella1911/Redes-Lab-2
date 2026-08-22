"""Capa de Transmisión: envío/recepción vía sockets TCP.

Protocolo de trama (texto plano, terminado en '\n'):
    ALGORITMO|TRAMA_BITS

  - ALGORITMO: "hamming" o "crc32"
  - TRAMA_BITS: string de '0'/'1' (datos + redundancia, ya con ruido aplicado)
"""
import socket

def enviar_informacion(host, puerto, algoritmo, trama_bits):
    mensaje = f"{algoritmo}|{trama_bits}\n"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, puerto))
        s.sendall(mensaje.encode('ascii'))

def recibir_informacion(puerto):
    """Bloquea escuchando una sola conexión entrante y devuelve (algoritmo, trama_bits)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(('0.0.0.0', puerto))
        srv.listen(1)
        conn, _ = srv.accept()
        with conn:
            data = b""
            while not data.endswith(b"\n"):
                chunk = conn.recv(4096)
                if not chunk:
                    break
                data += chunk
    linea = data.decode('ascii').strip()
    algoritmo, trama_bits = linea.split("|", 1)
    return algoritmo, trama_bits