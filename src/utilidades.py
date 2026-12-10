from pathlib import Path
import csv
import matplotlib 
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)

def cargar_datos(archivo, columna_tiempo, columna_valor):
    with (RAIZ / "data" / archivo).open(encoding="utf-8") as entrada:
        return {int(fila[columna_tiempo]): float(fila[columna_valor]) if fila[columna_valor] else None
                for fila in csv.DictReader(entrada)}

def lluvia():
    return cargar_datos("lluvia_talca.csv", "tiempo_h", "lluvia_mm")

def caudal():
    return cargar_datos("caudal_maule.csv", "tiempo_dias", "caudal_m3_s")

def guardar_tabla(nombre, encabezados, filas):
    with (RESULTADOS / nombre).open("w", newline="", encoding="utf-8") as salida:
        escritor = csv.writer(salida)
        escritor.writerow(encabezados)
        for fila in filas:
            escritor.writerow([f"{valor:.4f}" if isinstance(valor, float) else valor for valor in fila])

def guardar_grafico(nombre, titulo, eje_x, eje_y):
    plt.title(titulo)
    plt.xlabel(eje_x)
    plt.ylabel(eje_y)
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(RESULTADOS / nombre, dpi=150)
    plt.close()
