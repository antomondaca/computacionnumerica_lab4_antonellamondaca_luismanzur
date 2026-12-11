from datetime import datetime, timedelta
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as grafico

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "results"
RESULTADOS.mkdir(exist_ok=True)

# Datos que no están en los CSV (salen del registro horario del enunciado)
P_77 = 141.5  # mm a las 05:00 del 25 de junio (t = 77 h)
P_79 = 148.7  # mm a las 07:00 del 25 de junio (t = 79 h)
AREA_TALCA_M2 = 232e6  # 232 km2 pasados a m2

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
    datos_horarios = {77: P_77, 79: P_79}
    intensidad_horaria = derivada_central(datos_horarios, 78, 1)
    datos_caudal = leer_caudal()
    tasas = [(tiempo, derivada_central(datos_caudal, tiempo, 1)) for tiempo in range(1, 8)]
    volumen_hora = max(intensidad for _, intensidad in intensidades) * 0.001 * AREA_TALCA_M2
    return intensidades, intensidad_horaria, tasas, volumen_hora

def mostrar_desarrollo(intensidades, intensidad_horaria, tasas, volumen_hora):
    # Muestra el desarrollo de cada inciso para pasarlo al informe.
    lluvia = leer_lluvia()
    caudal = leer_caudal()
    inicio_evento = datetime(2023, 6, 22, 0, 0)  # Aquí parte la tabla (t = 0 h)

    print("=== P3: Tasas de variación (diferencias centrales de 3 puntos) ===")
    print("Fórmula: f'(t) = [f(t + h) - f(t - h)] / (2 h)")

    # Inciso 1:
    print("\nInciso 1: Intensidad P'(t) con h = 3 h")
    mayor_intensidad = None
    instante_mayor = None
    for tiempo, intensidad in intensidades:
        antes = lluvia[tiempo - 3]
        despues = lluvia[tiempo + 3]
        print(f"  P'({tiempo}) = ({despues:.4f} - {antes:.4f}) / (2 * 3) = {intensidad:.4f} mm/h")
        # Guardamos la intensidad más alta y a qué hora pasó
        if mayor_intensidad is None or intensidad > mayor_intensidad:
            mayor_intensidad = intensidad
            instante_mayor = tiempo
    momento = inicio_evento + timedelta(hours=instante_mayor)
    print(f"  Lluvia más intensa: {mayor_intensidad:.4f} mm/h en t = {instante_mayor} h ({momento.strftime('%d-%m-%Y %H:%M')})")

    # Inciso 2:
    print("\nInciso 2: P'(78) con h = 1 h")
    print(f"  P'(78) = ({P_79:.4f} - {P_77:.4f}) / (2 * 1) = {intensidad_horaria:.4f} mm/h")
    print(f"  Con h = 3 h daba (P(81) - P(75)) / 6 = ({lluvia[81]:.4f} - {lluvia[75]:.4f}) / 6 = {(lluvia[81] - lluvia[75]) / 6:.4f} mm/h")
    print(f"  Diferencia entre ambos pasos: {abs((lluvia[81] - lluvia[75]) / 6 - intensidad_horaria):.4f} mm/h")
    print(f"  Entre t = 75 y t = 78 la lluvia sube {lluvia[78] - lluvia[75]:.4f} mm en solo 3 h: con h = 3 el promedio abarca 6 h y suaviza ese salto")

    # Inciso 3:
    print("\nInciso 3: Volumen por hora sobre Talca")
    print(f"  1 mm = 0.001 m; área = 232 km2 = {AREA_TALCA_M2:.0f} m2")
    print(f"  volumen = {mayor_intensidad:.4f} mm/h * 0.001 m/mm * {AREA_TALCA_M2:.0f} m2 = {volumen_hora:.4f} m3/h")

    # Inciso 4:
    print("\nInciso 4: Q'(t) con h = 1 día")
    dia_sube_mas = None
    sube_mas = None
    dia_baja_mas = None
    baja_mas = None
    for tiempo, tasa in tasas:
        antes = caudal[tiempo - 1]
        despues = caudal[tiempo + 1]
        print(f"  Q'({tiempo}) = ({despues:.4f} - {antes:.4f}) / (2 * 1) = {tasa:.4f} (m3/s)/día")
        if sube_mas is None or tasa > sube_mas:
            sube_mas = tasa
            dia_sube_mas = tiempo
        if baja_mas is None or tasa < baja_mas:
            baja_mas = tasa
            dia_baja_mas = tiempo
    print(f"  Subió más rápido el día t = {dia_sube_mas}: {sube_mas:.4f} (m3/s)/día")
    print(f"  Bajó más rápido el día t = {dia_baja_mas}: {baja_mas:.4f} (m3/s)/día")

    # Buscamos entre qué dos días seguidos Q' pasa de positivo a negativo
    for indice in range(len(tasas) - 1):
        dia_a, tasa_a = tasas[indice]
        dia_b, tasa_b = tasas[indice + 1]
        if tasa_a > 0 and tasa_b < 0:
            print(f"  Q' cambia de signo entre t = {dia_a} y t = {dia_b} ({tasa_a:.4f} -> {tasa_b:.4f})")
            # Dónde Q' llegaría a cero si uniéramos los dos puntos con una recta (ahí está el peak)
            cruce = dia_a + tasa_a / (tasa_a - tasa_b)
            print(f"  Cruce aproximado de Q' por cero (interpolación lineal): t = {cruce:.4f} días")


def verificar_con_numpy(intensidades, intensidad_horaria, tasas):
    # Numpy solo sirve para revisar. Las derivadas son las de derivada_central.
    # np.gradient hace lo mismo (diferencias centrales) en los puntos del medio.
    lluvia = leer_lluvia()
    tiempos_lluvia = list(range(0, 97, 3))
    valores_lluvia = []
    for tiempo in tiempos_lluvia:
        if lluvia[tiempo] is None:
            valores_lluvia.append(np.nan)  # El dato perdido (t = 48) no se usa en estos puntos
        else:
            valores_lluvia.append(lluvia[tiempo])
    derivada_numpy = np.gradient(np.array(valores_lluvia), 3)
    for tiempo, intensidad in intensidades:
        de_numpy = derivada_numpy[tiempos_lluvia.index(tiempo)]
        assert abs(intensidad - de_numpy) < 1e-9, f"P'({tiempo}) distinto a NumPy"

    caudal = leer_caudal()
    tiempos_caudal = list(range(-7, 24))
    valores_caudal = []
    for tiempo in tiempos_caudal:
        valores_caudal.append(caudal[tiempo])
    derivada_caudal = np.gradient(np.array(valores_caudal), 1)
    for tiempo, tasa in tasas:
        de_numpy = derivada_caudal[tiempos_caudal.index(tiempo)]
        assert abs(tasa - de_numpy) < 1e-9, f"Q'({tiempo}) distinto a NumPy"

    de_numpy = (P_79 - P_77) / 2
    assert abs(intensidad_horaria - de_numpy) < 1e-9
    print("\nVerificación NumPy (np.gradient): las derivadas de lluvia y caudal coinciden -> OK")


def principal():
    intensidades, intensidad_horaria, tasas, volumen_hora = resolver()
    mostrar_desarrollo(intensidades, intensidad_horaria, tasas, volumen_hora)
    verificar_con_numpy(intensidades, intensidad_horaria, tasas)
    print("\n--- Resumen ---")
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
