"""Oruga con tacos, ruedas plateadas y bastidor rojo perforado."""
import math

from mathutils import Vector

import base

C = "Carroceria"
RUEDAS = [(-1.62, 0.43, 0.33), (-0.98, 0.30, 0.19), (-0.42, 0.45, 0.30), (0.32, 0.43, 0.31)]  # x, z, radio
ANCHO = 0.46

# Recorrido de la banda (x, z), en sentido horario
BANDA = [(-1.62, 0.82), (-0.9, 0.80), (-0.3, 0.82), (0.32, 0.81), (0.62, 0.70), (0.72, 0.43), (0.60, 0.17),
         (0.32, 0.06), (-0.6, 0.055), (-1.62, 0.06), (-1.90, 0.17), (-2.02, 0.43), (-1.90, 0.70)]


def _banda():
    pts = base.suavizar([(x, 0, z) for x, z in BANDA + BANDA[:2]], 8)[:len(BANDA) * 8 + 1]
    # Cintas laterales y central
    for y, r in ((-0.40, 0.045), (0.40, 0.045), (0.0, 0.035)):
        base.tubo("Cinta", [p + Vector((0, y, 0)) for p in pts], r, "goma", curvo=False, lados=8)
    largos = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(largos)
    pasos = int(total / 0.135)
    i, previo = 0, 0.0
    for k in range(pasos):
        d = total * k / pasos
        while d > previo + largos[i]:
            previo += largos[i]
            i += 1
        t = (d - previo) / largos[i]
        p = pts[i].lerp(pts[i + 1], t)
        dv = pts[i + 1] - pts[i]
        ang = math.atan2(dv.z, dv.x)
        base.caja("Taco", p, (0.075, ANCHO * 2, 0.075), "goma", bisel=0.02, giro=(0, -ang, 0))
        fuera = Vector((-dv.z, 0, dv.x)).normalized()
        if fuera.dot(p - Vector((-0.65, 0, 0.43))) < 0:
            fuera.negate()
        base.caja("Garra", p + fuera * 0.045, (0.035, ANCHO * 1.7, 0.05), "negro", bisel=0, giro=(0, -ang, 0))


def _rueda(x, z, r, s):
    y = s * 0.34
    base.toro("Llanta", (x, y, z), r - 0.035, 0.045, "goma")
    base.cilindro("Disco", (x, y - 0.04, z), (x, y + 0.04, z), r - 0.05, "aluminio")
    base.toro("Aro", (x, y + s * 0.045, z), r - 0.085, 0.022, "cromo")
    base.cilindro("Cubo", (x, y + s * 0.03, z), (x, y + s * 0.085, z), r * 0.28, "cromo")
    base.cilindro("Eje", (x, y + s * 0.08, z), (x, y + s * 0.11, z), r * 0.11, "negro")
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        cx, cz = x + math.cos(a) * r * 0.55, z + math.sin(a) * r * 0.55
        base.cilindro("Agujero", (cx, y + s * 0.035, cz), (cx, y + s * 0.047, cz), r * 0.11, "negro", bisel=0)


def construir():
    _banda()
    for x, z, r in RUEDAS:
        for s in (-1, 1):
            _rueda(x, z, r, s)
    for s in (-1, 1):
        base.perfil("Bastidor", [(-1.56, 0.24), (-1.48, 0.38), (-0.45, 0.36), (0.20, 0.34), (0.14, 0.22), (-0.6, 0.18)],
                    s * 0.425, s * 0.465, "rojo", C, bisel=0.015)
        for i in range(6):
            x = -1.34 + i * 0.25
            base.cilindro("Perforacion", (x, s * 0.46, 0.28), (x, s * 0.475, 0.28), 0.04, "aluminio")
        base.tubo("RielCromo", [(-1.62, s * 0.47, 0.60), (-0.9, s * 0.47, 0.62), (-0.42, s * 0.47, 0.70), (0.32, s * 0.47, 0.62)],
                  0.022, "cromo")
        for a, b in (((-1.30, 0.34), (-0.85, 0.92)), ((-0.40, 0.45), (-0.05, 0.95)), ((0.32, 0.43), (-0.05, 0.95))):
            base.tubo("Brazo", [(a[0], s * 0.40, a[1]), (b[0], s * 0.36, b[1])], 0.035, "aluminio", curvo=False)
