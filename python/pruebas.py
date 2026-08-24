"""
Script de pruebas masivas + generación de gráficas para el informe.
Corre muchas repeticiones variando algoritmo, tasa de error y largo de mensaje,
y genera automáticamente los CSV y las gráficas en PNG.

Requiere: pip install matplotlib   (si no lo tienes ya)
"""
import csv
import random
import string
import matplotlib.pyplot as plt

from presentacion import codificar_mensaje, decodificar_mensaje
from enlace import calcular_integridad, verificar_integridad
from ruido import aplicar_ruido

# ---------------- parámetros a variar ----------------
ALGORITMOS = ["hamming", "crc32"]
TASAS_ERROR = [0, 1/1000, 1/500, 1/200, 1/100, 1/50, 1/20, 1/10]
LARGOS_MENSAJE = [5, 20, 50, 100]   # en caracteres
REPETICIONES = 100                  # por cada combinación (algoritmo, tasa, largo)


def mensaje_aleatorio(largo):
    return "".join(random.choices(string.ascii_letters + " ", k=largo))


def correr_una_prueba(mensaje, algoritmo, tasa_error):
    bits = codificar_mensaje(mensaje)
    trama = calcular_integridad(bits, algoritmo)
    trama_ruidosa, flips = aplicar_ruido(trama, tasa_error)
    datos, error_detectado, corregido = verificar_integridad(trama_ruidosa, algoritmo)

    if error_detectado or datos is None:
        exito = False
    else:
        recibido = decodificar_mensaje(datos)
        exito = (recibido == mensaje)

    overhead_bits = len(trama) - len(bits)
    overhead_pct = overhead_bits / len(bits) * 100

    return {
        "algoritmo": algoritmo,
        "tasa_error": tasa_error,
        "largo_mensaje_chars": len(mensaje),
        "largo_bits_datos": len(bits),
        "largo_bits_trama": len(trama),
        "overhead_bits": overhead_bits,
        "overhead_pct": round(overhead_pct, 2),
        "bits_volteados": flips,
        "corregido": corregido,
        "exito": exito,
    }


def correr_pruebas():
    random.seed(42)  # reproducibilidad para el informe
    filas = []
    for largo in LARGOS_MENSAJE:
        for algoritmo in ALGORITMOS:
            for tasa in TASAS_ERROR:
                for _ in range(REPETICIONES):
                    mensaje = mensaje_aleatorio(largo)
                    filas.append(correr_una_prueba(mensaje, algoritmo, tasa))
    return filas


def guardar_csv(filas):
    with open("pruebas_resultados.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=filas[0].keys())
        writer.writeheader()
        writer.writerows(filas)

    resumen = {}
    for fila in filas:
        key = (fila["algoritmo"], fila["tasa_error"], fila["largo_mensaje_chars"])
        resumen.setdefault(key, {"exitos": 0, "total": 0, "overhead_pct": fila["overhead_pct"]})
        resumen[key]["total"] += 1
        if fila["exito"]:
            resumen[key]["exitos"] += 1

    with open("pruebas_resumen.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["algoritmo", "tasa_error", "largo_mensaje_chars",
                          "tasa_exito_pct", "overhead_pct"])
        for (algoritmo, tasa, largo), datos in sorted(resumen.items()):
            tasa_exito = datos["exitos"] / datos["total"] * 100
            writer.writerow([algoritmo, tasa, largo, round(tasa_exito, 1), datos["overhead_pct"]])

    return resumen


def graficar_exito_vs_tasa(resumen, largo_fijo=20):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for algoritmo, estilo in [("hamming", "o-"), ("crc32", "s--")]:
        tasas = sorted({t for (a, t, l) in resumen if a == algoritmo and l == largo_fijo})
        y = [resumen[(algoritmo, t, largo_fijo)]["exitos"] / resumen[(algoritmo, t, largo_fijo)]["total"] * 100
             for t in tasas]
        ax.plot(tasas, y, estilo, label=algoritmo, linewidth=2, markersize=6)
    ax.set_xlabel("Tasa de error (probabilidad por bit)")
    ax.set_ylabel("Tasa de éxito (%)")
    ax.set_title(f"Tasa de éxito vs. tasa de error (mensajes de {largo_fijo} caracteres)")
    ax.set_xscale("symlog", linthresh=1e-3)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("grafica_exito_vs_tasa_error.png", dpi=150)
    plt.close(fig)


def graficar_overhead_vs_largo(resumen):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    largos = sorted(LARGOS_MENSAJE)
    ancho = 3
    for i, (algoritmo, color) in enumerate([("hamming", "tab:blue"), ("crc32", "tab:orange")]):
        y = [resumen[(algoritmo, 0, l)]["overhead_pct"] for l in largos]
        x = [l + (i - 0.5) * ancho for l in largos]
        ax.bar(x, y, width=ancho, label=algoritmo, color=color)
    ax.set_xlabel("Largo del mensaje (caracteres)")
    ax.set_ylabel("Overhead (%)")
    ax.set_title("Overhead vs. largo del mensaje (sin ruido)")
    ax.set_xticks(largos)
    ax.legend()
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig("grafica_overhead_vs_largo.png", dpi=150)
    plt.close(fig)


def graficar_exito_vs_largo(resumen, tasa_fija=0.01):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    largos = sorted(LARGOS_MENSAJE)
    for algoritmo, estilo in [("hamming", "o-"), ("crc32", "s--")]:
        y = [resumen[(algoritmo, tasa_fija, l)]["exitos"] / resumen[(algoritmo, tasa_fija, l)]["total"] * 100
             for l in largos]
        ax.plot(largos, y, estilo, label=algoritmo, linewidth=2, markersize=6)
    ax.set_xlabel("Largo del mensaje (caracteres)")
    ax.set_ylabel("Tasa de éxito (%)")
    ax.set_title(f"Tasa de éxito vs. largo del mensaje (tasa de error = {tasa_fija})")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("grafica_exito_vs_largo.png", dpi=150)
    plt.close(fig)


def main():
    filas = correr_pruebas()
    resumen = guardar_csv(filas)

    graficar_exito_vs_tasa(resumen, largo_fijo=20)
    graficar_overhead_vs_largo(resumen)
    graficar_exito_vs_largo(resumen, tasa_fija=0.01)

    print(f"{len(filas)} corridas -> pruebas_resultados.csv, pruebas_resumen.csv")
    print("Gráficas generadas:")
    print("  - grafica_exito_vs_tasa_error.png")
    print("  - grafica_overhead_vs_largo.png")
    print("  - grafica_exito_vs_largo.png")


if __name__ == "__main__":
    main()