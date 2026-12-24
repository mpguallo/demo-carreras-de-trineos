"""Mila Canela: osa con chaqueta morada y orejeras."""
from mathutils import Vector

import base
from personajes import cuerpo as cu

C = cu.CABEZA
PEL = cu.color("mila_pelo", (188, 114, 62), 0.85)
CLA = cu.color("mila_hocico", (240, 208, 168), 0.8)
MOR = cu.color("mila_morado", (134, 68, 194), 0.5)
MAR = cu.color("mila_marino", (42, 46, 80), 0.7)
ROS = cu.color("mila_rosa", (244, 148, 172), 0.6)
OJO = cu.color("mila_ojo", (112, 66, 36), 0.12, barniz=1)


def construir():
    cu.cuerpo(MOR, "blanco", MAR, MOR, "blanco", grosor=1.05, mochila=MAR)
    cu.bola(cu.PECHO + Vector((0.05, 0, 0.32)), (0.30, 0.34, 0.14), "blanco", 4, ruido=0.07, semilla=3)
    cu.fundir([cu.bola(C, (0.41, 0.46, 0.41), PEL)], PEL, voxel=0.02)
    cu.mechones(C, (0.41, 0.46, 0.41), PEL, 150, 0.10, 8, filtro=lambda d: d.x < 0.3)
    cu.bola(C + Vector((0.34, 0, -0.13)), (0.19, 0.23, 0.16), CLA)
    cu.bola(C + Vector((0.53, 0, -0.08)), (0.06, 0.085, 0.055), "pupila")
    base.tubo("boca", [C + Vector((0.47, -0.09, -0.19)), C + Vector((0.52, 0, -0.215)), C + Vector((0.47, 0.09, -0.19))], 0.012, "pupila")
    cu.ojos(C, 0.355, 0.165, 0.06, OJO, 1.05, ceja=OJO, inclinacion=0.1)
    for s in (-1, 1):
        cu.bola(C + Vector((-0.04, s * 0.32, 0.36)), (0.11, 0.17, 0.17), PEL)
        cu.bola(C + Vector((0.05, s * 0.32, 0.36)), (0.05, 0.10, 0.10), ROS)
        base.cilindro("orejera", C + Vector((-0.04, s * 0.42, 0.0)), C + Vector((-0.04, s * 0.54, 0.0)), 0.15, MOR, bisel=0.05)
    base.tubo("diadema", [C + Vector((-0.04, -0.49, 0.06)), C + Vector((-0.04, -0.28, 0.42)), C + Vector((-0.04, 0, 0.48)),
                          C + Vector((-0.04, 0.28, 0.42)), C + Vector((-0.04, 0.49, 0.06))], 0.038, "blanco")
