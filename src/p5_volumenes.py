from p1_newton import resolver as resolver_newton, P48_REAL
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as grafico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)

AREA_TALCA_KM2 = 232  # Superficie de Talca
VOLUMEN_PISCINA_M3 = 2500  # Una piscina olímpica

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

def resolver():
    datos = leer_lluvia()
    estimado = resolver_newton()[2]
    real = P48_REAL
    volumen = (datos[96] - datos[0]) * 0.001 * AREA_TALCA_KM2 * 1e6
    piscinas = volumen / VOLUMEN_PISCINA_M3
    dias = [("23 junio", estimado-datos[24], real-datos[24]), ("24 junio", datos[72]-estimado, datos[72]-real)]
    return volumen, piscinas, dias

def mostrar_desarrollo(volumen, piscinas, dias):
    # Muestra el desarrollo de cada inciso para pasarlo al informe.
    lluvia = leer_lluvia()
    estimado = resolver_newton()[2]  # El P(48) que sacamos en la pregunta 1

    print("=== P5: Volumen llovido sobre Talca y análisis crítico ===")

    # Inciso 1:
    print("\nInciso 1: Volumen total en 4 días")
    area_m2 = AREA_TALCA_KM2 * 1e6  # 1 km2 = 1.000.000 m2
    print(f"  área = {AREA_TALCA_KM2} km2 * 1.000.000 = {area_m2:.0f} m2")
    print(f"  lluvia total = P(96) - P(0) = {lluvia[96]:.4f} - {lluvia[0]:.4f} = {lluvia[96] - lluvia[0]:.4f} mm = {(lluvia[96] - lluvia[0]) * 0.001:.4f} m")
    print(f"  volumen = {(lluvia[96] - lluvia[0]) * 0.001:.4f} m * {area_m2:.0f} m2 = {volumen:.4f} m3")
    print(f"  piscinas olímpicas = {volumen:.4f} / {VOLUMEN_PISCINA_M3} = {piscinas:.4f}")

    # Inciso 2:
    print("\nInciso 2: Lluvia del 23 y del 24 de junio")
    print(f"  23 de junio = P(48) - P(24); 24 de junio = P(72) - P(48)")
    for fecha, lluvia_estimada, lluvia_real in dias:
        print(f"  {fecha}: con P(48) estimado = {lluvia_estimada:.4f} mm; con P(48) real = {lluvia_real:.4f} mm; cambia {lluvia_real - lluvia_estimada:.4f} mm")
    suma_estimada = dias[0][1] + dias[1][1]
    suma_real = dias[0][2] + dias[1][2]
    print(f"  Suma de los dos días: estimada {suma_estimada:.4f} mm, real {suma_real:.4f} mm (el cambio de un día se compensa con el otro)")

    # Inciso 3:
    print("\nInciso 3: P(96) - P(0) como suma de incrementos (idea del Teorema Fundamental)")
    lluvia_completa = dict(lluvia)
    lluvia_completa[48] = estimado  # Ponemos el dato que faltaba
    suma_incrementos = 0.0
    for tiempo in range(0, 96, 3):
        incremento = lluvia_completa[tiempo + 3] - lluvia_completa[tiempo]
        suma_incrementos = suma_incrementos + incremento
    print(f"  suma de los 32 incrementos P(t + 3) - P(t) = {suma_incrementos:.4f} mm")
    print(f"  P(96) - P(0) = {lluvia[96] - lluvia[0]:.4f} mm (son iguales: los términos intermedios se cancelan)")
    assert abs(suma_incrementos - (lluvia[96] - lluvia[0])) < 1e-9


def principal():
    volumen, piscinas, dias = resolver()
    mostrar_desarrollo(volumen, piscinas, dias)
    print("\n--- Resumen ---")
    guardar_tabla("p5_volumen.csv", ["concepto", "valor", "unidad"], [("volumen total",volumen,"m3"),("piscinas olímpicas",piscinas,"piscinas")])
    guardar_tabla("p5_lluvia_diaria.csv", ["fecha", "estimado_mm", "real_mm", "cambio_real_menos_estimado_mm"], [(fecha,lluvia_estimada,lluvia_real,lluvia_real-lluvia_estimada) for fecha,lluvia_estimada,lluvia_real in dias])
    print(f"P(96) - P(0) = {leer_lluvia()[96] - leer_lluvia()[0]:.4f} mm")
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
