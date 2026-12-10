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

def main():
    intensidades, intensidad_horaria, tasas, volumen_hora = resolver()
    guardar_tabla("p3_lluvia.csv", ["t_h", "paso_h", "intensidad_mm_h"], [(t, 3, v) for t,v in intensidades] + [(78, 1, intensidad_horaria)])
    guardar_tabla("p3_caudal.csv", ["t_dias", "derivada_m3_s_por_dia"], tasas)
    guardar_tabla("p3_volumen_hora.csv", ["volumen_m3_h"], [[volumen_hora]])
    for t, v in intensidades:
        print(f"P'({t}) = {v:.4f} mm/h")
    print(f"P'(78), h=1: {intensidad_horaria:.4f} mm/h; máximo: {volumen_hora:.4f} m3/h")
    for t, v in tasas:
        print(f"Q'({t}) = {v:.4f} (m3/s)/día")
    plt.plot([t for t,v in tasas], [v for t,v in tasas], marker="o")
    plt.axhline(0, color="gray")
    guardar_grafico("p3_tasas_caudal.png", "Variación del caudal", "Tiempo (días)", "(m³/s)/día")
    plt.scatter([t for t,v in intensidades], [v for t,v in intensidades], label="h = 3 h")
    plt.scatter([78], [intensidad_horaria], marker="x", label="h = 1 h")
    plt.legend()
    guardar_grafico("p3_intensidad.png", "Intensidad de la lluvia", "Tiempo (h)", "mm/h")

if __name__ == "__main__":
    main()
