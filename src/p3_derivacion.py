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


def derivada_central(datos, tiempo, paso):
    return (datos[tiempo + paso] - datos[tiempo - paso]) / (2 * paso)

def resolver():
    datos = leer_lluvia()
    intensidades = [(tiempo, derivada_central(datos, tiempo, 3)) for tiempo in [6, 18, 30, 54, 78]]
    datos_horarios = {77: 141.5, 79: 148.7}
    intensidad_horaria = derivada_central(datos_horarios, 78, 1)
    datos_caudal = leer_caudal()
    tasas = [(tiempo, derivada_central(datos_caudal, tiempo, 1)) for tiempo in range(1, 8)]
    volumen_hora = max(intensidad for _, intensidad in intensidades) * 0.001 * 232e6
    return intensidades, intensidad_horaria, tasas, volumen_hora

def principal():
    intensidades, intensidad_horaria, tasas, volumen_hora = resolver()
    guardar_tabla("p3_lluvia.csv", ["t_h", "paso_h", "intensidad_mm_h"], [(tiempo, 3, intensidad) for tiempo,intensidad in intensidades] + [(78, 1, intensidad_horaria)])
    guardar_tabla("p3_caudal.csv", ["t_dias", "derivada_m3_s_por_dia"], tasas)
    guardar_tabla("p3_volumen_hora.csv", ["volumen_m3_h"], [[volumen_hora]])
    for tiempo, intensidad in intensidades:
        print(f"P'({tiempo}) = {intensidad:.4f} mm/h")
    print(f"P'(78), h=1: {intensidad_horaria:.4f} mm/h; máximo: {volumen_hora:.4f} m3/h")
    for tiempo, tasa in tasas:
        print(f"Q'({tiempo}) = {tasa:.4f} (m3/s)/día")
    grafico.plot([tiempo for tiempo,tasa in tasas], [tasa for tiempo,tasa in tasas], marker="o")
    grafico.axhline(0, color="gray")
    guardar_grafico("p3_tasas_caudal.png", "Variación del caudal", "Tiempo (días)", "(m³/s)/día")
    grafico.scatter([tiempo for tiempo,intensidad in intensidades], [intensidad for tiempo,intensidad in intensidades], label="h = 3 h")
    grafico.scatter([78], [intensidad_horaria], marker="x", label="h = 1 h")
    grafico.legend()
    guardar_grafico("p3_intensidad.png", "Intensidad de la lluvia", "Tiempo (h)", "mm/h")

if __name__ == "__main__":
    principal()
