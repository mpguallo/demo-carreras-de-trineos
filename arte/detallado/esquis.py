"""Esquís con punta curva, asa roja, soportes de aluminio y suspensión."""
import bmesh
from mathutils import Vector

import base

C = "Carroceria"

# Línea central del esquí en (x, z): cola, apoyo y punta levantada
LINEA = [(0.82, 0.16), (0.98, 0.075), (1.40, 0.06), (2.20, 0.06), (2.62, 0.11), (2.92, 0.27), (3.10, 0.50), (3.14, 0.62)]


def _tabla(y):
    pts = base.suavizar([(x, 0, z) for x, z in LINEA], 6)
    bm, anillos = bmesh.new(), []
    for i, p in enumerate(pts):
        t = i / (len(pts) - 1)
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = Vector((-d.z, 0, d.x))
        ancho = 0.18 * min(1.0, 0.45 + t * 4) * (1.0 if t < 0.82 else max(0.12, (1 - t) / 0.18))
        anillos.append([bm.verts.new(p + Vector((0, y + ancho * a, 0)) + n * b)
                        for a, b in ((-1, -0.035), (1, -0.035), (1, 0.02), (0.55, 0.05), (-0.55, 0.05), (-1, 0.02))])
    base.coser(bm, anillos)
    base.objeto("Esqui", bm, "negro", bisel=0.008)


def _esqui(s):
    y = s * 1.08
    _tabla(y)
    base.perfil("Lomo", [(1.02, 0.10), (1.22, 0.24), (1.78, 0.24), (2.30, 0.14), (2.34, 0.09), (1.02, 0.09)],
                y - 0.105, y + 0.105, "rojo", C, bisel=0.035)
    base.tubo("Asa", [(1.74, y, 0.20), (2.02, y, 0.46), (2.36, y, 0.66), (2.72, y, 0.70), (2.96, y, 0.56),
                      (3.05, y, 0.36), (2.94, y, 0.27)], 0.068, "rojo", C, lados=16)
    for x in (1.26, 2.12):
        base.cilindro("Tornillo", (x, y - 0.13, 0.16), (x, y + 0.13, 0.16), 0.032, "cromo")
    # Soporte en bloque y vástago
    base.perfil("Soporte", [(1.28, 0.22), (1.36, 0.46), (1.56, 0.46), (1.68, 0.22)], y - 0.13, y + 0.13, "aluminio", bisel=0.03)
    base.cilindro("Pivote", (1.46, y - 0.17, 0.38), (1.46, y + 0.17, 0.38), 0.05, "cromo")
    base.caja("Horquilla", (1.46, y, 0.56), (0.17, 0.19, 0.18), "aluminio", bisel=0.035)
    base.tubo("Vastago", [(1.46, y, 0.62), (1.40, y, 1.02)], 0.062, "cromo", curvo=False)
    base.cilindro("Fuelle", (1.44, y, 0.70), (1.42, y, 0.86), 0.090, "aluminio")
    base.caja("Cabeza", (1.39, y, 1.04), (0.17, 0.17, 0.17), "aluminio", bisel=0.04)
    base.cilindro("PernoCabeza", (1.39, y - 0.11, 1.04), (1.39, y + 0.11, 1.04), 0.04, "negro")
    # Brazos hacia el chasis
    base.tubo("BrazoAlto", [(1.39, y, 1.04), (1.12, s * 0.55, 0.92)], 0.048, "cromo", curvo=False)
    base.tubo("BrazoBajo", [(1.46, y, 0.58), (1.05, s * 0.52, 0.66)], 0.048, "aluminio", curvo=False)
    base.tubo("Tirante", [(1.44, y, 0.66), (0.62, s * 0.55, 0.80)], 0.028, "cromo", curvo=False)


def construir():
    for s in (-1, 1):
        _esqui(s)
    base.tubo("Travesano", [(1.05, -0.55, 0.68), (1.05, 0.55, 0.68)], 0.05, "acero_osc", curvo=False)
