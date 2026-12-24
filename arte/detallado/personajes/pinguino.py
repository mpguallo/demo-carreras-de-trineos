"""Teo Jengibre: pingüino robot con visor, chaqueta roja y cohete."""
import math

from mathutils import Vector

import base
from personajes import cuerpo as cu

C = cu.CABEZA + Vector((0, 0, -0.04))
NEG = cu.color("teo_plumas", (32, 40, 62), 0.45)
B = cu.color("teo_blanco", (246, 248, 252), 0.6)
ROJ = cu.color("teo_rojo", (214, 36, 44), 0.45)
NAR = cu.color("teo_pico", (250, 152, 26), 0.35)
CI = cu.color("teo_luz", (70, 220, 255), 0.2, brillo=2.5)
VIS = cu.color("teo_visor", (20, 46, 76), 0.06, metal=0.6)
CUE = cu.color("teo_cuero", (132, 86, 50), 0.55)


def construir():
    cu.cuerpo(ROJ, NEG, NEG, NAR, NEG, grosor=1.08, mochila="aluminio")
    cu.bola(cu.CADERA + Vector((0.20, 0, 0.16)), (0.36, 0.34, 0.28), B)
    cu.bola(cu.PECHO + Vector((0.08, 0, 0.36)), (0.24, 0.30, 0.14), B)
    copo = cu.PECHO + Vector((0.49, -0.20, 0.06))
    for i in range(3):
        d = Vector((0, math.cos(i * 1.047), math.sin(i * 1.047))) * 0.12
        base.tubo("copo", [copo - d, copo + d], 0.018, B, curvo=False, lados=6)
    base.cilindro("insignia", cu.PECHO + Vector((0.46, 0.22, 0.04)), cu.PECHO + Vector((0.50, 0.23, 0.04)), 0.085, "azul")
    cu.bola(C, (0.44, 0.49, 0.45), NEG, 4)
    cu.bola(C + Vector((0.14, 0, -0.14)), (0.33, 0.41, 0.28), B)
    cu.bola(C + Vector((0.25, 0, 0.07)), (0.24, 0.39, 0.21), VIS, 4)
    for s in (-1, 1):
        cu.bola(C + Vector((0.475, s * 0.15, 0.085)), (0.025, 0.078, 0.092), CI)
        base.cilindro("auricular", C + Vector((-0.02, s * 0.44, 0.02)), C + Vector((-0.02, s * 0.57, 0.02)), 0.15, "aluminio", bisel=0.03)
        base.cilindro("luz_auricular", C + Vector((-0.02, s * 0.57, 0.02)), C + Vector((-0.02, s * 0.59, 0.02)), 0.075, CI)
    base.tubo("marco_visor", [C + Vector((0.40, -0.31, 0.16)), C + Vector((0.49, 0, 0.23)), C + Vector((0.40, 0.31, 0.16))], 0.028, B)
    cu.forma([C + Vector((0.36, 0, -0.11)), C + Vector((0.54, 0, -0.13)), C + Vector((0.70, 0, -0.17))],
             [(0.15, 0.085), (0.095, 0.05), (0.012, 0.012)], NAR)
    cu.forma([C + Vector((0.34, 0, -0.20)), C + Vector((0.56, 0, -0.22))], [(0.095, 0.035), (0.02, 0.015)], NAR)
    cu.antiparras(C + Vector((-0.04, 0, 0)), 0.49, 0.36, CUE, "parabrisas_teo", 1.05)
    # Cohete en la espalda
    a = cu.PECHO + Vector((-0.66, 0, -0.38))
    arriba = a + Vector((-0.20, 0, 0.66))
    base.cilindro("cohete", a, arriba, 0.21, "aluminio", bisel=0.03)
    base.cilindro("punta", arriba, arriba + Vector((-0.12, 0, 0.40)), 0.21, ROJ, r2=0.01)
    base.cilindro("tobera", a + Vector((0.04, 0, -0.14)), a, 0.17, "acero_osc", r2=0.13)
    base.cilindro("llama", a + Vector((0.18, 0, -0.62)), a + Vector((0.04, 0, -0.14)), 0.005, CI, r2=0.13)
    cu.bola(a.lerp(arriba, 0.6) + Vector((-0.16, -0.14, 0)), 0.07, CI)
    for s in (-1, 1):
        base.caja("aleta", a + Vector((-0.04, s * 0.27, 0.10)), (0.20, 0.13, 0.30), ROJ, bisel=0.04, giro=(0, -0.3, 0))


cu.color("parabrisas_teo", (120, 205, 248), 0.06, metal=0.7)
