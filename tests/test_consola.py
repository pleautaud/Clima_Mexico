# -*- coding: utf-8 -*-
"""Pruebas del envoltorio de consola (clima.py)."""
import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import clima

T = "14.4,15.6,17.9,19.3,19.7,18.8,17.8,17.9,17.5,16.6,15.6,14.6"
P = "7.6,5.8,10.3,24.8,55.4,137.8,165.4,163.9,130.2,61.1,8.4,6.2"


class TestLectura(unittest.TestCase):
    def test_leer_lista_acepta_espacios(self):
        self.assertEqual(len(clima.leer_lista(T.replace(",", ", "))), 12)

    def test_leer_lista_errores(self):
        for malo in ("", "1,2,3", "a" + T[1:]):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                clima.leer_lista(malo)

    def test_leer_altitud(self):
        self.assertEqual(clima.leer_altitud("2240m"), 2240)
        self.assertEqual(clima.leer_altitud("2240."), 2240)
        self.assertEqual(clima.leer_altitud(""), 1234)


class TestModoDirecto(unittest.TestCase):
    def ejecutar(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            codigo = clima.main(list(args))
        return codigo, out.getvalue()

    def test_salida_basica(self):
        codigo, out = self.ejecutar("--temp", T, "--prec", P, "--altitud", "2240")
        self.assertEqual(codigo, 0)
        self.assertIn("Clima: Cb(w1)(w)(i')g", out)
        self.assertNotIn("[RL]", out)

    def test_verboso(self):
        _, out = self.ejecutar("--temp", T, "--prec", P, "-v")
        self.assertIn("[RL] Regimen de lluvia: 1 (Verano)", out)

    def test_datos_invalidos(self):
        with mock.patch("sys.stderr", new=io.StringIO()):
            codigo, _ = self.ejecutar("--temp", "1,2", "--prec", P)
        self.assertEqual(codigo, 2)


class TestModoInteractivo(unittest.TestCase):
    def test_sesion_completa(self):
        entradas = iter(["1", "Tacubaya", "2240 m", T, P, "", "4"])
        out = io.StringIO()
        with mock.patch("builtins.input", lambda *_: next(entradas)), \
             mock.patch.object(clima, "limpiar"), redirect_stdout(out):
            clima.main([])
        self.assertIn("estacion Tacubaya", out.getvalue())
        self.assertIn("Clima: Cb(w1)(w)(i')g", out.getvalue())

    def test_reintenta_datos_erroneos(self):
        entradas = iter(["2", "", "", "1,2,3", "", T, P, "", "9", "", "4"])
        out = io.StringIO()
        with mock.patch("builtins.input", lambda *_: next(entradas)), \
             mock.patch.object(clima, "limpiar"), redirect_stdout(out):
            clima.main([])
        texto = out.getvalue()
        self.assertIn("Tienes que introducir 12 datos", texto)
        self.assertIn("[GF]", texto)
        self.assertIn("Tienes que escribir un numero", texto)


if __name__ == "__main__":
    unittest.main()
