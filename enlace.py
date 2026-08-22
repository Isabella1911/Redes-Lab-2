"""Capa de Enlace: algoritmos de integridad (Hamming y CRC-32)."""

# ---------------- Hamming (corrección de errores) ----------------
def hamming_calc_r(m):
    r = 0
    while (m + r + 1) > 2 ** r:
        r += 1
    return r

def hamming_encode(bits):
    m = len(bits)
    r = hamming_calc_r(m)
    n = m + r
    parity_positions = [2 ** i for i in range(r)]
    trama = [0] * (n + 1)
    j = 0
    for pos in range(1, n + 1):
        if pos not in parity_positions:
            trama[pos] = int(bits[j]); j += 1
    for p in parity_positions:
        xor = 0
        for pos in range(1, n + 1):
            if pos & p:
                xor ^= trama[pos]
        trama[p] = xor
    return "".join(map(str, trama[1:]))

def hamming_verify_correct(trama_str):
    trama = [0] + [int(b) for b in trama_str]
    n = len(trama) - 1
    r = 0
    while 2 ** r < n + 1:
        r += 1
    syndrome = 0
    for i in range(r):
        p = 2 ** i
        xor = 0
        for pos in range(1, n + 1):
            if pos & p:
                xor ^= trama[pos]
        syndrome += xor * p
    corregido = False
    if syndrome != 0:
        if syndrome <= n:
            trama[syndrome] ^= 1
            corregido = True
        else:
            return None, False
    parity_positions = [2 ** i for i in range(r)]
    data = [trama[pos] for pos in range(1, n + 1) if pos not in parity_positions]
    return "".join(map(str, data)), corregido

# ---------------- CRC-32 (detección de errores) ----------------
CRC32_POLY = 0xEDB88320

def _bits_to_bytes(bits):
    pad = (-len(bits)) % 8
    bits = bits + "0" * pad
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)), pad

def crc32_calc(bits):
    data, pad = _bits_to_bytes(bits)
    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ CRC32_POLY if (crc & 1) else (crc >> 1)
    crc ^= 0xFFFFFFFF
    return format(crc, '032b'), pad

def crc32_encode(bits):
    crc_bits, _ = crc32_calc(bits)
    return bits + crc_bits

def crc32_verify(trama_bits):
    datos, crc_recibido = trama_bits[:-32], trama_bits[-32:]
    crc_calculado, _ = crc32_calc(datos)
    return (crc_recibido == crc_calculado), datos

# ---------------- despachador genérico ----------------
def calcular_integridad(bits, algoritmo):
    if algoritmo == "hamming":
        return hamming_encode(bits)
    elif algoritmo == "crc32":
        return crc32_encode(bits)
    raise ValueError(f"algoritmo desconocido: {algoritmo}")

def verificar_integridad(trama, algoritmo):
    """Devuelve (datos_bits o None, error_detectado: bool, corregido: bool)."""
    if algoritmo == "hamming":
        data, corregido = hamming_verify_correct(trama)
        if data is None:
            return None, True, False
        return data, False, corregido
    elif algoritmo == "crc32":
        valido, datos = crc32_verify(trama)
        if valido:
            return datos, False, False
        return None, True, False
    raise ValueError(f"algoritmo desconocido: {algoritmo}")