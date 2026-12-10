from utilidades import lluvia, guardar_tabla, guardar_grafico, plt

def diferencias_divididas(nodos, valores):
    cantidad = len(nodos)
    tabla = [[None] * cantidad for _ in nodos]
    for i, valor in enumerate(valores):
        tabla[i][0] = valor
    for orden in range(1, cantidad):
        for i in range(cantidad - orden):
            tabla[i][orden] = (tabla[i + 1][orden - 1] - tabla[i][orden - 1]) / (nodos[i + orden] - nodos[i])
    return tabla

def evaluar_newton(nodos, coeficientes, tiempo):
    resultado = coeficientes[0]
    producto = 1.0
    for orden in range(1, len(coeficientes)):
        producto *= tiempo - nodos[orden - 1]
        resultado += coeficientes[orden] * producto
    return resultado

def resolver():
    datos = lluvia()
    nodos = [39, 42, 45, 51, 54]
    tabla = diferencias_divididas(nodos, [datos[t] for t in nodos])
    progresivo = evaluar_newton(nodos, tabla[0], 48)
    inversos = nodos[::-1]
    regresivo = evaluar_newton(inversos, diferencias_divididas(inversos, [datos[t] for t in inversos])[0], 48)
    # 48 h está más cerca de 54 h: usamos el resultado regresivo.
    estimado = regresivo
    assert abs(progresivo - regresivo) < 1e-10
    extendidos = nodos + [57]
    tabla_extendida = diferencias_divididas(extendidos, [datos[t] for t in extendidos])
    producto = 1
    for nodo in nodos:
        producto *= 48 - nodo
    error_estimado = tabla_extendida[0][5] * producto
    error_real = 82.4 - estimado
    return nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real

def main():
    nodos, tabla, estimado, regresivo, extendidos, tabla_extendida, producto, error_estimado, error_real = resolver()
    guardar_tabla("p1_diferencias.csv", ["t_h", "P_mm"] + [f"orden_{i}_mm_h^{i}" for i in range(1, 5)], [[t] + fila for t, fila in zip(nodos, tabla)])
    guardar_tabla("p1_diferencias_ampliadas.csv", ["t_h", "P_mm"] + [f"orden_{i}_mm_h^{i}" for i in range(1, 6)], [[t] + fila for t, fila in zip(extendidos, tabla_extendida)])
    guardar_tabla("p1_resultados.csv", ["concepto", "valor", "unidad"], [("P(48) progresivo", evaluar_newton(nodos, tabla[0], 48), "mm"), ("P(48) regresivo", regresivo, "mm"), ("error estimado", error_estimado, "mm"), ("error real", error_real, "mm"), ("error absoluto", abs(error_real), "mm"), ("error relativo", abs(error_real)/82.4*100, "%")])
    print(f"P(48) = {estimado:.4f} mm; regresivo = {regresivo:.4f} mm")
    print(f"Error estimado = {error_estimado:.4f} mm; real = {error_real:.4f} mm; relativo = {abs(error_real)/82.4*100:.4f}%")
    tiempos = [39 + i * 15 / 150 for i in range(151)]
    plt.plot(tiempos, [evaluar_newton(nodos, tabla[0], t) for t in tiempos], label="Newton grado 4")
    plt.scatter(nodos, [lluvia()[t] for t in nodos], label="Nodos")
    plt.scatter([48, 48], [estimado, 82.4], marker="x", label="Estimado y respaldo")
    plt.legend()
    guardar_grafico("p1_newton.png", "Reconstrucción de la lluvia acumulada", "Tiempo (h)", "Lluvia (mm)")

if __name__ == "__main__":
    main()
