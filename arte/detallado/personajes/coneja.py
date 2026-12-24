"""Sofi Estrella: coneja blanca con chaqueta dorada."""
import math

from mathutils import Vector

import base
from personajes import cuerpo as cu

C = cu.CABEZA
PEL = cu.color("sofi_pelo", (238, 242, 252), 0.85)
ORO = cu.color("sofi_dorado", (242, 184, 34), 0.3, metal=0.45)
MAR = cu.color("sofi_marino", (44, 48, 86), 0.7)
ROS = cu.color("sofi_rosa", (246, 146, 176), 0.6)
OJO = cu.color("sofi_ojo", (136, 80, 214), 0.12, barniz=1)


def construir():
    cu.cuerpo(ORO, "blanco", MAR, ORO, "blanco", grosor=0.95, mochila=MAR)
    cu.bola(cu.PECHO + Vector((0.05, 0, 0.32)), (0.27, 0.31, 0.13), "blanco", 4, ruido=0.08, semilla=6)
    cu.fundir([cu.bola(C, (0.38, 0.42, 0.39), PEL), cu.bola(C + Vector((0.12, -0.16, -0.14)), (0.2, 0.2, 0.15), PEL),
               cu.bola(C + Vector((0.12, 0.16, -0.14)), (0.2, 0.2, 0.15), PEL)], PEL, voxel=0.02)
    cu.bola(C + Vector((0.34, 0, -0.14)), (0.13, 0.19, 0.11), "blanco")
    cu.bola(C + Vector((0.475, 0, -0.085)), (0.038, 0.056, 0.034), ROS)
    base.tubo("boca", [C + Vector((0.45, -0.07, -0.18)), C + Vector((0.475, 0, -0.20)), C + Vector((0.45, 0.07, -0.18))], 0.010, "pupila")
    for s in (-1, 1):
        base.caja("diente", C + Vector((0.462, s * 0.026, -0.23)), (0.02, 0.045, 0.06), "blanco", bisel=0.008)
    cu.ojos(C, 0.33, 0.155, 0.05, OJO, 1.2, ceja="pupila", inclinacion=0.0)
    for s in (-1, 1):
        raiz = C + Vector((-0.06, s * 0.17, 0.28))
        medio = C + Vector((-0.14, s * 0.27, 0.72))
        punta = C + Vector((-0.30, s * 0.33, 1.10))
        cu.forma([raiz, medio, punta], [(0.11, 0.07), (0.15, 0.065), (0.04, 0.03)], PEL, lados=14)
        cu.forma([raiz + Vector((0.075, 0, 0.08)), medio + Vector((0.065, 0, 0)), punta + Vector((0.035, 0, -0.08))],
                 [(0.045, 0.018), (0.085, 0.018), (0.02, 0.01)], ROS, lados=10)
    cu.antiparras(C + Vector((-0.03, 0, 0)), 0.43, 0.24, ORO, "parabrisas_sofi", 1.05)
    centro = cu.PECHO + Vector((0.44, 0.22, 0.04))
    for i in range(5):
        a = i * 2 * math.pi / 5
        base.cilindro("estrella", centro, centro + Vector((0.02, math.sin(a) * 0.14, math.cos(a) * 0.14)), 0.045, "blanco", r2=0.002)
    cu.bola(cu.CADERA + Vector((-0.42, 0, 0.0)), 0.20, PEL, 4, ruido=0.12, semilla=9)


cu.color("parabrisas_sofi", (150, 215, 248), 0.06, metal=0.7)
