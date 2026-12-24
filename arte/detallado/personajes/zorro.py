"""Luna Boreal: zorra ártica con gorro y antiparras naranjas."""
from mathutils import Vector

import base
from personajes import cuerpo as cu

B, C = cu.color("zorro_blanco", (244, 246, 252), 0.85), cu.CABEZA
G = cu.color("zorro_gris", (164, 178, 198), 0.85)
NAR = cu.color("zorro_naranja", (244, 124, 24), 0.55)
MAR = cu.color("zorro_marino", (38, 52, 82), 0.65)
OJO = cu.color("zorro_ojo", (30, 170, 232), 0.12, barniz=1)
VIS = cu.color("zorro_visor", (255, 168, 30), 0.08, metal=0.85)


def construir():
    cu.cuerpo(NAR, MAR, MAR, NAR, MAR, mochila="azul")
    cu.fundir([cu.forma([cu.PECHO + Vector((0.08, 0, 0.18)), cu.PECHO + Vector((0.14, 0, 0.44))], [0.23, 0.19], "azul")], "azul")
    for s in (-1, 1):  # hombreras
        cu.bola(cu.PECHO + Vector((0.0, s * 0.45, 0.20)), (0.20, 0.17, 0.09), MAR)
    cabeza = [cu.bola(C, (0.40, 0.45, 0.39), B),
              cu.forma([C + Vector((0.20, 0, -0.12)), C + Vector((0.46, 0, -0.14)), C + Vector((0.66, 0, -0.13))],
                       [(0.22, 0.16), (0.12, 0.095), (0.055, 0.05)], B)]
    for s in (-1, 1):
        cabeza.append(cu.bola(C + Vector((0.10, s * 0.24, -0.15)), (0.24, 0.24, 0.17), B))
    cu.fundir(cabeza, B, voxel=0.018)
    cu.bola(C + Vector((0.70, 0, -0.095)), (0.07, 0.085, 0.058), "pupila")
    base.tubo("boca", [C + Vector((0.47, -0.12, -0.24)), C + Vector((0.60, 0, -0.215)), C + Vector((0.47, 0.12, -0.24))], 0.012, "pupila")
    cu.ojos(C, 0.34, 0.165, 0.05, OJO, 1.15, ceja="pupila", inclinacion=0.35)
    for s in (-1, 1):
        cu.mechones(C + Vector((0.0, s * 0.22, -0.16)), (0.22, 0.24, 0.16), B, 60, 0.20, 3,
                    filtro=lambda d, s=s: d.y * s > 0.45 and d.x < 0.7, grosor=0.07)
        raiz = C + Vector((-0.04, s * 0.25, 0.30))
        punta = C + Vector((-0.12, s * 0.45, 0.93))
        base.objeto  # orejas: cono achatado con interior gris
        cu.forma([raiz, raiz.lerp(punta, 0.45), punta], [(0.20, 0.09), (0.15, 0.065), (0.012, 0.012)], B, lados=12)
        cu.forma([raiz + Vector((0.085, 0, 0.08)), raiz.lerp(punta, 0.45) + Vector((0.075, 0, 0.0)),
                  raiz.lerp(punta, 0.80) + Vector((0.035, 0, 0))], [(0.105, 0.025), (0.08, 0.02), (0.008, 0.008)], G, lados=10)
    # Gorro de punto
    cu.bola(C + Vector((-0.07, 0, 0.17)), (0.41, 0.46, 0.30), NAR)
    base.tubo("borde_gorro", [C + Vector((-0.06 + __import__("math").cos(a) * 0.41, __import__("math").sin(a) * 0.455, 0.24))
                              for a in (i * 0.2244 for i in range(29))], 0.05, NAR, curvo=False, lados=8)
    cu.antiparras(C + Vector((-0.03, 0, 0)), 0.47, 0.31, MAR, VIS, 1.08)
    # Cola esponjosa
    camino = [(-1.02, 0, 1.80), (-1.34, 0, 1.86), (-1.66, 0, 2.06), (-1.88, 0, 2.36), (-1.92, 0, 2.66), (-1.82, 0, 2.90)]
    cu.fundir([cu.forma(camino, [0.11, 0.22, 0.31, 0.31, 0.22, 0.05], B)], B)
    for i, (p, r) in enumerate(zip(camino[1:5], (0.22, 0.31, 0.31, 0.22))):
        cu.mechones(p, (r, r, r), B, 36, 0.17, 20 + i, grosor=0.06)
