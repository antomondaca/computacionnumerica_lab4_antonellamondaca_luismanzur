from datetime import datetime, timedelta
from math import sqrt
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as grafico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)

def leer_caudal():
    with (RAIZ / "data" / "caudal_maule.csv").open(encoding="utf-8") as archivo:
        datos = {}
        for fila in csv.DictReader(archivo):
            tiempo = int(fila["tiempo_dias"])
            datos[tiempo] = float(fila["caudal_m3_s"])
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


def resolver_sistema(matriz, valores):

    cantidad = len(valores)
    ampliada = [list(map(float, fila)) + [float(valor)] for fila, valor in zip(matriz, valores)]
    for columna in range(cantidad):
        pivote = max(range(columna, cantidad), key=lambda indice: abs(ampliada[indice][columna]))
        ampliada[columna], ampliada[pivote] = ampliada[pivote], ampliada[columna]
        if abs(ampliada[columna][columna]) < 1e-12:
            raise ValueError("Sistema singular")
        for fila in range(columna + 1, cantidad):
            factor = ampliada[fila][columna] / ampliada[columna][columna]
            for indice_columna in range(columna, cantidad + 1):
                ampliada[fila][indice_columna] -= factor * ampliada[columna][indice_columna]
    solucion = [0.0] * cantidad
    for indice in range(cantidad - 1, -1, -1):
        solucion[indice] = (ampliada[indice][-1] - sum(ampliada[indice][indice_columna] * solucion[indice_columna] for indice_columna in range(indice + 1, cantidad))) / ampliada[indice][indice]
    return solucion

def vandermonde(nodos, valores):
    grado = len(nodos) - 1
    matriz = [[tiempo**potencia for potencia in range(grado, -1, -1)] for tiempo in nodos]
    return resolver_sistema(matriz, valores)

def evaluar_polinomio(coeficientes, tiempo):
    return sum(coeficiente * tiempo**(len(coeficientes)-1-indice) for indice, coeficiente in enumerate(coeficientes))

def lagrange(nodos, valores, tiempo):
    resultado = 0.0
    for indice, nodo in enumerate(nodos):
        base = 1.0
        for indice_columna, otro in enumerate(nodos):
            if indice != indice_columna:
                base *= (tiempo - otro) / (nodo - otro)
        resultado += valores[indice] * base
    return resultado

def fecha_maximo(tiempo):
    fecha = datetime(2023, 6, 22) + timedelta(days=tiempo)
    return (fecha + timedelta(seconds=30)).strftime("%Y-%m-%d %H:%M GMT")

def resolver():
    datos = leer_caudal()
    nodos = [0, 1, 2, 3]
    valores = [datos[tiempo] for tiempo in nodos]
    cubico = vandermonde(nodos, valores)
    coeficiente_cubico, coeficiente_cuadratico, coeficiente_lineal, _ = cubico
    discriminante = (2*coeficiente_cuadratico)**2 - 4*(3*coeficiente_cubico)*coeficiente_lineal
    raices = [(-2*coeficiente_cuadratico + signo*sqrt(discriminante))/(6*coeficiente_cubico) for signo in (1, -1)]
    candidatos = [tiempo for tiempo in raices if 0 <= tiempo <= 3 and 6*coeficiente_cubico*tiempo+2*coeficiente_cuadratico < 0]
    tiempo_maximo_cubico = max([0, 3] + candidatos, key=lambda tiempo: evaluar_polinomio(cubico, tiempo))
    cuadratico = vandermonde([1, 2, 3], [datos[tiempo] for tiempo in [1, 2, 3]])
    coeficiente_grado_dos, coeficiente_grado_uno, _ = cuadratico
    tiempo_maximo_cuadratico = -coeficiente_grado_uno/(2*coeficiente_grado_dos)
    return cubico, cuadratico, raices, tiempo_maximo_cubico, tiempo_maximo_cuadratico, evaluar_polinomio(cubico, 2.5), lagrange(nodos, valores, 2.5)

def mostrar_desarrollo(cubico, cuadratico, tiempo_maximo_cubico, tiempo_maximo_cuadratico):
    # Muestra el desarrollo de cada inciso para pasarlo al informe.
    datos = leer_caudal()
    nodos = [0, 1, 2, 3]

    print("=== P2: Peak de la crecida (Vandermonde y Lagrange) ===")

    # Inciso 1:
    print("\nInciso 1: Sistema de Vandermonde A * X = B, con P(t) = a3 t^3 + a2 t^2 + a1 t + a0")
    print("  cada fila de A es [t^3, t^2, t, 1] y B es el caudal Q(t) en m3/s")
    for tiempo in nodos:
        fila = [tiempo**3, tiempo**2, tiempo, 1]
        texto = "  "
        for valor in fila:
            texto = texto + f"{valor:>4}"
        print(texto + f"  |  {datos[tiempo]:>10.4f}")
    print("  Resolviendo con eliminación de Gauss (con pivoteo):")
    print(f"  a3 = {cubico[0]:.4f}, a2 = {cubico[1]:.4f}, a1 = {cubico[2]:.4f}, a0 = {cubico[3]:.4f}")

    # Inciso 2:
    print("\nInciso 2: Forma de Lagrange, P(t) = suma de Qi * Li(t), evaluada en t = 2.5")
    t = 2.5
    suma_lagrange = 0.0
    for indice in range(len(nodos)):
        # Li(t) multiplica (t - xj)/(xi - xj) para todos los nodos j distintos de i
        base = 1.0
        for otro in range(len(nodos)):
            if otro != indice:
                base = base * (t - nodos[otro]) / (nodos[indice] - nodos[otro])
        aporte = datos[nodos[indice]] * base
        suma_lagrange = suma_lagrange + aporte
        print(f"  L{indice}(2.5) = {base:.4f}; Q{indice} * L{indice} = {datos[nodos[indice]]:.4f} * {base:.4f} = {aporte:.4f}")
    valor_vandermonde = evaluar_polinomio(cubico, t)
    print(f"  Lagrange: P(2.5) = {suma_lagrange:.4f} m3/s")
    print(f"  Vandermonde: P(2.5) = {valor_vandermonde:.4f} m3/s (diferencia {abs(suma_lagrange - valor_vandermonde):.6f})")

    # Inciso 3:
    print("\nInciso 3: Peak con el polinomio de grado 3")
    a3 = cubico[0]
    a2 = cubico[1]
    a1 = cubico[2]
    # P'(t) = 3 a3 t^2 + 2 a2 t + a1, o sea una ecuación de segundo grado A t^2 + B t + C = 0
    coef_a = 3 * a3
    coef_b = 2 * a2
    coef_c = a1
    print(f"  P'(t) = {coef_a:.4f} t^2 + {coef_b:.4f} t + {coef_c:.4f} = 0")
    discriminante = coef_b**2 - 4 * coef_a * coef_c
    print(f"  discriminante = B^2 - 4AC = {discriminante:.4f}")
    raiz_elegida = None
    for signo in (1, -1):
        raiz = (-coef_b + signo * sqrt(discriminante)) / (2 * coef_a)
        segunda_derivada = 6 * a3 * raiz + 2 * a2  # Si da negativo, es un máximo
        dentro_del_evento = 0 <= raiz <= 3
        if segunda_derivada < 0:
            tipo = "máximo"
        else:
            tipo = "mínimo"
        print(f"  raíz t = {raiz:.4f} días: P''(t) = {segunda_derivada:.4f} -> {tipo}; dentro de [0, 3]: {dentro_del_evento}")
        if dentro_del_evento and segunda_derivada < 0:
            raiz_elegida = raiz
    if raiz_elegida is None:
        print("  Ninguna raíz sirve: el máximo estaría en un extremo del intervalo.")
    else:
        print(f"  Raíz con sentido físico: t* = {raiz_elegida:.4f} días (la otra cae fuera del temporal o es un mínimo)")
        assert abs(raiz_elegida - tiempo_maximo_cubico) < 1e-9
    caudal_cubico = evaluar_polinomio(cubico, tiempo_maximo_cubico)
    print(f"  Q máximo = P({tiempo_maximo_cubico:.4f}) = {caudal_cubico:.4f} m3/s")
    print(f"  Fecha y hora: 22 jun 00:00 + {tiempo_maximo_cubico:.4f} días = {fecha_maximo(tiempo_maximo_cubico)}")

    # Inciso 4:
    print("\nInciso 4: Peak con el polinomio de grado 2 (nodos 1, 2, 3)")
    b2 = cuadratico[0]
    b1 = cuadratico[1]
    b0 = cuadratico[2]
    # ponemos el signo aparte para que no salga "+ -906.8600"
    signo_b1 = "+" if b1 >= 0 else "-"
    signo_b0 = "+" if b0 >= 0 else "-"
    print(f"  P(t) = {b2:.4f} t^2 {signo_b1} {abs(b1):.4f} t {signo_b0} {abs(b0):.4f}")
    print(f"  P'(t) = 2 ({b2:.4f}) t + {b1:.4f} = 0  ->  t* = -b1 / (2 b2) = {-b1:.4f} / {2 * b2:.4f} = {tiempo_maximo_cuadratico:.4f} días")
    caudal_cuadratico = evaluar_polinomio(cuadratico, tiempo_maximo_cuadratico)
    print(f"  Q máximo = {caudal_cuadratico:.4f} m3/s; fecha y hora: {fecha_maximo(tiempo_maximo_cuadratico)}")
    diferencia_horas = (tiempo_maximo_cubico - tiempo_maximo_cuadratico) * 24
    print(f"  Diferencia entre ambos peaks: {diferencia_horas:.4f} h y {caudal_cubico - caudal_cuadratico:.4f} m3/s")

    # Si el peak queda entre los nodos es interpolación, si queda fuera es extrapolación
    for nombre, tiempo, primer_nodo, ultimo_nodo in [("grado 3", tiempo_maximo_cubico, 0, 3), ("grado 2", tiempo_maximo_cuadratico, 1, 3)]:
        if primer_nodo <= tiempo <= ultimo_nodo:
            clase = "interpolación"
        else:
            clase = "extrapolación"
        print(f"  Peak de {nombre}: t* = {tiempo:.4f} en [{primer_nodo}, {ultimo_nodo}] -> {clase}")


def verificar_con_numpy(cubico, cuadratico, tiempo_maximo_cubico):
    # Numpy solo sirve para revisar. Los resultados salen de nuestro Gauss, Lagrange y derivadas.
    datos = leer_caudal()
    nodos = [0, 1, 2, 3]
    valores = []
    for tiempo in nodos:
        valores.append(datos[tiempo])

    # 1.- El mismo sistema resuelto con Numpy
    matriz = np.vander(nodos, 4)  # Columnas: t^3, t^2, t, 1
    solucion = np.linalg.solve(matriz, valores)
    for propio, de_numpy in zip(cubico, solucion):
        assert abs(propio - de_numpy) < 1e-6, "coeficientes cúbicos distintos a NumPy"

    # 2.- El polinomio de grado 2 con polyfit
    ajuste = np.polyfit([1, 2, 3], [datos[1], datos[2], datos[3]], 2)
    for propio, de_numpy in zip(cuadratico, ajuste):
        assert abs(propio - de_numpy) < 1e-6, "coeficientes cuadráticos distintos a NumPy"

    # 3.- Las raíces de P'(t) con np.roots, la nuestra tiene que ser una de ellas
    raices_numpy = np.roots(np.polyder(cubico))
    assert min(abs(raices_numpy - tiempo_maximo_cubico)) < 1e-6, "peak distinto a NumPy"
    print("\nVerificación NumPy (solve, polyfit y roots): coeficientes y peak coinciden -> OK")


def principal():
    cubico, cuadratico, raices, tiempo_maximo_cubico, tiempo_maximo_cuadratico, valor, valor_lagrange = resolver()
    mostrar_desarrollo(cubico, cuadratico, tiempo_maximo_cubico, tiempo_maximo_cuadratico)
    verificar_con_numpy(cubico, cuadratico, tiempo_maximo_cubico)
    print("\n--- Resumen ---")
    print(f"Vandermonde(2.5) = {valor:.4f} m3/s; Lagrange = {valor_lagrange:.4f} m3/s")
    filas = []
    for grado, coeficientes, tiempo in [(3, cubico, tiempo_maximo_cubico), (2, cuadratico, tiempo_maximo_cuadratico)]:
        caudal_maximo = evaluar_polinomio(coeficientes, tiempo)
        filas.append([grado, tiempo, caudal_maximo, fecha_maximo(tiempo)])
        print(f"Grado {grado}: t = {tiempo:.4f} días; Q = {caudal_maximo:.4f} m3/s; {fecha_maximo(tiempo)}")
        inicio = 0 if grado == 3 else 1
        tiempos = [inicio + indice*(3-inicio)/150 for indice in range(151)]
        grafico.plot(tiempos, [evaluar_polinomio(coeficientes, tiempo) for tiempo in tiempos], label=f"Grado {grado}")
        grafico.scatter([tiempo], [caudal_maximo], marker="x")
    guardar_tabla("p2_peaks.csv", ["grado", "t_dias", "caudal_m3_s", "fecha_GMT"], filas)
    guardar_tabla("p2_coeficientes.csv", ["grado_polinomio", "potencia", "coeficiente"], [(grado, grado-indice, coeficiente) for grado, coeficientes in [(3, cubico), (2, cuadratico)] for indice,coeficiente in enumerate(coeficientes)])
    guardar_tabla("p2_verificacion.csv", ["metodo", "t_dias", "caudal_m3_s"], [("Vandermonde", 2.5, valor), ("Lagrange", 2.5, valor_lagrange)])
    grafico.scatter(range(4), [leer_caudal()[tiempo] for tiempo in range(4)], label="Promedios diarios")
    grafico.legend()
    guardar_grafico("p2_peaks.png", "Estimación del máximo de la crecida", "Tiempo (días)", "Caudal (m³/s)")

if __name__ == "__main__":
    principal()
