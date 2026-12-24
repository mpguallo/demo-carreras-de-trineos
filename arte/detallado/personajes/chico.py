"""Nico Escarcha: pelo con mechas blancas y chaqueta azul con turquesa y lima."""
import math

from mathutils import Vector

import base
from personajes import cuerpo as cu

C = cu.CABEZA
CHA = cu.color("nico_chaqueta", (34, 46, 68), 0.6)
TUR = cu.color("nico_turquesa", (32, 196, 204), 0.45)
LIMA = cu.color("nico_lima", (196, 236, 44), 0.45)
PAN = cu.color("nico_pantalon", (44, 47, 56), 0.75)
OJO = cu.color("nico_ojo", (42, 112, 222), 0.12, barniz=1)
VIS = cu.color("nico_visor", (172, 84, 236), 0.07, metal=0.9)


def construir():
    cu.cuerpo(CHA, TUR, PAN, CHA, "negro", mochila="acero_osc")
    cu.fundir([cu.forma([cu.PECHO + Vector((0.08, 0, 0.18)), cu.PECHO + Vector((0.14, 0, 0.42))], [0.24, 0.20], "acero_osc")], "acero_osc")
    for s in (-1, 1):
        base.caja("franja", cu.PECHO + Vector((0.34, s * 0.19, -0.02)), (0.08, 0.20, 0.13), TUR, bisel=0.035)
        base.caja("franja_lima", cu.PECHO + Vector((0.355, s * 0.19, 0.09)), (0.07, 0.20, 0.04), LIMA, bisel=0.012)
        base.cilindro("banda", (0.0, s * 0.82, 2.24), (0.05, s * 0.828, 2.30), 0.15, LIMA)
    base.caja("insignia", cu.PECHO + Vector((0.12, -0.53, 0.02)), (0.13, 0.03, 0.09), "rojo", bisel=0.008)
    cabeza = [cu.bola(C, (0.37, 0.38, 0.41), "piel"), cu.bola(C + Vector((0.10, 0, -0.19)), (0.25, 0.27, 0.20), "piel")]
    cu.fundir(cabeza, "piel", voxel=0.018)
    cu.bola(C + Vector((0.385, 0, -0.06)), (0.06, 0.055, 0.05), "piel")
    base.tubo("sonrisa", [C + Vector((0.325, -0.11, -0.225)), C + Vector((0.355, 0, -0.262)), C + Vector((0.325, 0.11, -0.225))], 0.022, "blanco")
    base.tubo("labio", [C + Vector((0.33, -0.12, -0.225)), C + Vector((0.365, 0, -0.29)), C + Vector((0.33, 0.12, -0.225))], 0.011, "pelo_cafe")
    cu.ojos(C, 0.325, 0.135, 0.045, OJO, 1.0, ceja="pelo_cafe", inclinacion=0.15)
    for s in (-1, 1):
        cu.bola(C + Vector((-0.02, s * 0.39, -0.03)), (0.07, 0.05, 0.10), "piel")
    # Pelo: casco castaño y mechones blancos en punta
    cu.bola(C + Vector((-0.09, 0, 0.11)), (0.39, 0.41, 0.36), "pelo_cafe")
    cu.mechones(C + Vector((-0.09, 0, 0.11)), (0.39, 0.41, 0.36), "pelo_cafe", 150, 0.17, 4,
                filtro=lambda d: d.x < 0.25 or d.z > 0.75)
    mechas = ((0.20, 0.00, 0.34, 0.48, 0.00, 0.72), (0.06, 0.15, 0.40, 0.22, 0.22, 0.86), (0.06, -0.15, 0.40, 0.26, -0.20, 0.84),
              (-0.10, 0.05, 0.42, -0.04, 0.06, 0.93), (-0.22, -0.13, 0.38, -0.36, -0.20, 0.80), (-0.25, 0.14, 0.36, -0.44, 0.22, 0.70),
              (0.14, 0.24, 0.32, 0.36, 0.40, 0.62))
    for x, y, z, tx, ty, tz in mechas:
        a, b = C + Vector((x, y, z - 0.10)), C + Vector((tx * 0.9, ty, tz - 0.08))
        cu.forma([a, a.lerp(b, 0.55) + Vector((0.04, 0, 0.03)), b], [0.18, 0.12, 0.012], "blanco", lados=12)
    base.tubo("banda_frente", [C + Vector((-0.04 + math.cos(i * 0.2244) * 0.385, math.sin(i * 0.2244) * 0.40, 0.21))
                               for i in range(29)], 0.062, CHA, curvo=False, lados=10)
    cu.antiparras(C + Vector((-0.04, 0, 0)), 0.45, 0.28, TUR, VIS, 1.15)
