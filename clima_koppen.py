# -*- coding: utf-8 -*-
"""Clasificación climática de Köppen modificada por Enriqueta García.

Núcleo de cálculo, sin entrada ni salida por consola. Es un traslado fiel a
Python 3 de la lógica de ``Clima2.3.py`` (v2.3, 2013): mismos umbrales, mismo
orden de decisión y mismo redondeo, de modo que para cualquier estación
devuelve la misma fórmula climática que el programa original.

Uso básico::

    from clima_koppen import clasificar

    r = clasificar(temp=[...12 valores en °C...],
                   prec=[...12 valores en mm...],
                   altitud=2240)
    print(r.clima)        # p. ej. "Cb(w1)(w)(i')gw''"
    print(r.descripcion)

Programación original: Pablo Leautaud-Valenzuela, 2012-2013.
Licencia: GNU GPL v3 o posterior.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional, Sequence

__all__ = ["clasificar", "Resultado", "MESES", "DESCRIPCIONES"]

MESES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril", 5: "Mayo", 6: "Junio",
    7: "Julio", 8: "Agosto", 9: "Septiembre", 10: "Octubre", 11: "Noviembre",
    12: "Diciembre",
}

# Subtipos de humedad según el grupo de régimen de lluvia (GF = 1..7).
_D1 = {1: "(w2)(w)", 2: "(w2)", 3: "(w2)(x')", 4: "(x')(w2)", 5: "x'", 6: "s(x')", 7: "s"}
_D2 = {1: "(w1)(w)", 2: "(w1)", 3: "(w1)(x')", 4: "(x')(w1)", 5: "x'", 6: "s(x')", 7: "s"}
_D3 = {1: "(w0)(w)", 2: "(w0)", 3: "(w0)(x')", 4: "(x')(w0)", 5: "x'", 6: "s(x')", 7: "s"}
_D4 = {1: "w2(w)", 2: "w2", 3: "w2(x')", 4: "x'(w2)", 5: "x'", 6: "s(x')", 7: "s"}
_D5 = {1: "w1(w)", 2: "w1", 3: "w1(x')", 4: "x'(w1)", 5: "x'", 6: "s(x')", 7: "s"}
_D6 = {1: "w0(w)", 2: "w0", 3: "w0(x')", 4: "x'(w0)", 5: "x'", 6: "s(x')", 7: "s"}
_D7 = {1: "w(w)", 2: "w", 3: "w(x')", 4: "x'(w)", 5: "x'", 6: "s(x')", 7: "s"}

# Textos tal como aparecen en la v2.3 (sin acentos por la consola de Windows).
DESCRIPCIONES = {
    "A": "calido", "A(C)": "semicalido",
    "(A)Ca": "semicalido a templado con verano calido",
    "(A)Cb": "semicalido a templado con verano fresco largo",
    "BW": "muy arido", "BS1": "semiarido", "BS0": "arido",
    "Ca": "templado con verano calido", "Cb": "templado con verano fresco largo",
    "Cb'": "semifrio con verano fresco larco", "Cc": "semifrio con verano fresco corto",
    "E(F)": "muy frio", "EF": "muy frio",
    "E(T)C": "frio (mes frio sobre cero)", "E(T)": "frio (mes frio bajo cero)",
    "(h')": "calido (t. mes frio sobre 18*C)", "(h')h": "calido (t. mes frio bajo 18*C)",
    "h'(h)": "semicalido (t. mes frio sobre 18*C)", "h": "semicalido (t. mes frio bajo 18*C)",
    "k": "templado con verano calido", "k'": "templado con verano fresco", "k''": "semifrio",
    "w": "con lluvias en verano (lluvia invernal menor al 5%)",
    "f": "con lluvias todo el año (lluvia invernal mayor al 10%)",
    "(fm)": "lluvia invernal hasta 18%",
    "(f)": "humedo con lluvias todo el año (lluvia invernal supera 18%)",
    "f(m)": "humedo con lluvias todo el año (lluvia invernal hasta 18%)",
    "m(w)": "humedo con lluvias en verano (lluvia invernal menor al 5%)",
    "m": "humedo con lluvias en verano (lluvia invernal entre 5 y 10%)",
    "m(f)": "humedo con lluvias en verano (lluvia invernal supera el 10%)",
    "(m)(w)": "humedo con lluvias en verano (lluvia invernal menor al 5%)",
    "(m)(f)": "humedo con lluvias en verano (lluvia invernal supera el 10%)",
    "H": "frio de altura (+3,000 m.s.n.m)",
    "(i)": "temperatura anual isotermal", "(i')": "temperatura anual con poca oscilacion",
    "(e)": "temperatura anual extremosa", "(e')": "temperatura anual muy extremosa",
    "g": "marcha de temperatua anual tipo Ganges", "w''": "presenta canicula",
    "(w2)(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "(w2)": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "(w2)(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "(x')(w2)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "x'": "con lluvias todo el año (lluvia invernal supera el 18%)",
    "s(x')": "con lluvias en invierno (lluvia invernal menor al 36%)",
    "s": "con lluvias en invierno (lluvia invernal mayor al 36%)",
    "(w1)(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "(w1)": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "(w1)(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "(x')(w1)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "(w0)(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "(w0)": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "(w0)(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "(x')(w0)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "w2(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "w2": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "w2(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "x'(w2)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "w1(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "w1": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "w1(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "x'(w1)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "w0(w)": "subhumedo con lluvias en verano (lluvia invernal menor al 5% )",
    "w0": "subhumedo con lluvias en verano (lluvia invernal entre 5 y 10% )",
    "w0(x')": "subhumedo con lluvias en verano (lluvia invernal supera el 10% )",
    "x'(w0)": "subhumedo con lluvias todo el año (lluvia invernal menor al 18%)",
    "w(w)": "con lluvias en verano (lluvia invernal menor al 5% )",
    "w(x')": "con lluvias en verano (lluvia invernal supera el 10% )",
    "x'(w)": "con lluvias todo el año (lluvia invernal menor al 18%)",
}

_REGIMEN = {1: "Verano", 2: "Intermedio", 3: "Invierno"}


def _round1(x: float) -> float:
    """Redondeo a un decimal como en Python 2 (mitades lejos de cero).

    ``round`` de Python 3 redondea las mitades al par, lo que puede mover
    valores como TA = 18.25 y cambiar la rama elegida en un umbral.
    """
    return float(Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class Resultado:
    """Resultado de la clasificación y los indicadores usados para obtenerla."""

    clima: str                      # fórmula completa, p. ej. "Cb(w1)(w)(i')gw''"
    componentes: tuple              # códigos en orden, p. ej. ("Cb", "(w1)(w)", ...)
    descripcion: str                # texto descriptivo, como en la v2.3
    mes_canicula: Optional[str]     # "julio", "agosto", "septiembre" o None
    # Meses extremos
    mes_humedo: str
    mes_seco: str
    mes_calido: str
    mes_frio: str
    PL1: float                      # precipitación del mes más lluvioso (mm)
    PS1: float                      # precipitación del mes más seco (mm)
    TC1: float                      # temperatura del mes más cálido (°C)
    TF1: float                      # temperatura del mes más frío (°C)
    # Indicadores anuales
    PA: float                       # precipitación total anual (mm)
    TA: float                       # temperatura media anual (°C)
    PT: float                       # cociente P/T (índice de Lang)
    PPI: float                      # % de lluvia invernal (ene-mar)
    PPV: float                      # % de lluvia de verano (jun-sep)
    MD: int                         # meses con temperatura > 10 °C
    OS: float                       # oscilación térmica anual (°C)
    # Parámetros internos del algoritmo
    RL: int                         # régimen de lluvia: 1 verano, 2 intermedio, 3 invierno
    RH: float                       # límite entre climas secos y húmedos/subhúmedos
    RS: float                       # límite entre climas áridos y muy áridos
    GF: int                         # grupo de régimen de lluvia (1..7)
    H: int                          # 1 si es húmedo (RH < PA/10), 0 si es seco
    X1: float                       # umbral para separar climas húmedos
    altitud: float = field(default=0)

    @property
    def regimen(self) -> str:
        return _REGIMEN[self.RL]


def _validar(nombre: str, valores: Sequence[float]) -> list:
    try:
        lista = [float(v) for v in valores]
    except (TypeError, ValueError):
        raise ValueError(f"{nombre}: todos los valores deben ser numéricos") from None
    if len(lista) != 12:
        raise ValueError(f"{nombre}: se esperan 12 valores mensuales, llegaron {len(lista)}")
    if not all(math.isfinite(v) for v in lista):
        raise ValueError(f"{nombre}: hay valores no finitos")
    return lista


class _Clasificador:
    """Contenedor del estado de una clasificación (sustituye a las globales)."""

    def __init__(self, temp, prec, altitud):
        self.altura = altitud
        self.T = dict(zip(range(1, 13), temp))
        self.P = dict(zip(range(1, 13), prec))
        self.mescan = None

        T, P = self.T, self.P
        # Mes extremo: en empate gana el primero (igual que en la v2.3).
        self.PL2 = max(P, key=P.get)
        self.PS2 = min(P, key=P.get)
        self.TC2 = max(T, key=T.get)
        self.TF2 = min(T, key=T.get)
        self.PL1, self.PS1 = P[self.PL2], P[self.PS2]
        self.TC1, self.TF1 = T[self.TC2], T[self.TF2]

        self.PA = _round1(sum(prec))
        self.TA = _round1(sum(temp) / 12)
        if self.PA == 0:
            raise ValueError("La precipitación anual es 0 mm; no se puede calcular el % de lluvia invernal")
        if self.TA == 0:
            raise ValueError("La temperatura media anual redondea a 0 °C; el cociente P/T no está definido")
        self.PT = _round1(self.PA / self.TA)
        self.PPI = _round1((P[1] + P[2] + P[3]) / self.PA * 100.0)
        self.PPV = _round1((P[6] + P[7] + P[8] + P[9]) / self.PA * 100.0)
        self.MD = sum(1 for t in temp if t > 10)
        self.OS = _round1(self.TC1 - self.TF1)
        self.X1 = 60 - ((self.PA - 1000) / 31)

        self._inicio()

    # -- Módulo de inicio: RL, RH, RS, GF y H ---------------------------------
    def _inicio(self):
        PL1, PS1, PPI, TA = self.PL1, self.PS1, self.PPI, self.TA
        if 5 <= self.PL2 <= 10:
            RL = 1 if PL1 >= PS1 * 10 else 2
        elif PL1 / (PS1 + 1) > 3:
            RL = 3
        else:
            RL = 2

        if RL == 1:
            if PPI <= 5:
                RH, GF = 2 * TA + 28, 1
            elif PPI < 10.2:
                RH, GF = 2 * TA + 28, 2
            else:
                RH, GF = 2 * TA + 21, 3
        elif RL == 2:
            RH, GF = 2 * TA + 14, (4 if PPI < 18 else 5)
        else:
            RH, GF = 2 * TA, (6 if PPI < 36 else 7)

        self.RL, self.RH, self.RS, self.GF = RL, RH, RH / 2, GF
        self.H = 1 if RH < self.PA / 10 else 0

    # -- Módulos de decisión (misma numeración que la v2.3) -------------------
    # Cada módulo devuelve la lista de códigos que añade a la fórmula.

    def m1A(self):  # Climas áridos (BW), semisecos (BS) y muy fríos E(F)
        if -2 < self.TA < 5:
            return self.m2()
        if self.TC1 < 0:
            return ["E(F)"] + self.m10pre()
        if self.H == 0:
            if self.RS > self.PA / 10:
                return ["BW"] + self.m1B()
            if self.PT > 22.9:
                return ["BS1"] + self.m1B()
            return ["BS0"] + self.m1B()
        return self.m4A()

    def m1B(self):  # Subtipos térmicos de los climas secos B
        TA, TF1, TC1 = self.TA, self.TF1, self.TC1
        if TA > 22:
            return ["(h')" if TF1 > 18 else "(h')h"] + self.m6()
        if TA > 18:
            return ["h'(h)" if TF1 > 10 else "h"] + self.m6()
        if TA > 12:
            if TF1 > -3:
                return ["k'" if TC1 < 18 else "k"] + self.m6()
            return self.m3A()
        return ["k''"] + self.m6()

    def m2(self):  # Climas fríos E
        if self.TF1 > 0 and 0 < self.TC1 < 6.5:
            return ["E(T)C"] + self.m10pre()
        return ["E(T)"] + self.m10pre()

    def m3A(self):  # Climas boreales D (no se presentan en México)
        if self.TF1 < -38:
            c = "Dd"
        elif self.TC1 > 22:
            c = "Da"
        elif self.MD < 4:
            c = "Dc"
        else:
            c = "Db"
        return [c] + self.m3B()

    def m3B(self):
        return ["w" if self.RL == 1 else "f"] + self.m5()

    def m4A(self):  # Cálidos A y semicálidos A(C)
        if self.TF1 > 18:
            return ["A" if self.TA > 22 else "A(C)"] + self.m8A()
        return self.m4B()

    def m4B(self):
        if self.TF1 > -3:
            return self.m4C() if self.TC1 > 6.5 else self.m2()
        return self.m3A()

    def m4C(self):  # Cálidos A y templados C
        TA, TC1 = self.TA, self.TC1
        if TA > 18:
            c = "(A)Ca" if TC1 > 22 else "(A)Cb"
        elif TA > 12:
            c = "Ca" if TC1 > 22 else "Cb"
        elif TA > 5:
            c = "Cc" if self.MD < 4 else "Cb'"
        else:
            c = "EF"
        return [c] + self.m4D()

    def m4D(self):
        if self.PS1 > 40:
            return ["(fm)" if self.PPI < 18 else "(f)"] + self.m5()
        return self.m9()

    def m5(self):  # Oscilación térmica
        OS = self.OS
        if OS <= 5:
            c = "(i)"
        elif OS <= 7:
            c = "(i')"
        elif OS <= 14:
            c = "(e)"
        else:
            c = "(e')"
        return [c] + self.m7()

    def m6(self):
        return [_D7[self.GF]] + self.m5()

    def m7(self):  # Marcha tipo Ganges
        # Nota: compara el número del mes más cálido (TC2) con 6, igual que la v2.3.
        return (["g"] if self.TC2 <= 6 else []) + self.m11()

    def m8A(self):
        # Fiel a la v2.3: el primer bloque calcula una salida que el segundo
        # ``if`` siempre sobrescribe (ver README, "Pendientes").
        if self.PS1 > self.X1:
            if self.PPI < 5:
                c = "m(w)"
            elif self.PPI < 10.2:
                c = "m"
            else:
                c = "m(f)"
            return [c] + self.m5()
        return self.m8B()

    def m8B(self):
        if self.PT > 55.3:
            d = _D4
        elif self.PT > 43.2:
            d = _D5
        else:
            d = _D6
        return [d[self.GF]] + self.m5()

    def m9(self):
        if self.PS1 > (-1) * ((self.PA - 1740) / 31):
            if self.PPI < 5:
                c = "(m)(w)"
            elif self.PPI < 10.2:
                c = "m(f)"
            else:
                c = "(m)(f)"
            return [c] + self.m5()
        return self.m10()

    def m10(self):
        if self.PT > 55:
            d = _D1
        elif self.PT > 43.2:
            d = _D2
        else:
            d = _D3
        return [d[self.GF]] + self.m5()

    def m10pre(self):
        # La v2.3 usa 4000 m aunque la descripción de H dice 3,000 m.
        return (["H"] if self.altura >= 4000 else []) + self.m10()

    def m11(self):  # Canícula (sequía intraestival)
        if self.RL not in (1, 2):
            return []
        P = self.P
        if P[7] < P[6]:
            if P[7] <= P[8] or P[7] <= P[9]:
                self.mescan = "julio"
        elif P[8] < P[9]:
            if P[8] <= P[7] or P[8] <= P[6]:
                self.mescan = "agosto"
        elif P[9] < P[10]:
            if P[9] <= P[8] or P[9] <= P[7]:
                self.mescan = "septiembre"
        return ["w''"] if self.mescan else []


def _describir(componentes, mescan) -> str:
    textos = [DESCRIPCIONES.get(c, c) for c in componentes]
    des = ", ".join(textos)
    if mescan:
        des += " en " + mescan
    return des + "."


def clasificar(temp: Sequence[float], prec: Sequence[float], altitud: float = 1234) -> Resultado:
    """Clasifica el clima de una estación.

    Parámetros
    ----------
    temp : 12 temperaturas medias mensuales en °C, de enero a diciembre.
    prec : 12 precipitaciones totales mensuales en mm, de enero a diciembre.
    altitud : altitud de la estación en m s. n. m. Solo interviene en climas
        fríos E (código H a partir de 4000 m). El valor por omisión, 1234,
        es el mismo que usaba la v2.3 cuando no se capturaba la altitud.

    Lanza ``ValueError`` si los datos no son 12 valores numéricos finitos, o
    si la precipitación anual es 0 o la temperatura media anual redondea a 0.
    """
    temp = _validar("temp", temp)
    prec = _validar("prec", prec)
    try:
        altitud = float(altitud)
    except (TypeError, ValueError):
        raise ValueError("altitud: debe ser un número") from None

    c = _Clasificador(temp, prec, altitud)
    componentes = tuple(c.m1A())
    return Resultado(
        clima="".join(componentes),
        componentes=componentes,
        descripcion=_describir(componentes, c.mescan),
        mes_canicula=c.mescan,
        mes_humedo=MESES[c.PL2], mes_seco=MESES[c.PS2],
        mes_calido=MESES[c.TC2], mes_frio=MESES[c.TF2],
        PL1=c.PL1, PS1=c.PS1, TC1=c.TC1, TF1=c.TF1,
        PA=c.PA, TA=c.TA, PT=c.PT, PPI=c.PPI, PPV=c.PPV, MD=c.MD, OS=c.OS,
        RL=c.RL, RH=c.RH, RS=c.RS, GF=c.GF, H=c.H, X1=c.X1,
        altitud=altitud,
    )
