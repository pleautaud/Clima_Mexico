#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consola de la clasificación climática de Köppen modificada por E. García.

Envoltorio delgado sobre ``clima_koppen.clasificar``: aquí solo se capturan
datos y se imprimen resultados. Funciona en Windows, macOS y Linux.

Modo interactivo (menú, como la v2.3)::

    python clima.py

Modo directo, útil para scripts::

    python clima.py --temp "14.4,15.6,...,14.6" --prec "7.6,5.8,...,6.2" --altitud 2240 [-v]

Programación original: Pablo Leautaud-Valenzuela, 2012-2013. GNU GPL v3.
"""

import argparse
import os
import sys
import webbrowser

from clima_koppen import clasificar

VERSION = "3.0"
URL_NORMALES = "https://smn.conagua.gob.mx/es/informacion-climatologica-por-estado?estado=ver"


def limpiar():
    os.system("cls" if os.name == "nt" else "clear")


def pausa(texto="Presiona <ENTER> para continuar."):
    try:
        input(texto)
    except EOFError:
        pass


def leer_lista(texto):
    """Convierte '18.5, 22, 33.1' en una lista de 12 números o lanza ValueError."""
    if not texto.strip():
        raise ValueError("Este campo no puede quedar en blanco")
    try:
        valores = [float(v) for v in texto.replace(" ", "").split(",") if v != ""]
    except ValueError:
        raise ValueError("Hay un error en los datos introducidos") from None
    if len(valores) != 12:
        raise ValueError(f"Tienes que introducir 12 datos (llegaron {len(valores)})")
    return valores


def leer_altitud(texto):
    texto = texto.strip().lower().rstrip("m.").strip()
    if not texto:
        return 1234  # mismo valor por omisión que la v2.3
    return float(texto)


def pedir_lista(mensaje, ayuda):
    while True:
        print(ayuda)
        print()
        try:
            return leer_lista(input(mensaje))
        except ValueError as e:
            limpiar()
            print(f"{e}.")
            print()
            pausa("Intentalo de nuevo <ENTER>")
            limpiar()


def capturar():
    estacion = input("Cual es el nombre de la estacion? ").strip() or "Sin nombre"
    print()
    while True:
        try:
            altitud = leer_altitud(input("Cual es la altitud (en metros) de la estacion? "))
            break
        except ValueError:
            print("La altitud debe ser un numero, p. ej. 2240.")
    limpiar()
    temp = pedir_lista(
        "Datos temperatura: ",
        "Introduce los datos de temperatura media mensual (en centigrados) separados "
        "por comas, de enero a diciembre, p. ej. \"18.5,22,33.1,...\".",
    )
    limpiar()
    prec = pedir_lista(
        "Datos precipitacion: ",
        "Introduce los datos de precipitacion total mensual (en milimetros) separados "
        "por comas, de enero a diciembre, p. ej. \"7.6,5.8,10.3,...\".",
    )
    limpiar()
    return estacion, temp, prec, altitud


def imprimir(r, estacion="Sin nombre", verboso=False):
    pre = (lambda clave: f"[{clave}] ") if verboso else (lambda clave: "")
    print(f"La climatologia para la estacion {estacion} es la siguiente:")
    print()
    print(f"Clima: {r.clima}")
    print(f"Detalle: {list(r.componentes)}")
    print()
    print(f"Descripcion: Clima {r.descripcion}")
    print()
    print(f"{pre('PL1')}Mes mas lluvioso: {r.mes_humedo} ({r.PL1:.1f} mm)")
    print(f"{pre('PS1')}Mes mas seco: {r.mes_seco} ({r.PS1:.1f} mm)")
    print(f"{pre('TC1')}Mes mas calido: {r.mes_calido} ({r.TC1:.1f} C)")
    print(f"{pre('TF1')}Mes mas frio: {r.mes_frio} ({r.TF1:.1f} C)")
    print()
    print(f"{pre('PA')}Precipitacion anual total: {r.PA:.1f} mm")
    print(f"{pre('TA')}Temperatura media anual: {r.TA:.1f} C")
    print(f"{pre('PT')}Indice Lang (PA/TA): {r.PT:.1f}")
    print(f"{pre('PPI')}% Precip. Invierno: {r.PPI:.1f}")
    print(f"{pre('PPV')}% Precip. Verano: {r.PPV:.1f}")
    print(f"{pre('MD')}Meses con temp. >10*C: {r.MD}")
    print(f"{pre('OS')}Oscilacion anual temp.: {r.OS:.1f}")
    if verboso:
        print()
        print(f"[RL] Regimen de lluvia: {r.RL} ({r.regimen})")
        print(f"[rH] Limite climas secos, humedos y subhumedos: {r.RH:.1f}")
        print(f"[rS] Limite climas aridos y muy aridos: {r.RS:.1f}")
        print(f"[GF] Tipo de clima segun grupo/subgrupo: {r.GF}")
        print(f"[H] Indicador de climas aridos/muy aridos (1): {r.H}")
        print(f"[X1] Calculo para separar climas humedos: {r.X1:.1f}")
    print()


def menu():
    limpiar()
    print("-" * 79)
    print("Sistema de clasificacion climatica de Koppen, modificado por Enriqueta Garcia.")
    print("Programacion por Pablo Leautaud-Valenzuela, Copyright 2012-2026 GNU GPL v3.")
    print(f"v {VERSION}")
    print("-" * 79)
    print()
    print("Que desea hacer?")
    print()
    print("1. Clasificar el clima de una estacion.")
    print("2. Clasificar el clima de una estacion (verboso).")
    print("3. Consultar datos climatologicos")
    print("4. Salir")
    print()
    return input("Indique el numero de opcion: ").strip()


def interactivo():
    while True:
        try:
            opcion = menu()
        except EOFError:
            return
        if opcion in ("1", "2"):
            limpiar()
            estacion, temp, prec, altitud = capturar()
            try:
                imprimir(clasificar(temp, prec, altitud), estacion, verboso=opcion == "2")
            except ValueError as e:
                print(f"No se pudo clasificar: {e}.")
            pausa("Presiona <ENTER> para regresar al menu principal.")
        elif opcion == "3":
            limpiar()
            webbrowser.open(URL_NORMALES, new=2, autoraise=True)
            print("Se esta abriendo la pagina del Servicio Meteorologico Nacional donde puedes")
            print("consultar las normales climatologicas por estado:")
            print(URL_NORMALES)
            print()
            pausa("Presiona <ENTER> para regresar al menu principal.")
        elif opcion == "4":
            return
        else:
            limpiar()
            print("Tienes que escribir un numero del 1 al 4...")
            print()
            pausa("Intenta de nuevo, presiona <ENTER> para continuar.")


def main(argv=None):
    p = argparse.ArgumentParser(description="Clasificacion climatica de Koppen-Garcia.")
    p.add_argument("--temp", help="12 temperaturas medias mensuales (C), separadas por comas")
    p.add_argument("--prec", help="12 precipitaciones mensuales (mm), separadas por comas")
    p.add_argument("--altitud", default="", help="altitud en metros (por omision 1234)")
    p.add_argument("--estacion", default="Sin nombre", help="nombre de la estacion")
    p.add_argument("-v", "--verboso", action="store_true", help="muestra parametros internos")
    a = p.parse_args(argv)

    if a.temp is None and a.prec is None:
        interactivo()
        return 0
    if a.temp is None or a.prec is None:
        p.error("--temp y --prec van juntos")
    try:
        r = clasificar(leer_lista(a.temp), leer_lista(a.prec), leer_altitud(a.altitud))
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    imprimir(r, a.estacion, a.verboso)
    return 0


if __name__ == "__main__":
    sys.exit(main())
