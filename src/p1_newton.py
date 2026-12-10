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

