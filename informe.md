# Laboratorio 4 — Sistema frontal de junio 2023 en el Maule

Estudiantes: Luis Manzur (RUT 22.120.115-9) y Antonella Mondaca (RUT 21.886.425-2) · Sección: 2

## Datos

Trabajamos con la lluvia acumulada en Talca P(t) en mm, medida cada 3 h desde el 22 de junio de 2023 a las 00:00 (t = 0 h), y con el caudal medio diario del Maule, Q(t) en m³/s, donde t = 0 es el 22 de junio (fechas GMT). Los datos vienen de modelos (ERA5 y GloFAS), no de una estación, así que hay que tomarlos con cuidado.

- Tabla 1 (lluvia): Reanálisis ERA5 para el punto más cercano a Talca (−35,40; −71,68), descargado de la API histórica de Open-Meteo y acumulado desde el 22 de junio a las 00:00. Es una estimación de modelo, no la lectura de una estación DMC.
- Tabla 2 (caudal): Caudal medio diario modelado por GloFAS para el cauce del Maule cerca de Constitución (−35,375; −72,325), desde la API de crecidas de Open-Meteo. Fechas en GMT.
- Superficie de Talca (232 km²): Reporte Comunal BCN. Capacidad de Colbún (1.544 Mm³): Boletín hidrometeorológico DGA.

El dato P(48) se perdió, y lo estimamos en la pregunta 1.

Constantes: 1 día = 86.400 s, 1 mm = 0,001 m³/m², Talca = 232 km² = 232·10⁶ m², piscina olímpica = 2.500 m³, Colbún = 1.544 Mm³, 1 Mm³ = 10⁶ m³. Todo va con 4 decimales y unidades.

---

## Pregunta 1 — Recuperar el dato perdido (interpolación de Newton) · 14 puntos

#### Enunciado: El sensor de Talca no registró la lluvia acumulada a las 00:00 del 24 de junio (t = 48). Hay que reconstruirla con un polinomio de Newton de grado 4.

### 1.1 Diferencias divididas

#### Enunciado: Con los 5 nodos S = 39, 42, 45, 51, 54 h de la Tabla 1, construya la tabla de diferencias divididas hasta orden 4. Observe que los nodos no son equiespaciados. (4 pts)

Usamos f[xᵢ,…,xᵢ₊ₖ] = (f[xᵢ₊₁,…,xᵢ₊ₖ] − f[xᵢ,…,xᵢ₊ₖ₋₁]) / (xᵢ₊ₖ − xᵢ). Por ejemplo f[39,42] = (77,1 − 74,4) / (42 − 39) = 0,9000 mm/h. Las diferencias de orden 2, 3 y 4 tienen unidades mm/h², mm/h³ y mm/h⁴.

| t [h] | P [mm]  | orden 1 | orden 2  | orden 3  | orden 4  |
| ----- | ------- | ------- | -------- | -------- | -------- |
| 39    | 74,4000 | 0,9000  | −0,0778 | 0,0213   | −0,0024 |
| 42    | 77,1000 | 0,4333  | 0,1778   | −0,0145 |          |
| 45    | 78,4000 | 2,0333  | 0,0037   |          |          |
| 51    | 90,6000 | 2,0667  |          |          |          |
| 54    | 96,8000 |         |          |          |          |

Se nota que las pendientes de orden 1 no son parejas, ya que pasan de 0,43 a 2,03 mm/h, o sea que la lluvia no fue constante. Esto nos sirve para más adelante en la pregunta 1.4.

### 1.2 Fórmula y P(48)

#### Enunciado: Decida si t = 48 está más cerca de x₀ o de x₄, escriba N(t) con la fórmula de Newton que corresponda y estime P(48). ¿Cambiaría el resultado si usara la otra fórmula? Justifique. (4 pts)

t = 48 está a 9 h de x₀ = 39 y a 6 h de x₄ = 54, así que está más cerca del final y usamos la fórmula regresiva:

N(t) = 96,8000 + 2,0667(t−54) + 0,0037(t−54)(t−51) − 0,0145(t−54)(t−51)(t−45) − 0,0024(t−54)(t−51)(t−45)(t−42)

Con t = 48:

N(48) = 96,8000 + 2,0667(−6) + 0,0037(−6)(−3) − 0,0145(−6)(−3)(3) − 0,0024(−6)(−3)(3)(6)
= 96,8000 − 12,4000 + 0,0667 − 0,7833 − 0,7733 = 82,9100 (se usan los coeficientes sin redondear; con los de 4 decimales de la tabla el último término sale −0,7776 y el total 82,9058, solo por redondeo).

P(48) ≈ 82,9100 mm.

Con la progresiva da lo mismo: N(48) = 74,4000 + 0,9000(9) − 0,0778(9)(6) + 0,0213(9)(6)(3) − 0,0024(9)(6)(3)(−3) = 74,4000 + 8,1000 − 4,2000 + 3,4500 + 1,1600 = 82,9100 mm. Es el mismo polinomio de grado 4 que pasa por los 5 puntos, solo que escrito de otra forma, así que no cambia el resultado. Elegimos la regresiva porque t = 48 está más cerca de x₄ y esa forma parte de los nodos más cercanos al punto buscado (54, 51, 45), que son los que más pesan en la estimación.

### 1.3 Error con el nodo t = 57 h

#### Enunciado: Agregue el nodo t = 57 y use el término f[x₀, …, x₅](t − x₀)⋯(t − x₄) para estimar el error cometido en P(48). (3 pts)

Agregamos el punto (57 h, 102,2 mm) y sacamos la diferencia dividida de orden 5: f[39,42,45,51,54,57] = 0,00017147 mm/h⁵. El error se estima con

E(48) ≈ f[x₀,…,x₅] · (48−39)(48−42)(48−45)(48−51)(48−54) = 0,00017147 · (9)(6)(3)(−3)(−6) = 0,00017147 · 2.916

E_estimado(48) = +0,5000 mm

### 1.4 Error real

#### Enunciado: Más tarde se recuperó el dato desde un respaldo: P(48) = 82,4 mm. Calcule el error absoluto y relativo de su estimación del inciso 2 y compárelo en magnitud y en signo con el error estimado en el inciso 3. ¿Qué hipótesis de la fórmula del error no se cumple del todo con datos de lluvia? (3 pts)

Con P(48) = 82,4 mm real:

- error real = 82,4 − 82,9100 = −0,5100 mm
- error absoluto = 0,5100 mm
- error relativo = 0,5100 / 82,4 = 0,6189 %

El error estimado +0,5000 mm tiene casi el mismo tamaño que el real (0,5100 mm), pero el signo es contrario. Si corrigiéramos la estimación con ese término quedaría 82,9100 + 0,5000 = 83,4100 mm, que está más lejos del dato real (82,4 mm) que la estimación original. Entonces la fórmula acertó en el orden de magnitud, pero no en el sentido, y no sirve para corregir el valor, solo para saber que el error es de unas pocas décimas de mm.

La hipótesis que no se cumple es que la función sea suave y que f⁽⁵⁾ sea más o menos constante en el intervalo, que es lo que permite reemplazar f⁽⁵⁾(ξ)/5! por la diferencia dividida de orden 5. La lluvia no se comporta así: las pendientes saltan (de 0,43 a 2,03 mm/h en la tabla), así que esa derivada cambia bastante y su signo puede cambiar. Además la diferencia de orden 5 sale de un solo nodo extra (t = 57 h), por lo que es una aproximación gruesa, y los datos son de un modelo y no mediciones puntuales.

---

## Pregunta 2 — ¿Cuándo y cuánto fue el peak de la crecida? (Vandermonde y Lagrange) · 12 puntos

#### Enunciado: La Tabla 2 solo trae promedios diarios, pero SENAPRED necesita saber en qué momento el Maule alcanzó su máximo. Use los 4 nodos S = 0, 1, 2, 3 días (22 al 25 de junio).

Nodos: t = 0, 1, 2, 3 días con Q = 1.072,99; 3.442,50; 5.481,77 y 5.210,95 m³/s.

### 2.1 Vandermonde

#### Enunciado: Plantee el sistema AX = B de 4 × 4 con la matriz de Vandermonde para P₃(t) = a₃t³ + a₂t² + a₁t + a₀ y resuélvalo. (4 pts)

Buscamos Q(t) = a₃t³ + a₂t² + a₁t + a₀. Cada nodo da una ecuación y el sistema queda de la siguiente forma:

```
| 0  0  0  1 |   | a3 |   | 1072,99 |
| 1  1  1  1 | · | a2 | = | 3442,50 |
| 8  4  2  1 |   | a1 |   | 5481,77 |
| 27 9  3  1 |   | a0 |   | 5210,95 |
```

Lo resolvimos con Gauss con pivoteo (hecho a mano en `src/p2_vandermonde_lagrange.py`) y nos dio:

Q(t) = −329,9750 t³ + 824,8050 t² + 1.874,6800 t + 1.072,9900 [m³/s, t en días]

### 2.2 Lagrange en t = 2,5

#### Enunciado: Escriba el mismo polinomio en la forma de Lagrange y verifique que ambas formas entregan el mismo valor en t = 2,5. (3 pts)

Q(t) = Σ Qᵢ·Lᵢ(t), con Lᵢ(t) = ∏ (t − tⱼ)/(tᵢ − tⱼ) para j ≠ i.

| i | Lᵢ(2,5) | Qᵢ·Lᵢ(2,5) [m³/s] |
| - | -------- | --------------------- |
| 0 | 0,0625   | 67,0619               |
| 1 | −0,3125 | −1.075,7812          |
| 2 | 0,9375   | 5.139,1594            |
| 3 | 0,3125   | 1.628,4219            |

Lagrange: Q(2,5) = 67,0619 − 1.075,7812 + 5.139,1594 + 1.628,4219 = 5.758,8619 m³/s.

Vandermonde: Q(2,5) = −329,9750(15,625) + 824,8050(6,25) + 1.874,6800(2,5) + 1.072,9900 = 5.758,8619 m³/s.

Dan lo mismo porque es el mismo polinomio en realidad.

### 2.3 Peak

#### Enunciado: Derive P₃(t), resuelva P₃′(t) = 0 y elija la raíz que tiene sentido físico. Obtenga el instante t* del peak, el caudal máximo P₃(t*) y exprese t* como fecha y hora aproximada. (3 pts)

Derivamos e igualamos a cero: Q′(t) = −989,9250 t² + 1.649,6100 t + 1.874,6800 = 0.

Las raíces son t = 2,4419 días y t = −0,7755 días. La negativa no sirve porque cae fuera de los nodos [0, 3] y es antes de que empiece la crecida (además es un mínimo local del polinomio, Q = 269,1093 m³/s), así que nos quedamos con t\* = 2,4419 días. Es un máximo porque su doble derivada es menor a 0.

Q(t\*) = 5.764,2986 m³/s

En horas da 0,4419 · 24 = 10,6 h, o sea el 24 de junio de 2023 a las 10:36 más o menos.

Este valor es más alto que el máximo diario de los datos (5.481,77 m³/s). Puede ser real, porque el máximo instantáneo de un río puede superar a su promedio del día, pero también puede ser que el polinomio cúbico se pase un poco entre los nodos. Con promedios diarios no hay cómo separar las dos cosas, así que el caudal y la hora (10:36) son solo una estimación.

### 2.4 Grado 2 con los nodos 1, 2 y 3

#### Enunciado: Repita el inciso 3 con el polinomio de grado 2 por S = 1, 2, 3 días. Compare ambos peaks y diga si cada cálculo es interpolación o extrapolación. (2 pts)

Q(t) = −1.155,0450 t² + 5.504,4050 t − 906,8600

El máximo está en t\* = −a₁/(2a₂) = 5.504,4050 / 2.310,0900 = 2,3828 días (24 de junio, 09:11 aprox.), con Q(t\*) = 5.650,9958 m³/s.

|                | Grado 3    | Grado 2    | Diferencia        |
| -------------- | ---------- | ---------- | ----------------- |
| t\* [días]    | 2,4419     | 2,3828     | 0,0591 (≈ 1,4 h) |
| Q(t\*) [m³/s] | 5.764,2986 | 5.650,9958 | 113,3028          |

En los dos casos t\* cae dentro de los nodos usados ([0,3] y [1,3]), así que ambos son interpolación y no extrapolación.

Los peaks son parecidos con 1,4 h de diferencia y unos 113 m³/s. No tenemos el valor real para saber cuál acierta más, entonces nos fiaríamos un poco más del de grado 3 porque usa un dato más, pero los dos dicen que el peak fue en la mañana del 24.

---

## Pregunta 3 — Tasas de variación (diferenciación numérica) · 12 puntos

#### Enunciado: La intensidad de la lluvia es la tasa de variación de la lluvia acumulada: i(t) = P′(t), en mm/h. Del mismo modo, Q′(t) mide qué tan rápido sube o baja el río, en (m³/s) por día.

Usamos la derivada de 3 puntos: P′(t) ≈ [P(t+h) − P(t−h)] / (2h), con error O(h²).

### 3.1 P′ con h = 3 h

#### Enunciado: Complete la tabla con la fórmula de 3 puntos central y h = 3 h (t = 6, 18, 30, 54, 78 h). Indique en qué momento la lluvia fue más intensa. (3 pts)

Por ejemplo t = 78: P′(78) = (149,7 − 122,7) / 6 = 4,5000 mm/h.

| t [h] | P(t+3) [mm] | P(t−3) [mm] | P′(t) [mm/h] |
| ----- | ----------- | ------------ | ------------- |
| 6     | 23,6        | 1,4          | 3,7000        |
| 18    | 53,0        | 36,7         | 2,7167        |
| 30    | 70,7        | 55,8         | 2,4833        |
| 54    | 102,2       | 90,6         | 1,9333        |
| 78    | 149,7       | 122,7        | 4,5000        |

Llovió más intenso en t = 78 h, o sea el 25 de junio a las 06:00, con 4,5000 mm/h.

### 3.2 P′(78) con h = 1 h

#### Enunciado: Con el dato adicional de la Tabla 1, calcule P′(78) con h = 1 h y compárelo con el valor de h = 3 h. ¿Cuál representa mejor la intensidad a las 06:00 del 25 de junio y por qué? (2 pts)

P′(78) = (148,7 − 141,5) / 2 = 3,6000 mm/h, contra 4,5000 mm/h con h = 3. Hay 0,9000 mm/h de diferencia.

Creemos que representa mejor el de h = 1. Entre t = 75 h (122,7 mm) y t = 78 h (148,2 mm) hay un salto grande, y con h = 3 usamos datos de 75 a 81 h, o sea 6 horas, mezclando ese salto con horas donde casi no llovió. Por otro lado con h = 1 miramos solo 2 horas alrededor de las 06:00. Además el error en estos casos es cuadrático, así que con h = 1 debería ser unas 9 veces menor que con h = 3 si la función fuera suave. Igual ninguno es exacto porque los datos son de modelo y el de h = 3 sirve más bien como la intensidad promedio de varias horas.

### 3.3 Intensidad máxima en m³/h

#### Enunciado: Convierta la mayor intensidad del inciso 1 en metros cúbicos de agua por hora que caían sobre toda la comuna de Talca. (2 pts)

4,5000 mm/h · 0,001 m/mm · 232·10⁶ m² = 1.044.000,0000 m³/h

Son 1.044.000 / 2.500 = 417,6000 piscinas olímpicas por hora sobre toda la comuna.

### 3.4 Derivada del caudal (h = 1 día)

#### Enunciado: Complete la tabla de Q′(t) del río Maule con la fórmula central (h = 1 día), para t = 1, …, 7. Indique qué día el río subió más rápido, qué día bajó más rápido y entre qué días Q′ cambia de signo. Relacione esto con el peak de la Pregunta 2. (5 pts)

Usamos Q′(t) ≈ [Q(t+1) − Q(t−1)] / 2. Por ejemplo Q′(1) = (5.481,77 − 1.072,99) / 2 = 2.204,3900 (m³/s)/día.

| t [días] | Fecha  | Q(t+1)   | Q(t−1)  | Q′(t) [(m³/s)/día] |
| --------- | ------ | -------- | -------- | --------------------- |
| 1         | 23-jun | 5.481,77 | 1.072,99 | 2.204,3900            |
| 2         | 24-jun | 5.210,95 | 3.442,50 | 884,2250              |
| 3         | 25-jun | 3.530,83 | 5.481,77 | −975,4700            |
| 4         | 26-jun | 2.414,46 | 5.210,95 | −1.398,2450          |
| 5         | 27-jun | 1.980,53 | 3.530,83 | −775,1500            |
| 6         | 28-jun | 1.658,59 | 2.414,46 | −377,9350            |
| 7         | 29-jun | 1.457,81 | 1.980,53 | −261,3600            |

El caudal subió más rápido el día 23 de junio, con 2.204,3900 (m³/s)/día, y bajó más rápido el día 26 de junio con −1.398,2450 (m³/s)/día. La derivada cambia de signo entre el 24 y 25 de junio.

Esto cuadra con la pregunta 2, porque en el peak la derivada es cero, y nuestro t\* = 2,4419 días está justo entre t = 2 y t = 3.

Otra cosa que vimos es que la lluvia más intensa fue el 25 a las 06:00, pero para entonces el río ya venía bajando desde el peak del 24. Con estos datos no podemos asegurar por qué pasa esto, solo que el caudal máximo parece venir de la lluvia de los primeros días, ya había más de 80 mm acumulados el 24 a las 00:00. Además, el caudal es de GloFAS cerca de Constitución, aguas abajo de Talca y de toda la cuenca, y el agua demora en llegar, así que es esperable que el río responda con desfase a la lluvia de un solo punto.

---

## Pregunta 4 — ¿Cuántos metros cúbicos evacuó el Maule? (integración de Newton-Cotes por tramos) · 14 puntos

#### Enunciado: El volumen de agua que pasó por el río desde el 22 de junio hasta el 4 de julio es la integral del caudal en esos 12 días (13 nodos): V = ∫ Q(t) dt entre t = 0 y t = 12, con h = 1 día = 86.400 s. Entregue todos los volúmenes en millones de m³ (Mm³).

Queremos V = ∫ Q dt entre t = 0 y t = 12 días, con 13 nodos y h = 1 día = 86.400 s. Q está en m³/s, así que el resultado sale en m³ y lo dividimos por 10⁶ para pasarlo a Mm³.

### 4.1 Trapecio (12 tramos, error O(h²))

#### Enunciado: Aproxime V con la regla del Trapecio aplicada en los 12 tramos y sumada. (3 pts)

V = (h/2)(Qᵢ + Qᵢ₊₁) en cada tramo. Primer tramo: 43.200 · (1.072,99 + 3.442,50) = 195,0692 Mm³.

Los 12 tramos dan (en Mm³): 195,0692; 385,5285; 461,9255; 377,6449; 256,8365; 189,8636; 157,2100; 134,6285; 120,4096; 116,8845; 125,7047; 130,5495.

V_trapecio = 2.652,2549 Mm³

### 4.2 Simpson 1/3 (6 bloques, error O(h⁴))

#### Enunciado: Aproxime V con la regla de Simpson aplicada en 6 bloques de 2 tramos ([0,2], [2,4], …, [10,12]). (3 pts)

V = (h/3)(f₀ + 4f₁ + f₂) en cada bloque. Para [0,2]: 28.800 · (1.072,99 + 4·3.442,50 + 5.481,77) = 28.800 · 20.324,76 = 585,3531 Mm³.

Los 6 bloques dan: 585,3531; 859,8643; 436,8730; 290,0938; 234,7724; 259,1726.

V_Simpson 1/3 = 2.666,1292 Mm³

### 4.3 Simpson 3/8 (4 bloques, error O(h⁴))

#### Enunciado: Aproxime V con la regla de Simpson 3/8 aplicada en 4 bloques de 3 tramos ([0,3], [3,6], [6,9], [9,12]). (3 pts)

V = (3h/8)(f₀ + 3f₁ + 3f₂ + f₃) en cada bloque. Para [0,3]: 32.400 · (1.072,99 + 3·3.442,50 + 3·5.481,77 + 5.210,95) = 32.400 · 33.056,75 = 1.071,0387 Mm³.

Los 4 bloques dan: 1.071,0387; 810,8861; 410,1574; 374,1325.

V_Simpson 3/8 = 2.666,2148 Mm³

### 4.4 Newton-Cotes con n = 4 (3 bloques, error O(h⁶))

#### Enunciado: Aproxime V con la fórmula cerrada de Newton-Cotes de n = 4 aplicada en 3 bloques de 4 tramos ([0,4], [4,8], [8,12]). (3 pts)

V = (2h/45)(7f₀ + 32f₁ + 12f₂ + 32f₃ + 7f₄) en cada bloque. Para [0,4]: 3.840 · (7·1.072,99 + 32·3.442,50 + 12·5.481,77 + 32·5.210,95 + 7·3.530,83) = 3.840 · 374.918,38 = 1.439,6866 Mm³.

Los 3 bloques dan: 1.439,6866; 725,8538; 494,4228.

V_NC4 = 2.659,9633 Mm³

### Resumen

| Regla            | Error  | V [Mm³]   | Dif. con Simpson 1/3 |
| ---------------- | ------ | ---------- | -------------------- |
| Trapecio         | O(h²) | 2.652,2549 | −0,5204 %           |
| Simpson 1/3      | O(h⁴) | 2.666,1292 | —                   |
| Simpson 3/8      | O(h⁴) | 2.666,2148 | +0,0032 %            |
| Newton-Cotes n=4 | O(h⁶) | 2.659,9633 | −0,2313 %           |

Las cuatro dan casi lo mismo, así que el volumen debe estar cerca de 2.660 Mm³.

### 4.5 Exceso frente a Colbún

#### Enunciado: A su resultado del inciso 2 réstele el volumen que el río habría llevado igual sin temporal (268,15 m³/s durante 12 días). Compare ese exceso con la capacidad del embalse Colbún, 1.544 millones de m³, y expréselo como porcentaje. (2 pts)

Restamos lo que habría pasado con el caudal de antes del temporal (268,15 m³/s, el del 21 de junio) durante 12 días:

- volumen base = 268,15 · 12 · 86.400 / 10⁶ = 278,0179 Mm³
- exceso (con Simpson 1/3) = 2.666,1292 − 278,0179 = 2.388,1113 Mm³
- comparado con Colbún: 2.388,1113 / 1.544 = 154,6704 %

Es decir, el agua extra que llevó el río en esos 12 días equivale a más de una vez y media el embalse de Colbún. Igual estos son promedios diarios, así que es aproximado.

---

## Pregunta 5 — Metros cúbicos llovidos sobre Talca y análisis crítico · 8 puntos

### 5.1 Volumen llovido en 4 días

#### Enunciado: Calcule el volumen total de agua que cayó sobre la comuna de Talca en los 4 días (use P(96) y la superficie de 232 km²). Exprese el resultado en m³ y en piscinas olímpicas de 2.500 m³. (2 pts)

V = 155,8 mm · 0,001 m/mm · 232·10⁶ m² = 36.145.600,0000 m³

En piscinas olímpicas: 36.145.600 / 2.500 = 14.458,2400 piscinas.

Es unas 74 veces menos que lo que evacuó el río en 12 días, aprox. 2.666 Mm³ contra aprox. 36,1456 Mm³ de lluvia sobre Talca. Tiene sentido porque la cuenca del Maule es mucho más grande que la comuna de Talca.

### 5.2 Lluvia diaria

#### Enunciado: Usando su P(48) estimado en la Pregunta 1, calcule cuántos mm llovieron el 23 y el 24 de junio. Luego repítalo con el valor real (82,4 mm) y diga cuánto cambia cada día. (2 pts)

| Día   | Cálculo       | Con P(48) estimado (82,9100)  | Con P(48) real (82,4)      | Cambio      |
| ------ | -------------- | ----------------------------- | -------------------------- | ----------- |
| 23-jun | P(48) − P(24) | 82,9100 − 54,6 = 28,3100 mm  | 82,4 − 54,6 = 27,8000 mm  | −0,5100 mm |
| 24-jun | P(72) − P(48) | 114,8 − 82,9100 = 31,8900 mm | 114,8 − 82,4 = 32,4000 mm | +0,5100 mm  |

Los cambios son iguales pero de signo contrario porque P(48) es el punto que comparten los dos días, haciendo que lo que se le quita a uno se le suma al otro. Por eso la suma de los dos días 60,2000 mm no depende de P(48).

### 5.3 Teorema Fundamental del Cálculo

#### Enunciado: Explique por qué P(96) − P(0) es la integral de la intensidad i(t) entre 0 y 96 h, y qué relación tiene esto con la Pregunta 3 y la Pregunta 4. (2 pts)

P(t) es la lluvia acumulada y la intensidad es su derivada, i(t) = P′(t), lo que calculamos en la pregunta 3. El teorema dice que integrar la derivada entre dos puntos da la diferencia de la función en esos puntos:

∫₀⁹⁶ i(t) dt = P(96) − P(0) = 155,8 − 0 = 155,8000 mm

O sea, sumar toda la intensidad (mm/h · h) durante los 4 días da la lluvia acumulada. Con la pregunta 3 se relaciona porque ahí derivamos, y con la 4 porque ahí hicimos lo contrario, integramos el caudal, en m³/s, para sacar un volumen.

### 5.4 ¿Qué volumen de la pregunta 4 es más confiable?

#### Enunciado: En no más de 6 líneas: ¿cuál de los volúmenes de la Pregunta 4 le parece más confiable y por qué? Considere el orden del error de cada fórmula y que la Tabla 2 contiene promedios diarios y no mediciones instantáneas. (2 pts)

Nos quedamos con Simpson 1/3 (2.666,1292 Mm³). Newton-Cotes n = 4 tiene el mayor orden, O(h⁶), pero eso solo ayuda si Q es suave, y acá el caudal sube de golpe entre t = 0 y t = 2 (de 1.072,99 a 5.481,77 m³/s), así que su ventaja teórica no se nota. Los datos además son promedios diarios, y ninguna regla puede recuperar lo que pasó dentro del día. El trapecio, O(h²), es el que más se aleja (−0,5204 %). Simpson 1/3 y 3/8 (ambos O(h⁴)) coinciden en 0,0032 %, pero eso solo muestra consistencia entre dos reglas parecidas; la diferencia de 0,2313 % (unos 6 Mm³) con Newton-Cotes n = 4 es una mejor medida de la incertidumbre real, que es del orden de 0,5 %.

---

## Uso de IA

Usamos Claude como apoyo en el laboratorio. Lo usamos para:

- Ordenar el repositorio y revisar la rúbrica
- Darle estructura a los códigos y ordenar lo que imprimen, con los pasos de cada cálculo
- Armar el entorno virtual
- Armar la estructura de este informe, completar tablas con los valores numéricos y las fórmulas donde correspondía, más que nada el rellenado tedioso
- Verificar todo al final.

Los resultados salen de nuestros scripts de `src/` y los revisamos contra el código y con calculadora. Las interpretaciones y las respuestas abiertas las planteamos nosotros y se revisaron con IA para que metiera números donde fuera necesario.

## Prompts utilizados

| N° | Pregunta | Uso                                                           | Prompt                                                                                                                                                                                                                                                    | Qué usamos de la respuesta                                                                     | Cómo lo verificamos                                                                                  |
| --- | -------- | ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| 1   | General  | Ordenar el repositorio y revisar la rúbrica                  | Crea la estructura de este trabajo con las mismas carpetas que se mencionan de modo que se apegue a la rúbrica lo más posible con cada carpeta vacía con su .gitkeep correspondiente.                                                                  | La estructura de carpetas de todo el trabajo.                                                  | Lo comparamos con la rúbrica y con la estructura mínima del enunciado                               |
| 2   | P1 a P5  | Estructurar los códigos                                      | Dame la estructura de todos los src junto a las importaciones necesarias a modo de guía.                                                                                                                                                                 | La estructura de cada script con las funciones vacías junto a los import necesarios.           | Basamos todo el código en esa estructura de modo que tengamos una guía determinada.                 |
| 3   | P1 a P5  | Ordenar impresiones con los pasos de cada cálculo.           | Dame los printeos necesarios para tener una salida ordenada en cada uno de los .py de modo que sirvan como referencia para el informe.                                                                                                                    | Todos los textos impresos con algunas correcciones de nuestra parte.                            | Rellenamos todo con los datos calculados y verificamos con numpy junto a la guía que nos dio la IA. |
| 4   | General  | Armar el entorno virtual                                      | Crea un entorno virtual con todo lo necesario para las importaciones.                                                                                                                                                                                     | Los comandos para crear el venv e instalar los requisitos.                                      | Activamos el entorno y corrimos los 5 scripts sin errores.                                           |
| 5   | Informe  | Armar la estructura del informe y las tablas correspondientes | Crea toda la estructura del informe lo más simple posible para llegar y rellenar, mantén los enunciados y escribe una sección con datos que ocupemos al momento de rellenar. Además encárgate de crear las tablas que correspondan según el inciso. | La plantilla por cada pregunta y las tablas correspondientes, menos algunas cosas innecesarias. | Contrastamos con la rúbrica para evitar cosas de más.                                               |
| 6   | Informe  | Verificación y rellenado de datos numéricos                 | Revisa las respuestas y asegúrate de rellenar los datos numéricos y fórmulas donde se mencionan según los resultados.                                                                                                                                | Todos los datos numéricos implementados junto a correcciones de ortografía y de redacción.   | Verificamos la mayoría con los printeos de src.                                                      |
| 7   | General  | Verificación general                                         | Verifica que todo esté según la rúbrica y señálame todo lo que está mal o hay que corregir.                                                                                                                                                         | Todas las correcciones implementadas.                                                           | Contrastando con resultados obtenidos anteriormente y con resultados de más compañeros.             |
