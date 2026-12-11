# Laboratorio 4 — Sistema frontal de junio 2023 en el Maule

**Estudiantes:** Antonella Mondaca y Luis Manzur · **Sección:** 2
Computación Numérica, UCM.

## Descripción

Analizamos el sistema frontal de junio 2023 con métodos numéricos implementados a mano:

- Interpolación de Newton (P1)
- Vandermonde y Lagrange (P2)
- Diferenciación numérica (P3)
- Integración de Newton-Cotes (P4)
- Volúmenes de lluvia sobre Talca (P5)

Datos (de modelos, no de estaciones):

- `data/lluvia_talca.csv`: lluvia acumulada en Talca (ERA5), en mm, cada 3 h desde el 22 de junio de 2023.
- `data/caudal_maule.csv`: caudal medio diario del Maule (GloFAS), en m³/s.

## Estructura

```
.
├── README.md
├── informe.md            # informe con el desarrollo de P1 a P5
├── requirements.txt      # numpy, matplotlib
├── data/                 # los 2 CSV de entrada
├── src/                  # un script por pregunta
│   ├── p1_newton.py
│   ├── p2_vandermonde_lagrange.py
│   ├── p3_derivacion.py
│   ├── p4_integracion.py
│   └── p5_volumenes.py
└── results/              # tablas (CSV) y gráficos (PNG) que generan los scripts
```

## Cómo ejecutar

Python 3.13 (probado con 3.13.17). En Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONUTF8=1   # para ver bien las tildes
```

Un comando por script (desde la carpeta del repositorio):

```powershell
python src/p1_newton.py
python src/p2_vandermonde_lagrange.py
python src/p3_derivacion.py
python src/p4_integracion.py
python src/p5_volumenes.py
```

Cada script imprime el desarrollo por inciso y guarda sus tablas y gráficos en `results/`.
`p5_volumenes.py` usa `p1_newton.py`, así que ambos deben estar en `src/`.

## Herramientas de IA

- **Claude**: Ocupado para ordenar el repositorio, estructurar los scripts y sus impresiones, armar el entorno virtual, armar la estructura del informe y rellenar tablas, y verificar al final. Los detalles están en el informe, en "Uso de IA" y "Prompts utilizados".
