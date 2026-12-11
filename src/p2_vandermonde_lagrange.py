from datetime import datetime, timedelta
from math import sqrt
from pathlib import Path
import csv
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

def principal():
    cubico, cuadratico, raices, tiempo_maximo_cubico, tiempo_maximo_cuadratico, valor, valor_lagrange = resolver()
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
