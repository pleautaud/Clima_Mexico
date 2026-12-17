# -*- coding: utf-8 -*-
"""Pruebas de clima_koppen.clasificar.

Las estaciones son ilustrativas: valores mensuales aproximados a normales
climatológicas, no datos oficiales. Los resultados esperados se obtuvieron
con la lógica de la v2.3 (ver test_equivalencia.py).
"""
import unittest

from clima_koppen import clasificar, _round1

ESTACIONES = {
    # nombre: (temp °C, prec mm, altitud m, clima esperado, mes de canícula)
    "Ciudad de Mexico": (
        [14.4, 15.6, 17.9, 19.3, 19.7, 18.8, 17.8, 17.9, 17.5, 16.6, 15.6, 14.6],
        [7.6, 5.8, 10.3, 24.8, 55.4, 137.8, 165.4, 163.9, 130.2, 61.1, 8.4, 6.2],
        2240, "Cb(w1)(w)(i')g", None),
    "Merida": (
        [23.6, 24.4, 26.4, 28.2, 29.0, 28.6, 28.1, 28.1, 27.8, 26.6, 25.0, 23.9],
        [38.2, 28.6, 23.3, 21.9, 63.8, 138.4, 151.7, 143.9, 175.6, 101.7, 40.6, 31.8],
        10, "Ax'(w0)(i')gw''", "agosto"),
    "Mexicali": (
        [13.3, 15.3, 18.0, 21.6, 25.9, 30.8, 33.9, 33.5, 30.3, 24.2, 17.3, 13.0],
        [9.5, 8.3, 6.8, 1.2, 0.5, 0.1, 1.5, 3.6, 4.9, 5.4, 4.6, 9.2],
        4, "BW(h')hs(e')", None),
    "Acapulco": (
        [26.5, 26.4, 26.6, 27.0, 28.0, 28.4, 28.4, 28.5, 28.1, 28.1, 27.6, 26.9],
        [6.9, 1.0, 0.5, 1.4, 37.7, 281.2, 229.0, 254.0, 333.6, 169.5, 29.6, 7.9],
        3, "Aw1(w)(i)w''", "julio"),
    "Tijuana": (
        [13.4, 14.0, 14.6, 15.9, 17.4, 19.3, 21.6, 22.3, 21.6, 19.3, 16.3, 13.7],
        [47.5, 51.8, 45.1, 17.4, 4.3, 1.6, 0.7, 1.8, 4.8, 11.1, 23.5, 39.4],
        20, "BS0ks(e)", None),
    "Xalapa": (
        [15.4, 16.4, 18.6, 20.4, 21.3, 21.1, 20.4, 20.6, 20.3, 19.0, 17.3, 16.0],
        [46.5, 41.1, 40.7, 52.6, 90.6, 253.7, 229.4, 222.5, 253.1, 129.9, 73.0, 51.4],
        1427, "(A)Cb(fm)(i')gw''", "julio"),
    "Alta montana": (
        [2.7, 3.3, 4.4, 5.2, 5.5, 5.1, 4.4, 4.5, 4.4, 4.0, 3.5, 3.0],
        [16, 13, 20, 45, 105, 210, 240, 230, 200, 90, 25, 12],
        4283, "E(T)CH(w2)(w)(i)g", None),
}


class TestEstaciones(unittest.TestCase):
    def test_formula_climatica(self):
        for nombre, (t, p, alt, esperado, canicula) in ESTACIONES.items():
            with self.subTest(estacion=nombre):
                r = clasificar(t, p, alt)
                self.assertEqual(r.clima, esperado)
                self.assertEqual("".join(r.componentes), r.clima)
                self.assertEqual(r.mes_canicula, canicula)

    def test_indicadores_cdmx(self):
        t, p, alt, *_ = ESTACIONES["Ciudad de Mexico"]
        r = clasificar(t, p, alt)
        self.assertEqual((r.PA, r.TA, r.PT, r.OS, r.MD), (776.9, 17.1, 45.4, 5.3, 12))
        self.assertEqual((r.mes_humedo, r.mes_seco, r.mes_calido, r.mes_frio),
                         ("Julio", "Febrero", "Mayo", "Enero"))
        self.assertEqual((r.RL, r.GF, r.H), (1, 1, 1))
        self.assertEqual(r.regimen, "Verano")

    def test_descripcion(self):
        t, p, alt, *_ = ESTACIONES["Acapulco"]
        r = clasificar(t, p, alt)
        self.assertTrue(r.descripcion.startswith("calido, subhumedo con lluvias en verano"))
        self.assertTrue(r.descripcion.endswith("presenta canicula en julio."))

    def test_acepta_tuplas_enteros_y_cadenas(self):
        t, p, alt, esperado, _ = ESTACIONES["Tijuana"]
        r = clasificar(tuple(str(x) for x in t), tuple(p), str(alt))
        self.assertEqual(r.clima, esperado)


class TestAltitud(unittest.TestCase):
    """El código H se agrega en climas E a partir de 4000 m (umbral de la v2.3)."""

    def test_umbral_h(self):
        t, p, *_ = ESTACIONES["Alta montana"]
        self.assertNotIn("H", clasificar(t, p, 3999).componentes)
        self.assertIn("H", clasificar(t, p, 4000).componentes)

    def test_altitud_no_afecta_climas_no_frios(self):
        t, p, *_ = ESTACIONES["Ciudad de Mexico"]
        self.assertEqual(clasificar(t, p, 0).clima, clasificar(t, p, 5000).clima)


class TestValidacion(unittest.TestCase):
    T = ESTACIONES["Ciudad de Mexico"][0]
    P = ESTACIONES["Ciudad de Mexico"][1]

    def test_requiere_12_valores(self):
        with self.assertRaises(ValueError):
            clasificar(self.T[:11], self.P, 100)
        with self.assertRaises(ValueError):
            clasificar(self.T, self.P + [1.0], 100)

    def test_valores_no_numericos(self):
        with self.assertRaises(ValueError):
            clasificar(["a"] * 12, self.P, 100)
        with self.assertRaises(ValueError):
            clasificar(self.T, self.P, "mucho")
        with self.assertRaises(ValueError):
            clasificar([float("nan")] * 12, self.P, 100)

    def test_precipitacion_anual_cero(self):
        with self.assertRaises(ValueError):
            clasificar(self.T, [0] * 12, 100)

    def test_temperatura_media_cero(self):
        with self.assertRaises(ValueError):
            clasificar([-5, 5] * 6, self.P, 100)


class TestRedondeo(unittest.TestCase):
    def test_mitades_lejos_de_cero_como_python2(self):
        self.assertEqual(_round1(0.25), 0.3)   # round() de Python 3 daría 0.2
        self.assertEqual(_round1(-0.25), -0.3)
        self.assertEqual(_round1(17.125), 17.1)


if __name__ == "__main__":
    unittest.main()
