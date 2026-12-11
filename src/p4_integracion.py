from utilidades import caudal, guardar_tabla, guardar_grafico, plt
PASO_SEGUNDOS = 86400

def trapecio(valores, h):
    return h/2 * (valores[0] + valores[1])

def simpson(valores, h):
    return h/3 * (valores[0] + 4*valores[1] + valores[2])

def simpson_38(valores, h):
    return 3*h/8 * (valores[0] + 3*valores[1] + 3*valores[2] + valores[3])

def newton_cotes_4(valores, h):
    return 2*h/45 * (7*valores[0] + 32*valores[1] + 12*valores[2] + 32*valores[3] + 7*valores[4])

def integrar_por_bloques(datos, regla, ancho):
    return [(inicio, inicio+ancho, regla([datos[t] for t in range(inicio, inicio+ancho+1)], PASO_SEGUNDOS)/1e6) for inicio in range(0, 12, ancho)]

def resolver():
    datos = caudal()
    bloques = {nombre: integrar_por_bloques(datos, regla, ancho) for nombre, regla, ancho in [("Trapecio", trapecio, 1), ("Simpson 1/3", simpson, 2), ("Simpson 3/8", simpson_38, 3), ("Newton-Cotes n=4", newton_cotes_4, 4)]}
    totales = {nombre: sum(v for _,_,v in filas) for nombre, filas in bloques.items()}
    base = datos[-1]*12*PASO_SEGUNDOS/1e6
    exceso = totales["Simpson 1/3"] - base
    porcentaje = exceso/1544*100
    return bloques, totales, base, exceso, porcentaje

def main():
    bloques, totales, base, exceso, porcentaje = resolver()
    guardar_tabla("p4_bloques.csv", ["regla", "inicio_dias", "fin_dias", "volumen_Mm3"], [(nombre, *fila) for nombre, filas in bloques.items() for fila in filas])
    guardar_tabla("p4_volumenes.csv", ["concepto", "valor", "unidad"], [(nombre,v,"Mm3") for nombre,v in totales.items()] + [("sin temporal",base,"Mm3"),("exceso",exceso,"Mm3"),("capacidad Colbún",porcentaje,"%")])
    for nombre,v in totales.items():
        print(f"{nombre}: {v:.4f} Mm3")
    print(f"Base: {base:.4f} Mm3; exceso: {exceso:.4f} Mm3; Colbún: {porcentaje:.4f}%")
    plt.bar(["Trapecio", "Simpson 1/3", "Simpson 3/8", "NC n=4"], list(totales.values()))
    guardar_grafico("p4_volumenes.png", "Volumen por regla de integración", "Método", "Volumen (Mm³)")

   
if __name__ == "__main__":
    main()