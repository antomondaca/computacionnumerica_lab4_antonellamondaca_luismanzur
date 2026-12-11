from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as grafico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)

def leer_lluvia():
    with (RAIZ / "data" / "lluvia_talca.csv").open(encoding="utf-8") as archivo:
        datos = {}
        for fila in csv.DictReader(archivo):
            tiempo = int(fila["tiempo_h"])
            valor = fila["lluvia_mm"]
            datos[tiempo] = float(valor) if valor else None
        return datos


def guardar_tabla(nombre, encabezados, filas):
    with (RESULTADOS / nombre).open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(encabezados)
        for fila in filas:
            escritor.writerow([f"{valor:.4f}" if isinstance(valor, float) else valor for valor in fila])


def guardar_grafico(nombre, titulo, eje_horizontal, eje_vertical):
    grafico.title(titulo)
    grafico.xlabel(eje_horizontal)
    grafico.ylabel(eje_vertical)
    grafico.grid(alpha=0.25)
    grafico.tight_layout()
    grafico.savefig(RESULTADOS / nombre, dpi=150)
    grafico.close()


def diferencias_divididas(nodos, valores):

    cantidad = len(nodos)
    tabla = [[None] * cantidad for _ in nodos]
    for fila, valor in enumerate(valores):
        tabla[fila][0] = valor
    for orden in range(1, cantidad):
        for fila in range(cantidad - orden):
            tabla[fila][orden] = (tabla[fila + 1][orden - 1] - tabla[fila][orden - 1]) / (nodos[fila + orden] - nodos[fila])
    return tabla

def evaluar_newton(nodos, coeficientes, tiempo):
    resultado = coeficientes[0]
    producto = 1.0
    for orden in range(1, len(coeficientes)):
        producto *= tiempo - nodos[orden - 1]
        resultado += coeficientes[orden] * producto
    return resultado

def resolver():
    datos = leer_lluvia()
    nodos = [39, 42, 45, 51, 54]
    tabla = diferencias_divididas(nodos, [datos[tiempo] for tiempo in nodos])
    progresivo = evaluar_newton(nodos, tabla[0], 48)
    inversos = nodos[::-1]
    regresivo = evaluar_newton(inversos, diferencias_divididas(inversos, [datos[tiempo] for tiempo in inversos])[0], 48)

    estimado = regresivo
    assert abs(progresivo - regresivo) < 1e-10
    extendidos = nodos + [57]
    tabla_extendida = diferencias_divididas(extendidos, [datos[tiempo] for tiempo in extendidos])
    producto = 1
    for nodo in nodos:
        producto *= 48 - nodo
    error_estimado = tabla_extendida[0][5] * producto
    error_real = 82.4 - estimado
    return nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real

def principal():
    nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real = resolver()
    guardar_tabla("p1_diferencias.csv", ["t_h", "P_mm"] + [f"orden_{fila}_mm_h^{fila}" for fila in range(1, 5)], [[tiempo] + fila for tiempo, fila in zip(nodos, tabla)])
    guardar_tabla("p1_diferencias_ampliadas.csv", ["t_h", "P_mm"] + [f"orden_{fila}_mm_h^{fila}" for fila in range(1, 6)], [[tiempo] + fila for tiempo, fila in zip(extendidos, tabla_extendida)])
    guardar_tabla("p1_resultados.csv", ["concepto", "valor", "unidad"], [("P(48) progresivo", evaluar_newton(nodos, tabla[0], 48), "mm"), ("P(48) regresivo", regresivo, "mm"), ("error estimado", error_estimado, "mm"), ("error real", error_real, "mm"), ("error absoluto", abs(error_real), "mm"), ("error relativo", abs(error_real)/82.4*100, "%")])
    print(f"P(48) = {estimado:.4f} mm; regresivo = {regresivo:.4f} mm")
    print(f"Error estimado = {error_estimado:.4f} mm; real = {error_real:.4f} mm; relativo = {abs(error_real)/82.4*100:.4f}%")
    tiempos = [39 + fila * 15 / 150 for fila in range(151)]
    grafico.plot(tiempos, [evaluar_newton(nodos, tabla[0], tiempo) for tiempo in tiempos], label="Newton grado 4")
    grafico.scatter(nodos, [leer_lluvia()[tiempo] for tiempo in nodos], label="Nodos")
    grafico.scatter([48, 48], [estimado, 82.4], marker="x", label="Estimado y respaldo")
    grafico.legend()
    guardar_grafico("p1_newton.png", "Reconstrucción de la lluvia acumulada", "Tiempo (h)", "Lluvia (mm)")

if __name__ == "__main__":
    principal()
