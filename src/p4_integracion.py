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


PASO_SEGUNDOS = 86400

def trapecio(valores, paso):
    return paso/2 * (valores[0] + valores[1])

def simpson(valores, paso):
    return paso/3 * (valores[0] + 4*valores[1] + valores[2])

def simpson_38(valores, paso):
    return 3*paso/8 * (valores[0] + 3*valores[1] + 3*valores[2] + valores[3])

def newton_cotes_4(valores, paso):
    return 2*paso/45 * (7*valores[0] + 32*valores[1] + 12*valores[2] + 32*valores[3] + 7*valores[4])

def integrar_por_bloques(datos, regla, ancho):
    return [(inicio, inicio+ancho, regla([datos[tiempo] for tiempo in range(inicio, inicio+ancho+1)], PASO_SEGUNDOS)/1e6)
            for inicio in range(0, 12, ancho)]

def resolver():
    datos = leer_caudal()
    bloques = {nombre: integrar_por_bloques(datos, regla, ancho) for nombre, regla, ancho in [
        ("Trapecio", trapecio, 1), ("Simpson 1/3", simpson, 2), ("Simpson 3/8", simpson_38, 3), ("Newton-Cotes n=4", newton_cotes_4, 4)]}
    totales = {nombre: sum(volumen for _,_,volumen in filas) for nombre, filas in bloques.items()}
    base = datos[-1]*12*PASO_SEGUNDOS/1e6
    exceso = totales["Simpson 1/3"] - base
    porcentaje = exceso/1544*100
    return bloques, totales, base, exceso, porcentaje

def principal():
    bloques, totales, base, exceso, porcentaje = resolver()
    guardar_tabla("p4_bloques.csv", ["regla", "inicio_dias", "fin_dias", "volumen_Mm3"], [(nombre, *fila) for nombre, filas in bloques.items() for fila in filas])
    guardar_tabla("p4_volumenes.csv", ["concepto", "valor", "unidad"], [(nombre,volumen,"Mm3") for nombre,volumen in totales.items()] + [("sin temporal",base,"Mm3"),("exceso",exceso,"Mm3"),("capacidad Colbún",porcentaje,"%")])
    for nombre,volumen in totales.items():
        print(f"{nombre}: {volumen:.4f} Mm3")
    print(f"Base: {base:.4f} Mm3; exceso: {exceso:.4f} Mm3; Colbún: {porcentaje:.4f}%")
    grafico.bar(["Trapecio", "Simpson 1/3", "Simpson 3/8", "NC n=4"], list(totales.values()))
    guardar_grafico("p4_volumenes.png", "Volumen por regla de integración", "Método", "Volumen (Mm³)")

if __name__ == "__main__":
    principal()
