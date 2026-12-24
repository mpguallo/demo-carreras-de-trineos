"""Vallas, hielo, troncos, conos, llanta y bola de nieve."""
import math

import bmesh
from mathutils import Vector

import base
import comun as c


def _tabla_rayada(y0, y1, z, x=0.0, alto=0.42):
    largo = y1 - y0
    c.caja((x, (y0 + y1) / 2, z), (0.16, largo, alto), "blanco", 0.03)
    n = int(largo / 0.8)
    paso, h = largo / n, alto / 2 * 0.98
    for i in range(n):
        y = y0 + i * paso
        bm = bmesh.new()
        sec = [(y, z - h), (y + paso * 0.45, z - h), (min(y1, y + paso * 0.95), z + h), (y + paso * 0.5, z + h)]
        base.coser(bm, [[bm.verts.new((x + dx, a, b)) for a, b in sec] for dx in (-0.088, 0.088)])
        base.objeto("franja", bm, "rojo_vivo", suave=False)
    c.nieve((x, (y0 + y1) / 2, z + alto * 0.55), (0.2, largo * 0.42, 0.12), 7)


def valla():
    for y in (-2.2, 2.2):
        c.palo((0, y, 0), (0, y, 2.2), 0.24, "madera")
        c.nieve((0, y, 2.25), (0.34, 0.34, 0.22), 2)
        c.nieve((0, y, 0.05), (0.75, 0.75, 0.3), 3)
        for z in (0.85, 1.65):
            base.toro("cuerda", (0, y, z), 0.26, 0.05, "cuerda")
    _tabla_rayada(-2.6, 2.6, 0.85, -0.22)
    _tabla_rayada(-2.6, 2.6, 1.65, -0.22)


def barrera():
    for y in (-1.6, 1.6):
        for s in (-1, 1):
            c.palo((s * 0.75, y, 0), (-s * 0.12, y, 1.9), 0.13, "madera_osc", lados=6)
        c.nieve((0, y, 1.95), (0.25, 0.25, 0.18), 4)
    _tabla_rayada(-2.0, 2.0, 0.8, -0.5)
    _tabla_rayada(-2.0, 2.0, 1.5, -0.27)
    c.nieve((0, 0, 0.02), (1.1, 2.3, 0.18), 5)


def hielo():
    rocas = [((0, 0, 1.3), (1.2, 1.2, 1.8)), ((0.2, 1.3, 0.75), (0.85, 0.85, 1.05)), ((-0.2, -1.35, 0.85), (0.9, 0.9, 1.15)),
             ((-0.9, 0.5, 0.45), (0.55, 0.55, 0.65)), ((-0.85, -0.55, 0.35), (0.45, 0.45, 0.5))]
    for i, (p, r) in enumerate(rocas):
        c.bola(p, r, "hielo", 1, aplastar=0.7, arrugas=0.16, semilla=i + 11, suave=False)
        c.nieve((p[0], p[1], p[2] + r[2] * 0.82), (r[0] * 0.72, r[1] * 0.72, r[2] * 0.22), i)
        if i < 3:
            c.carambanos((p[0] - r[0] * 0.75, p[1] - 0.4, p[2] + r[2] * 0.72), (p[0] - r[0] * 0.75, p[1] + 0.4, p[2] + r[2] * 0.72),
                         4, 0.6, "nieve", 0.1, i)
    c.nieve((0, 0, 0.05), (1.9, 2.5, 0.3), 9)


def _tronco(a, b, r):
    c.palo(a, b, r, "madera_osc", lados=14)
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    for p, s in ((a, -1), (b, 1)):
        c.palo(p, p + d * s * 0.04, r * 0.86, "madera_clara", lados=14)
        c.palo(p + d * s * 0.02, p + d * s * 0.06, r * 0.45, "madera", lados=10)
    for k in range(4):
        p = a.lerp(b, 0.14 + k * 0.24)
        c.nieve(p + Vector((0, 0, r * 0.85)), (r * 0.85, (b - a).length * 0.11, r * 0.38), k + 2)


def tronco():
    _tronco((0.0, -2.7, 0.62), (0.0, 2.7, 0.62), 0.62)
    c.palo((0, 0.6, 0.9), (-0.5, 1.0, 1.9), 0.17, "madera_osc", r2=0.1)
    c.palo((-0.3, 0.83, 1.45), (-0.7, 0.7, 1.8), 0.09, "madera_osc", r2=0.05)
    for y in (-1.7, 1.9):
        for k in range(5):
            c.palo((-0.55, y, 0.75), (-1.15, y - 0.5 + k * 0.25, 0.55 + (k % 2) * 0.2), 0.09, "verde_pino", lados=5, r2=0.0)
    c.nieve((0, -1.9, 0.02), (1.0, 1.1, 0.22), 8)
    c.nieve((0, 1.9, 0.02), (1.0, 1.1, 0.22), 9)


def cono():
    c.caja((0, 0, 0.09), (1.25, 1.25, 0.18), "naranja_vivo", 0.08)
    radios = [(0.16, 0.46), (0.55, 0.37), (0.90, 0.30), (1.25, 0.23), (1.75, 0.11)]
    colores = ["naranja_vivo", "blanco", "naranja_vivo", "blanco"]
    for (z0, r0), (z1, r1), color in zip(radios, radios[1:], colores):
        c.palo((0, 0, z0), (0, 0, z1), r0, color, lados=16, r2=r1)
    c.nieve((0, 0, 1.76), (0.17, 0.17, 0.12), 3)
    c.nieve((0.35, -0.3, 0.2), (0.3, 0.26, 0.09), 4)


def llanta():
    for i, z in enumerate((0.35, 0.85)):
        for k in range(16):
            a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            base.tubo("llanta", [(math.cos(a0) * 0.95, math.sin(a0) * 0.95, z), (math.cos((a0 + a1) / 2) * 0.95,
                      math.sin((a0 + a1) / 2) * 0.95, z), (math.cos(a1) * 0.95, math.sin(a1) * 0.95, z)],
                      0.32, "rojo_vivo" if (k + i) % 4 < 2 else "blanco", curvo=False, lados=10)
    base.tubo("borde", [(math.cos(i * 0.314) * 0.78, math.sin(i * 0.314) * 0.78, 1.12) for i in range(21)], 0.16, "goma", curvo=False)
    for k in range(9):
        a = 2 * math.pi * k / 9
        c.nieve((math.cos(a) * 0.98, math.sin(a) * 0.98, 1.16), (0.36, 0.36, 0.13), k)
    c.nieve((0, 0, 0.05), (1.7, 1.7, 0.22), 12)


def bola_nieve():
    """Centrada en el origen para que pueda rodar."""
    c.bola((0, 0, 0), (1.35, 1.35, 1.35), "nieve", 3, arrugas=0.035, semilla=21)
    for k in range(14):
        a, b = k * 2.4, math.acos(1 - 2 * (k + 0.5) / 14)
        d = Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))
        c.bola(d * 1.27, (0.32, 0.32, 0.32), "nieve", 2, arrugas=0.1, semilla=k)
    for k in range(6):
        d = Vector((math.cos(k * 1.7), math.sin(k * 2.9), math.cos(k * 1.1))).normalized()
        c.bola(d * 1.46, (0.14, 0.14, 0.14), "hielo_claro", 1)


MODELOS = {"valla": valla, "barrera": barrera, "hielo": hielo, "tronco": tronco, "cono": cono, "llanta": llanta,
           "bolanieve": bola_nieve}
