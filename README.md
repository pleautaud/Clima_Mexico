# Automatización del Sistema de clasificación climática de Köppen, modificado por Enriqueta García

Este programa es resultado de una implementación en ambiente Python del sistema de clasificación climática de Köppen modificado por Enriqueta García para atender las particularidades geográficas y climatológicas de la República Mexicana.

A partir de 12 temperaturas medias mensuales (°C), 12 precipitaciones totales mensuales (mm) y la altitud de la estación (m s. n. m.), devuelve la fórmula climática (p. ej. `Cb(w1)(w)(i')g`), su descripción y los indicadores intermedios (PA, TA, P/T, % de lluvia invernal, oscilación, régimen de lluvia, etc.).

## Versión 3.0 (Python 3)

Requiere Python 3.10 o posterior y ninguna biblioteca externa. Funciona en Windows, macOS y Linux.

| Archivo | Contenido |
|---|---|
| `clima_koppen.py` | Núcleo de cálculo: función `clasificar(temp, prec, altitud)` |
| `clima.py` | Consola (menú interactivo o modo directo con argumentos) |
| `tests/` | Pruebas unitarias y prueba de equivalencia con la v2.3 |
| `Clima2.3.py`, `Clima2.3.exe` | Versión original 2.3 (Python 2.6, Windows), conservada como referencia |

### Como biblioteca

```python
from clima_koppen import clasificar

r = clasificar(
    temp=[14.4, 15.6, 17.9, 19.3, 19.7, 18.8, 17.8, 17.9, 17.5, 16.6, 15.6, 14.6],
    prec=[7.6, 5.8, 10.3, 24.8, 55.4, 137.8, 165.4, 163.9, 130.2, 61.1, 8.4, 6.2],
    altitud=2240,
)
r.clima         # "Cb(w1)(w)(i')g"
r.componentes   # ("Cb", "(w1)(w)", "(i')", "g")
r.descripcion   # "templado con verano fresco largo, subhumedo con lluvias en verano ..."
r.TA, r.PA, r.PT, r.mes_canicula
```

`clasificar` lanza `ValueError` si los datos no son 12 valores numéricos, o si la precipitación anual es 0 o la temperatura media anual redondea a 0 °C (casos en los que la v2.3 se detenía con un error de división).

Al ser una función pura, se puede aplicar a una tabla de estaciones (CSV, pandas, una capa de puntos en QGIS) sin pasar por la consola.

### Desde la consola

```bash
python clima.py                      # menú interactivo, como la v2.3
python clima.py --temp "14.4,15.6,...,14.6" --prec "7.6,5.8,...,6.2" --altitud 2240 --estacion Tacubaya -v
```

`-v` muestra también los parámetros internos (RL, rH, rS, GF, H, X1), igual que la opción 2 del menú.

### Pruebas

```bash
python -m unittest -v
```

`tests/test_equivalencia.py` convierte en memoria el `Clima2.3.py` original a Python 3 (solo sintaxis, sin tocar la lógica) y compara ambos en 20 000 estaciones aleatorias (`CLIMA_CASOS=200000` para más). La nueva versión reproduce exactamente las fórmulas, descripciones e indicadores de la v2.3, incluido su redondeo (mitades lejos de cero, como `round` de Python 2).

## Pendientes conocidos (heredados de la v2.3, sin corregir)

La migración conserva a propósito el comportamiento original para que los resultados no cambien. Estos puntos quedan por revisar contra el método de E. García antes de corregirlos:

1. **Módulo 8A**: el bloque `PS1 > 60` (códigos `f` y `f(m)`) nunca llega al resultado, porque el `if` siguiente siempre lo sobrescribe; probablemente debía ser `elif`.
2. **Código H**: se asigna a partir de 4000 m, aunque su descripción dice "+3,000 m.s.n.m".
3. **Módulo 9**: el umbral `(-1)*((PA-1740)/31)` lleva la nota del autor "(-1) puede ser 60-".
4. **Climas D** (`Da`, `Db`, `Dc`, `Dd`): no tienen descripción; la v2.3 fallaba al mostrarlos y la v3 muestra el código tal cual.
5. **Marcha tipo Ganges**: se decide con `TC2 <= 6` (el mes más cálido es junio o antes).

## Versión 2.3 (2013)

Para correr la versión original solo hace falta hacer doble click (ejecutar) el archivo *.exe en Windows; requiere los "runtime" de Visual C++ 2008. El archivo `Clima2.3.py` puede ejecutarse con Python 2.6.

## Mayor información
https://www.pablo-leautaud.com/proyectos/python/clima

Licencia: GNU GPL v3 o posterior.
