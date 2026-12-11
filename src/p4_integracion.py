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


PASO_SEGUNDOS = 86400  # 1 día en segundos, porque Q viene en m3/s
CAPACIDAD_COLBUN_MM3 = 1544  # Capacidad de Colbún en millones de m3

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
    porcentaje = exceso/CAPACIDAD_COLBUN_MM3*100
    return bloques, totales, base, exceso, porcentaje

def mostrar_desarrollo(bloques, totales, base, exceso, porcentaje):
    # Muestra el desarrollo de cada inciso para pasarlo al informe.
    datos = leer_caudal()

    print("=== P4: Volumen evacuado por el Maule (Newton-Cotes por bloques) ===")
    print(f"V = integral de Q(t) dt entre t = 0 y t = 12 días, con h = 1 día = {PASO_SEGUNDOS} s")
    print("Cada bloque da m3 (Q en m3/s por h en s); se divide por 1.000.000 para pasar a Mm3")

    # De cada regla anotamos: inciso, nombre, fórmula y orden del error
    reglas = [
        (1, "Trapecio", "h/2 * (f0 + f1)", "O(h^2)"),
        (2, "Simpson 1/3", "h/3 * (f0 + 4 f1 + f2)", "O(h^4)"),
        (3, "Simpson 3/8", "3h/8 * (f0 + 3 f1 + 3 f2 + f3)", "O(h^4)"),
        (4, "Newton-Cotes n=4", "2h/45 * (7 f0 + 32 f1 + 12 f2 + 32 f3 + 7 f4)", "O(h^6)"),
    ]
    for inciso, nombre, formula, orden_error in reglas:
        print(f"\nInciso {inciso}: {nombre}   [{formula}]   error global {orden_error}")
        lista_bloques = bloques[nombre]
        for inicio, fin, volumen in lista_bloques:
            texto_caudales = ""
            for tiempo in range(inicio, fin + 1):
                texto_caudales = texto_caudales + f"{datos[tiempo]:.4f}  "
            print(f"  bloque [{inicio}, {fin}]: f = {texto_caudales.strip()}  ->  {volumen:.4f} Mm3")
        print(f"  Suma de los {len(lista_bloques)} bloques: V = {totales[nombre]:.4f} Mm3")

    # Inciso 5:
    print("\nInciso 5: Exceso respecto de un día normal (resultado del inciso 2)")
    print(f"  sin temporal: 268.15 m3/s * 12 días * {PASO_SEGUNDOS} s / 1.000.000 = {base:.4f} Mm3")
    print(f"  exceso = {totales['Simpson 1/3']:.4f} - {base:.4f} = {exceso:.4f} Mm3")
    print(f"  porcentaje de Colbún = {exceso:.4f} / {CAPACIDAD_COLBUN_MM3} * 100 = {porcentaje:.4f} %")


def verificar_con_numpy(bloques):
    # Numpy solo sirve para revisar. Cada regla es la integral del polinomio que pasa
    # por los puntos del bloque, así que integramos ese polinomio y comparamos.
    datos = leer_caudal()
    anchos = {"Trapecio": 1, "Simpson 1/3": 2, "Simpson 3/8": 3, "Newton-Cotes n=4": 4}
    for nombre, ancho in anchos.items():
        for inicio, fin, volumen in bloques[nombre]:
            x = list(range(0, ancho + 1))  # Partimos desde 0 para simplificar
            y = []
            for desplazamiento in x:
                y.append(datos[inicio + desplazamiento])
            polinomio = np.polyfit(x, y, ancho)
            primitiva = np.polyint(polinomio)
            area_en_dias = np.polyval(primitiva, ancho) - np.polyval(primitiva, 0)
            volumen_numpy = area_en_dias * PASO_SEGUNDOS / 1e6
            assert abs(volumen - volumen_numpy) < 1e-6, f"{nombre} [{inicio}, {fin}] distinto a NumPy"
    print("\nVerificación NumPy (integral del polinomio de cada bloque): todos los bloques coinciden -> OK")


def principal():
    bloques, totales, base, exceso, porcentaje = resolver()
    mostrar_desarrollo(bloques, totales, base, exceso, porcentaje)
    verificar_con_numpy(bloques)
    print("\n--- Resumen ---")
    guardar_tabla("p4_bloques.csv", ["regla", "inicio_dias", "fin_dias", "volumen_Mm3"], [(nombre, *fila) for nombre, filas in bloques.items() for fila in filas])
    guardar_tabla("p4_volumenes.csv", ["concepto", "valor", "unidad"], [(nombre,volumen,"Mm3") for nombre,volumen in totales.items()] + [("sin temporal",base,"Mm3"),("exceso",exceso,"Mm3"),("capacidad Colbún",porcentaje,"%")])
    for nombre,volumen in totales.items():
        print(f"{nombre}: {volumen:.4f} Mm3")
    print(f"Base: {base:.4f} Mm3; exceso: {exceso:.4f} Mm3; Colbún: {porcentaje:.4f}%")
    grafico.bar(["Trapecio", "Simpson 1/3", "Simpson 3/8", "NC n=4"], list(totales.values()))
    guardar_grafico("p4_volumenes.png", "Volumen por regla de integración", "Método", "Volumen (Mm³)")

if __name__ == "__main__":
    principal()
