from utilidades import lluvia, caudal, cargar_datos, guardar_tabla, guardar_grafico, plt

def derivada_central(datos, tiempo, paso):
    return (datos[tiempo + paso] - datos[tiempo - paso]) / (2 * paso)

def resolver():
    datos = lluvia()
    intensidades = [(t, derivada_central(datos, t, 3)) for t in [6, 18, 30, 54, 78]]
    adicionales = cargar_datos("lluvia_adicional.csv", "tiempo_h", "lluvia_mm")
    intensidad_horaria = derivada_central(adicionales, 78, 1)
    tasas = [(t, derivada_central(caudal(), t, 1)) for t in range(1, 8)]
    volumen_hora = max(v for _, v in intensidades) * 0.001 * 232e6
    return intensidades, intensidad_horaria, tasas, volumen_hora
