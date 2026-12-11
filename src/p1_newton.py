from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as grafico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)
P48_REAL = 82.4  # El dato que después apareció en el respaldo (mm)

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
    error_real = P48_REAL - estimado
    return nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real

def mostrar_desarrollo(nodos, tabla, estimado, tabla_extendida, producto, error_estimado, error_real):
    # Muestra el desarrollo de cada inciso para pasarlo al informe.
    datos = leer_lluvia()
    t = 48  # La hora del dato que se perdió

    print("=== P1: recuperar P(48) con el polinomio de Newton ===")

    # Inciso 1
    print("\nInciso 1: Tabla de diferencias divididas (columnas: P, orden 1, 2, 3 y 4)")
    for tiempo, fila in zip(nodos, tabla):
        texto = f"  t = {tiempo:>2} h"
        for valor in fila:
            if valor is not None:
                texto = texto + f" | {valor:>9.4f}"
        print(texto)

    # Inciso 2
    print("\nInciso 2: Elección de la fórmula")
    distancia_al_inicio = t - nodos[0]
    distancia_al_final = nodos[-1] - t
    print(f"  Distancia de t = 48 a x0 = {nodos[0]}: {distancia_al_inicio} h")
    print(f"  Distancia de t = 48 a x4 = {nodos[-1]}: {distancia_al_final} h")
    if distancia_al_final < distancia_al_inicio:
        print("  48 está más cerca de x4, así que usamos la fórmula regresiva (partimos del último nodo).")
        nodos_elegidos = nodos[::-1]
        nodos_otra_formula = nodos
    else:
        print("  48 está más cerca de x0, así que usamos la fórmula progresiva (partimos del primer nodo).")
        nodos_elegidos = nodos
        nodos_otra_formula = nodos[::-1]

    # Armamos la tabla con ese orden de nodos y sumamos los términos de a uno
    valores = []
    for nodo in nodos_elegidos:
        valores.append(datos[nodo])
    coeficientes = diferencias_divididas(nodos_elegidos, valores)[0]

    print("  N(t) = f[x0] + f[x0,x1](t - x0) + f[x0,x1,x2](t - x0)(t - x1) + ...")
    print(f"  aquí x0, x1, x2... son los nodos en este orden: {nodos_elegidos}")
    suma = coeficientes[0]
    producto_parcial = 1.0
    print(f"  término 0: {coeficientes[0]:.4f}")
    for orden in range(1, len(coeficientes)):
        # Cada término lleva un factor (t - nodo) más que el anterior
        producto_parcial = producto_parcial * (t - nodos_elegidos[orden - 1])
        termino = coeficientes[orden] * producto_parcial
        suma = suma + termino
        print(f"  término {orden}: {coeficientes[orden]:.6f} * {producto_parcial:.4f} = {termino:.4f}")
    print(f"  N(48) = {suma:.4f} mm")

    # Calculamos también la otra fórmula para ver si cambia algo
    valores_otra = []
    for nodo in nodos_otra_formula:
        valores_otra.append(datos[nodo])
    coeficientes_otra = diferencias_divididas(nodos_otra_formula, valores_otra)[0]
    con_la_otra = evaluar_newton(nodos_otra_formula, coeficientes_otra, t)
    print(f"  Con la otra fórmula: N(48) = {con_la_otra:.4f} mm (igual: 5 nodos determinan un único polinomio de grado 4)")

    # Inciso 3:
    print("\nInciso 3: Error estimado con el nodo t = 57")
    print(f"  f[x0..x5] = {tabla_extendida[0][5]:.8f} mm/h^5")
    texto_factores = ""
    for nodo in nodos:
        texto_factores = texto_factores + f"(48 - {nodo})"
    print(f"  producto = {texto_factores} = {producto:.4f} h^5")
    print(f"  error estimado = {tabla_extendida[0][5]:.8f} * {producto:.4f} = {error_estimado:.4f} mm")

    # Inciso 4:
    print("\nInciso 4: Comparación con el dato real")
    error_absoluto = abs(error_real)
    error_relativo = error_absoluto / P48_REAL * 100
    print(f"  error real = {P48_REAL} - {estimado:.4f} = {error_real:.4f} mm")
    print(f"  error absoluto = {error_absoluto:.4f} mm")
    print(f"  error relativo = {error_absoluto:.4f} / {P48_REAL} * 100 = {error_relativo:.4f} %")
    if error_estimado * error_real > 0:
        print("  El error estimado y el real tienen el mismo signo.")
    else:
        print("  El error estimado y el real tienen signo distinto.")
    print(f"  Diferencia de magnitud entre ambos: {abs(abs(error_estimado) - error_absoluto):.4f} mm")


def verificar_con_numpy(nodos, estimado):
    # Numpy solo sirve para revisar. El resultado sale de nuestras diferencias divididas.
    datos = leer_lluvia()
    valores = []
    for nodo in nodos:
        valores.append(datos[nodo])
    coeficientes_numpy = np.polyfit(nodos, valores, 4)
    referencia = np.polyval(coeficientes_numpy, 48)
    assert abs(referencia - estimado) < 1e-6, "P(48) no coincide con la verificación de NumPy"
    print(f"\nVerificación NumPy (polyfit de grado 4): P(48) = {referencia:.4f} mm -> OK")


def principal():
    nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real = resolver()
    guardar_tabla("p1_diferencias.csv", ["t_h", "P_mm"] + [f"orden_{fila}_mm_h^{fila}" for fila in range(1, 5)], [[tiempo] + fila for tiempo, fila in zip(nodos, tabla)])
    guardar_tabla("p1_diferencias_ampliadas.csv", ["t_h", "P_mm"] + [f"orden_{fila}_mm_h^{fila}" for fila in range(1, 6)], [[tiempo] + fila for tiempo, fila in zip(extendidos, tabla_extendida)])
    guardar_tabla("p1_resultados.csv", ["concepto", "valor", "unidad"], [("P(48) progresivo", evaluar_newton(nodos, tabla[0], 48), "mm"), ("P(48) regresivo", regresivo, "mm"), ("error estimado", error_estimado, "mm"), ("error real", error_real, "mm"), ("error absoluto", abs(error_real), "mm"), ("error relativo", abs(error_real)/P48_REAL*100, "%")])
    mostrar_desarrollo(nodos, tabla, estimado, tabla_extendida, producto, error_estimado, error_real)
    verificar_con_numpy(nodos, estimado)
    tiempos = [39 + fila * 15 / 150 for fila in range(151)]
    grafico.plot(tiempos, [evaluar_newton(nodos, tabla[0], tiempo) for tiempo in tiempos], label="Newton grado 4")
    grafico.scatter(nodos, [leer_lluvia()[tiempo] for tiempo in nodos], label="Nodos")
    grafico.scatter([48, 48], [estimado, P48_REAL], marker="x", label="Estimado y respaldo")
    grafico.legend()
    guardar_grafico("p1_newton.png", "Reconstrucción de la lluvia acumulada", "Tiempo (h)", "Lluvia (mm)")

if __name__ == "__main__":
    principal()
