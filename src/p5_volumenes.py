from p1_newton import resolver as resolver_newton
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


def guardar_grafico(nombre, titulo, eje_horixzontal, eje_vertical):
    grafico.title(titulo)
    grafico.xlabel(eje_horixzontal)
    grafico.ylabel(eje_vertical)
    grafico.grid(alpha=0.25)
    grafico.tight_layout()
    grafico.savefig(RESULTADOS / nombre, dpi=150)
    grafico.close()

def resolver():
    datos = leer_lluvia()
    estimado = resolver_newton()[2]
    real = 82.4
    volumen = (datos[96] - datos[0]) * 0.001 * 232e6
    piscinas = volumen / 2500
    dias = [("23 junio", estimado-datos[24], real-datos[24]), ("24 junio", datos[72]-estimado, datos[72]-real)]
    return volumen, piscinas, dias

def principal():
    volumen, piscinas, dias = resolver()
    guardar_tabla("p5_volumen.csv", ["concepto", "valor", "unidad"], [("volumen total",volumen,"m3"),("piscinas olímpicas",piscinas,"piscinas")])
    guardar_tabla("p5_lluvia_diaria.csv", ["fecha", "estimado_mm", "real_mm", "cambio_real_menos_estimado_mm"], [(fecha,lluvia_estimada,lluvia_real,lluvia_real-lluvia_estimada) for fecha,lluvia_estimada,lluvia_real in dias])
    print(f"Volumen = {volumen:.4f} m3; piscinas = {piscinas:.4f}")
    for fecha,lluvia_estimada,lluvia_real in dias:
        print(f"{fecha}: estimado {lluvia_estimada:.4f} mm; real {lluvia_real:.4f} mm; cambio {lluvia_real-lluvia_estimada:.4f} mm")
    grafico.bar([0,1], [lluvia_estimada for _,lluvia_estimada,_ in dias], width=0.35, label="Estimado")
    grafico.bar([0.35,1.35], [lluvia_real for _,_,lluvia_real in dias], width=0.35, label="Respaldo")
    grafico.xticks([0.175,1.175], [fecha for fecha,_,_ in dias])
    grafico.legend()
    guardar_grafico("p5_lluvia_diaria.png", "Lluvia diaria estimada y real", "Fecha", "Lluvia (mm)")


if __name__ == "__main__":
    principal()
