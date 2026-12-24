"""Rampa turbo, letreros de madera, arco de control, farol y regalo."""
import math

import bmesh
from mathutils import Vector

import base
import comun as c


def _banderin(pos, color, alto=1.2):
    x, y, z = pos
    c.palo((x, y, z), (x, y, z + alto), 0.07, "madera_osc", lados=6)
    base.perfil("tela", [(x, z + alto), (x - 0.75, z + alto - 0.22), (x, z + alto - 0.45)], y - 0.02, y + 0.02, color, bisel=0)


def rampa():
    largo, alto, medio = 6.0, 1.5, 2.6
    base.perfil("cuerpo", [(-3, 0.02), (3, alto), (3, alto - 0.3), (-2.0, 0.02)], -medio, medio, "madera")
    ang = math.atan2(alto, largo)
    for i in range(9):
        x = -2.75 + i * 0.68
        c.caja((x, 0, (x + 3) * alto / largo + 0.06), (0.60, medio * 2 - 0.3, 0.07), "madera_clara" if i % 2 else "madera",
               0.02, (0, -ang, 0))
    for x0 in (-2.2, -0.6, 1.0):
        bm = bmesh.new()
        pts = [(x0 + 1.3, 0), (x0, 1.7), (x0, 0.9), (x0 + 0.6, 0), (x0, -0.9), (x0, -1.7)]
        vs = [bm.verts.new((x, y, (x + 3) * alto / largo + 0.13)) for x, y in pts]
        bm.faces.new(vs)
        base.objeto("flecha", bm, "bombillo_amarillo", suave=False)
    for y in (-medio, medio):
        c.palo((-3, y, 0.15), (3, y, alto + 0.15), 0.2, "madera_osc")
        for x in (0.2, 2.9):
            z = (x + 3) * alto / largo
            c.palo((x, y, 0), (x, y, z + 0.45), 0.2, "madera_osc")
            c.nieve((x, y, z + 0.5), (0.3, 0.3, 0.17), 3)
        _banderin((-2.8, y, 0.1), "naranja_vivo")
        _banderin((2.9, y, alto + 0.4), "naranja_vivo")
        c.nieve((-1.4, y * 1.15, 0.02), (1.7, 0.55, 0.3), 5)


def letrero():
    c.palo((0, 0, 0), (0, 0, 4.6), 0.24, "madera")
    c.nieve((0, 0, 4.65), (0.36, 0.36, 0.22), 1)
    for i, (txt, color, z, s) in enumerate((("← CURVA", "turquesa", 3.85, -1), ("CARRERA →", "naranja_vivo", 2.85, 1),
                                            ("ATAJO →", "amarillo_vivo", 1.9, 1))):
        punta = s * 1.75
        base.perfil("tabla", [(-punta * 0.8, z - 0.38), (punta * 0.7, z - 0.38), (punta, z), (punta * 0.7, z + 0.38),
                              (-punta * 0.8, z + 0.38)], -0.34, -0.20, color, bisel=0.05)
        c.letrero(txt, (s * 0.05, -0.37, z), 0.42, "blanco", "-y")
        c.nieve((-s * 0.5, -0.27, z + 0.42), (0.7, 0.14, 0.09), i)
    c.palo((0, 0, 4.25), (1.3, 0, 4.25), 0.09, "madera_osc")
    c.caja((1.3, 0, 3.75), (0.34, 0.34, 0.46), "ventana", 0.05)
    c.palo((1.3, 0, 3.98), (1.3, 0, 4.2), 0.3, "negro", lados=4, r2=0.02)
    c.nieve((0, 0, 0.05), (1.2, 1.2, 0.35), 4)


def arco():
    """Arco de control que cruza toda la pista."""
    for y in (-9.6, 9.6):
        for dx, dy in ((-1.6, 0), (1.6, 0), (0, math.copysign(1.4, y))):
            c.palo((dx, y + dy, 0), (0, y, 4.2), 0.3, "madera_osc", lados=8)
        c.palo((0, y, 0), (0, y, 10.4), 0.42, "madera")
        c.nieve((0, y, 0.05), (2.2, 2.0, 0.5), 3)
        c.nieve((0, y, 10.45), (0.6, 0.6, 0.35), 2)
        c.caja((-0.5, y, 4.8), (0.45, 0.6, 1.7), "negro", 0.1)
        for k, color in enumerate(("bombillo_rojo", "bombillo_amarillo", "bombillo_verde")):
            c.bola((-0.74, y, 5.35 - k * 0.55), (0.1, 0.2, 0.2), color, 2)
    c.palo((0, -10.4, 9.5), (0, 10.4, 9.5), 0.45, "madera")
    for k in range(9):
        c.nieve((0, -8 + k * 2.0, 9.95), (0.55, 1.2, 0.3), k)
    c.caja((0, 0, 8.0), (0.18, 10.5, 2.0), "turquesa", 0.05)
    for y in (-4.6, 4.6):
        c.caja((-0.02, y, 8.0), (0.2, 0.5, 2.02), "rojo_vivo", 0.02)
    c.letrero("CHECKPOINT", (-0.13, 0, 8.0), 1.25, "amarillo_vivo")
    colores = ("rojo_vivo", "amarillo_vivo", "turquesa", "naranja_vivo")
    for i in range(22):
        y = -9.0 + i * 0.86
        z = 11.6 - 0.9 * (1 - (y / 9.5) ** 2)
        base.perfil("banderin", [(-0.03, z), (0.03, z), (0.0, z - 0.02)], y - 0.3, y + 0.3, colores[i % 4], bisel=0)
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in ((0, y - 0.32, z), (0, y + 0.32, z), (0, y, z - 0.75))])
        base.objeto("tri", bm, colores[i % 4], suave=False)
    base.tubo("cuerda", [(0, -9.6, 11.6), (0, 0, 10.7), (0, 9.6, 11.6)], 0.04, "cuerda")
    for y in (-9.6, 9.6):
        c.palo((0, y, 10.4), (0, y, 12.4), 0.09, "madera_osc", lados=6)
        for i in range(4):
            for j in range(3):
                c.caja((0, y + 0.22 + i * 0.3, 12.25 - j * 0.3), (0.05, 0.3, 0.3), "negro" if (i + j) % 2 else "blanco", 0)


def farol():
    c.baston((0, 0, 0), 4.2, 0.17, (0, -1))
    c.caja((0, -1.22, 3.2), (0.42, 0.42, 0.55), "ventana", 0.06)
    c.palo((0, -1.22, 3.47), (0, -1.22, 3.75), 0.36, "negro", lados=4, r2=0.02)
    c.nieve((0, 0, 0.05), (0.7, 0.7, 0.28), 6)


def regalo():
    """Premio de la pista: llena el turbo."""
    c.regalo((0, 0, -0.65), 1.3, "rojo_vivo", "bombillo_amarillo")


def arbol():
    c.arbolito((0, 0, 0), 5.0)
    c.regalo((1.6, -0.9, 0), 0.8, "turquesa", "blanco", 0.4)
    c.regalo((-1.5, -1.1, 0), 0.65, "morado", "amarillo_vivo", -0.3)
    c.nieve((0, 0, 0.02), (2.6, 2.4, 0.3), 2)


def _muneco(x, y, z, k):
    """Espectador pequeño: pingüino, muñeco de nieve o niño abrigado."""
    color = ("rojo_vivo", "turquesa", "amarillo_vivo", "morado", "naranja_vivo", "verde_hoja")[k % 6]
    cuerpo = ("negro", "blanco", color)[k % 3]
    c.bola((x, y, z + 0.45), (0.42, 0.42, 0.5), cuerpo, 1)
    c.bola((x, y, z + 1.12), (0.32, 0.32, 0.32), "crema" if k % 3 == 2 else cuerpo, 1)
    c.palo((x, y, z + 1.36), (x, y, z + 1.75), 0.26, color, lados=8, r2=0.02)
    for s in (-1, 1):
        c.palo((x + s * 0.3, y, z + 0.75), (x + s * 0.62, y, z + 1.25), 0.08, color, lados=5)


def meta():
    """Gran arco de llegada, con graderías y público a los lados."""
    for lado in (-1, 1):
        y = lado * 10.2
        for k in range(14):
            c.palo((0, y, k * 0.8), (0, y, (k + 1) * 0.8), 0.75, "rojo_vivo" if k % 2 else "blanco", lados=14)
        c.bola((0, y, 11.8), (1.0, 1.0, 1.0), "bombillo_amarillo", 2)
        c.nieve((0, y, 0.1), (2.0, 2.0, 0.55), 3)
        for i, (dz, dy, color) in enumerate(((13.2, 0.0, "rojo_vivo"), (13.9, 0.9, "turquesa"), (12.9, 1.4, "amarillo_vivo"))):
            c.palo((0, y, 11.8), (0, y + lado * dy, dz), 0.03, "cuerda", lados=4)
            c.bola((0, y + lado * dy, dz + 0.55), (0.55, 0.55, 0.68), color, 2)
        # Graderías con espectadores mirando la pista
        for fila in range(3):
            yf = lado * (13.6 + fila * 1.5)
            c.caja((-1.5, yf, 0.45 + fila * 0.55), (13.0, 1.5, 0.9 + fila * 1.1), "madera" if fila % 2 else "madera_osc", 0.1)
            for k in range(7):
                _muneco(-7.2 + k * 1.9 + (fila % 2) * 0.6, yf, 0.9 + fila * 1.1, k + fila * 2 + (lado > 0))
        for x in (-8.3, 5.3):
            c.palo((x, lado * 16.6, 0), (x, lado * 16.6, 7.4), 0.2, "madera_osc")
        c.caja((-1.5, lado * 15.4, 7.5), (14.2, 4.0, 0.35), "rojo_vivo" if lado < 0 else "turquesa", 0.1)
        c.nieve((-1.5, lado * 15.6, 7.75), (7.0, 2.0, 0.5), 7)
        c.guirnalda([(-8.4, lado * 13.4, 7.2), (-5, lado * 13.4, 6.6), (-1.5, lado * 13.4, 7.2), (2, lado * 13.4, 6.6), (5.4, lado * 13.4, 7.2)], 0.7, 0.18)
    c.caja((0, 0, 10.6), (0.7, 19.6, 2.6), "rojo_vivo", 0.2)
    for i in range(24):
        for j, z in enumerate((9.05, 12.15)):
            c.caja((0, -9.4 + i * 0.818, z), (0.72, 0.818, 0.55), "negro" if (i + j) % 2 else "blanco", 0)
    for s, cara in ((-1, "-x"), (1, "+x")):
        c.letrero("★ META ★", (s * 0.42, 0, 10.6), 2.3, "bombillo_amarillo", cara)
        c.guirnalda([(s * 0.6, -9.8, 8.7), (s * 0.6, -5, 8.2), (s * 0.6, 0, 8.7), (s * 0.6, 5, 8.2), (s * 0.6, 9.8, 8.7)], 0.75, 0.2)


MODELOS = {"meta": meta, "rampa": rampa, "letrero": letrero, "arco": arco, "farol": farol, "regalo": regalo, "arbol": arbol}
