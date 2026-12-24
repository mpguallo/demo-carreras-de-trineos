"""Adornos opcionales del garaje, en las mismas medidas que la moto."""
import math

import base
import comun as c


def luces():
    for s in (-1, 1):
        c.guirnalda([(2.45, s * 0.35, 1.45), (1.8, s * 0.62, 1.55), (0.9, s * 0.66, 1.62), (0.1, s * 0.55, 1.62),
                     (-0.9, s * 0.50, 1.55), (-2.0, s * 0.46, 1.55)], 0.27, 0.065)
    c.guirnalda([(0.2, -0.95, 2.44), (0.35, -0.4, 2.56), (0.42, 0, 2.5), (0.35, 0.4, 2.56), (0.2, 0.95, 2.44)], 0.24, 0.055)


def renos():
    for s in (-1, 1):
        base.tubo("asta", [(1.55, s * 0.18, 1.70), (1.55, s * 0.42, 2.15), (1.38, s * 0.62, 2.55), (1.45, s * 0.72, 2.95)],
                  0.065, "madera_osc", lados=8)
        for a, b in (((1.55, s * 0.40, 2.10), (1.85, s * 0.50, 2.42)), ((1.42, s * 0.57, 2.42), (1.62, s * 0.88, 2.62))):
            base.tubo("punta", [a, b], 0.048, "madera_osc", curvo=False, lados=8)
    c.bola((2.95, 0, 1.00), (0.20, 0.22, 0.22), "bombillo_rojo", 3)


def bandera():
    c.palo((-2.05, 0.30, 1.0), (-2.45, 0.30, 4.1), 0.045, "aluminio")
    for i in range(6):
        for j in range(4):
            x = -2.45 - 0.14 - i * 0.24
            y = 0.30 + math.sin(i * 1.1) * 0.07
            c.caja((x, y, 3.92 - j * 0.24), (0.245, 0.035, 0.245), "negro" if (i + j) % 2 else "blanco", 0)
    c.bola((-2.45, 0.30, 4.18), (0.09,) * 3, "bombillo_amarillo", 2)


def saco():
    c.bola((-2.05, 0, 2.05), (0.52, 0.55, 0.55), "rojo_vivo", 3, arrugas=0.05, semilla=3)
    c.bola((-2.05, 0, 2.62), (0.2, 0.2, 0.14), "rojo_vivo", 2)
    base.toro("lazo", (-2.05, 0, 2.55), 0.16, 0.04, "amarillo_vivo")
    for i, (x, y, color) in enumerate(((-1.92, 0.12, "turquesa"), (-2.18, -0.1, "verde_hoja"), (-2.02, -0.18, "morado"))):
        c.regalo((x, y, 2.56 + i * 0.05), 0.28, color, "blanco", i * 0.8)


MODELOS = {"luces": luces, "renos": renos, "bandera": bandera, "saco": saco}
