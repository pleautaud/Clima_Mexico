# -*- coding: utf-8 -*-
"""Equivalencia con la v2.3.

Convierte mecánicamente Clima2.3.py (Python 2) a Python 3 en memoria, sin
tocar su lógica (solo print, raw_input, comillas invertidas y la llamada a
"mode" de Windows), y compara su resultado con clima_koppen.clasificar en
miles de estaciones aleatorias que recorren todas las ramas.
"""
import os
import random
import re
import types
import unittest

from clima_koppen import clasificar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL = os.path.join(RAIZ, "Clima2.3.py")
CASOS = int(os.environ.get("CLIMA_CASOS", "20000"))


def cargar_original():
    with open(ORIGINAL, encoding="utf-8") as f:
        src = f.read().split("#Ejecucion del programa")[0]
    lineas = []
    for linea in src.splitlines():
        m = re.match(r"^(\s*)print (.*)$", linea)
        if m:
            linea = f"{m.group(1)}print({m.group(2)})"
        linea = re.sub(r"`(\w+)`", r"repr(\1)", linea)
        linea = linea.replace("raw_input", "input").replace('os.system("mode 80,35");', "")
        lineas.append(linea)
    mod = types.ModuleType("clima_v23")
    # round() de Python 2: mitades lejos de cero.
    exec("from decimal import Decimal, ROUND_HALF_UP\n"
         "def round(x, n):\n"
         "    return float(Decimal(x).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))\n",
         mod.__dict__)
    exec(compile("\n".join(lineas), ORIGINAL, "exec"), mod.__dict__)
    return mod


def clasificar_v23(O, temp, prec, altura):
    O.reset()
    O.altura = altura
    O.temp_mes_lis, O.pres_mes_lis = temp, prec
    O.temp_mes_dic = dict(zip(O.mes_lis, temp))
    O.pres_mes_dic = dict(zip(O.mes_lis, prec))
    O.calculos()
    O.inicio()
    texto = O.modulo1A()
    if texto.endswith(","):
        texto = texto[:-1]
    componentes = tuple(texto.split(","))
    # Misma construcción de la descripción que resultados() en la v2.3
    # (con .get para no fallar en los códigos D, que no tienen texto).
    des = " "
    for c in componentes:
        des += O.dic_clima.get(c, c) + ", "
    if O.ww == 1:
        des = des[:-2] + " en " + O.mescan + "  "
    des = des[:-2] + "."
    return componentes, des.strip()


def estaciones_aleatorias(n, semilla):
    rnd = random.Random(semilla)
    for _ in range(n):
        if rnd.random() < 0.5:  # rangos de todo el mundo
            base, amp = rnd.uniform(-45, 32), rnd.uniform(0, 25)
            escala = rnd.choice([5, 30, 100, 300])
        else:  # rangos tipo México
            base, amp = rnd.uniform(3, 30), rnd.uniform(0, 8)
            escala = rnd.choice([60, 150, 300, 600])
        temp = [round(base + amp * rnd.uniform(-1, 1), 1) for _ in range(12)]
        prec = [round(rnd.uniform(0, 1) ** rnd.choice([1, 2, 3]) * escala, 1) for _ in range(12)]
        yield temp, prec, rnd.choice([0, 500, 2240, 3999, 4000, 4500])


@unittest.skipUnless(os.path.exists(ORIGINAL), "Clima2.3.py no está en el repositorio")
class TestEquivalenciaV23(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.O = cargar_original()

    def test_misma_clasificacion(self):
        campos = ("PA", "TA", "PT", "PPI", "PPV", "MD", "OS", "RL", "RH", "RS", "GF", "H", "X1")
        codigos = set()
        for temp, prec, alt in estaciones_aleatorias(CASOS, semilla=2013):
            try:
                esperado = clasificar_v23(self.O, temp, prec, alt)
            except ZeroDivisionError:
                with self.assertRaises(ValueError):
                    clasificar(temp, prec, alt)
                continue
            r = clasificar(temp, prec, alt)
            caso = f"temp={temp} prec={prec} altitud={alt}"
            self.assertEqual(r.componentes, esperado[0], caso)
            self.assertEqual(r.descripcion, esperado[1], caso)
            for campo in campos:
                self.assertEqual(getattr(r, campo), getattr(self.O, campo), f"{campo}: {caso}")
            codigos.update(r.componentes)
        # La muestra debe recorrer casi todas las ramas del algoritmo.
        self.assertGreater(len(codigos), 50)


if __name__ == "__main__":
    unittest.main()
