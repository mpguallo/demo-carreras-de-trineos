"""Bruno Ventisca: yeti mecánico con chaleco, casco de cuero y antiparras."""
from mathutils import Vector

import base
from personajes import cuerpo as cu

C = cu.CABEZA + Vector((0, 0, 0.04))
P = cu.color("yeti_pelo", (232, 242, 252), 0.9)
AZ = cu.color("yeti_piel", (128, 166, 212), 0.65)
CUE = cu.color("yeti_cuero", (128, 80, 46), 0.55)
CHAL = cu.color("yeti_chaleco", (92, 98, 78), 0.75)
LANA = cu.color("yeti_lana", (236, 224, 200), 0.95)
OJO = cu.color("yeti_ojo", (44, 150, 228), 0.12, barniz=1)


def construir():
    cu.cuerpo(P, P, P, AZ, CUE, grosor=1.14, mochila=CUE)
    for p, r in ((cu.PECHO, (0.50, 0.55, 0.45)), (cu.CADERA + Vector((0.04, 0, 0.16)), (0.44, 0.46, 0.34))):
        cu.mechones(p, r, P, 190, 0.17, 7, filtro=lambda d: d.x < 0.55, grosor=0.06)
    for s in (-1, 1):
        for p in ((-0.02, s * 0.70, 2.45), (-0.10, s * 0.90, 2.20), (0.0, s * 0.90, 2.28)):
            cu.mechones(p, (0.20, 0.20, 0.20), P, 42, 0.16, 9, grosor=0.05)
        cu.mechones((0.10, s * 0.88, 1.20), (0.19, 0.19, 0.22), P, 40, 0.15, 11, grosor=0.05)
        # Chaleco abierto con bolsillos y cuello de lana
        cu.fundir([cu.forma([cu.CADERA + Vector((0.34, s * 0.27, 0.30)), cu.PECHO + Vector((0.37, s * 0.28, -0.02)),
                             cu.PECHO + Vector((0.20, s * 0.30, 0.30))], [(0.17, 0.11), (0.21, 0.13), (0.14, 0.09)], CHAL)], CHAL)
        base.caja("bolsillo", cu.PECHO + Vector((0.52, s * 0.29, -0.14)), (0.08, 0.20, 0.18), CHAL, bisel=0.035)
        base.caja("solapa", cu.PECHO + Vector((0.56, s * 0.29, -0.05)), (0.06, 0.21, 0.06), CUE, bisel=0.015)
        cu.bola(cu.PECHO + Vector((0.10, s * 0.33, 0.34)), (0.22, 0.20, 0.13), LANA, 4, ruido=0.12, semilla=2)
        base.caja("alforja", cu.CADERA + Vector((0.30, s * 0.43, 0.08)), (0.20, 0.14, 0.24), CUE, bisel=0.045)
        base.tubo("llave", [cu.CADERA + Vector((0.48, s * 0.26, 0.06)), cu.CADERA + Vector((0.54, s * 0.27, -0.20))], 0.024, "cromo")
        base.toro("boca_llave", cu.CADERA + Vector((0.545, s * 0.27, -0.24)), 0.042, 0.018, "cromo")
    base.tubo("arnes", [cu.PECHO + Vector((0.50, -0.30, 0.0)), cu.PECHO + Vector((0.55, 0, 0.0)), cu.PECHO + Vector((0.50, 0.30, 0.0))], 0.038, CUE)
    base.caja("hebilla_arnes", cu.PECHO + Vector((0.575, 0, 0.0)), (0.05, 0.12, 0.10), "cromo", bisel=0.015)
    # Cabeza: pelo, cara azul, barba y colmillos
    cu.bola(C, (0.43, 0.47, 0.45), P)
    cu.mechones(C, (0.43, 0.47, 0.45), P, 230, 0.17, 12, filtro=lambda d: d.x < 0.45)
    cara = [cu.bola(C + Vector((0.23, 0, -0.03)), (0.25, 0.34, 0.31), AZ),
            cu.forma([C + Vector((0.40, -0.22, 0.14)), C + Vector((0.47, 0, 0.12)), C + Vector((0.40, 0.22, 0.14))], [0.08] * 3, AZ)]
    cu.fundir(cara, AZ, voxel=0.018)
    nariz = cu.color("yeti_nariz", (86, 92, 160), 0.45)
    cu.bola(C + Vector((0.50, 0, -0.06)), (0.095, 0.15, 0.085), nariz)
    cu.ojos(C, 0.43, 0.13, 0.06, OJO, 0.82, ceja=P, inclinacion=0.45)
    base.tubo("boca", [C + Vector((0.43, -0.17, -0.18)), C + Vector((0.49, 0, -0.205)), C + Vector((0.43, 0.17, -0.18))], 0.040, "pupila")
    base.tubo("dientes", [C + Vector((0.46, -0.12, -0.175)), C + Vector((0.515, 0, -0.19)), C + Vector((0.46, 0.12, -0.175))], 0.017, "blanco")
    for s in (-1, 1):
        base.cilindro("colmillo", C + Vector((0.50, s * 0.12, -0.23)), C + Vector((0.53, s * 0.13, -0.11)), 0.038, "blanco", r2=0.002)
        cu.bola(C + Vector((-0.02, s * 0.47, 0.0)), (0.09, 0.09, 0.13), AZ)
    barba = C + Vector((0.27, 0, -0.34))
    cu.bola(barba, (0.19, 0.30, 0.18), P, 4, ruido=0.08, semilla=5)
    cu.mechones(barba, (0.19, 0.30, 0.18), P, 90, 0.19, 13, filtro=lambda d: d.z < 0.4)
    # Casco de aviador y antiparras
    cu.bola(C + Vector((-0.07, 0, 0.17)), (0.45, 0.50, 0.34), CUE)
    for s in (-1, 1):
        cu.forma([C + Vector((-0.05, s * 0.45, 0.14)), C + Vector((0.03, s * 0.46, -0.22))], [(0.13, 0.06), (0.07, 0.04)], CUE)
    cu.antiparras(C + Vector((-0.03, 0, 0)), 0.50, 0.33, "aluminio", "parabrisas_yeti", 1.05)
    cu.mechones(C + Vector((-0.10, 0, 0.45)), (0.13, 0.13, 0.08), P, 30, 0.14, 15, filtro=lambda d: d.z > 0)
    # Insignia de copo de nieve
    centro = Vector((-0.30, -0.90, 2.62))
    cu.bola(centro, (0.11, 0.025, 0.11), "azul")
    for i in range(3):
        d = Vector((__import__("math").cos(i * 1.047), 0, __import__("math").sin(i * 1.047))) * 0.075
        base.tubo("copo", [centro + Vector((0, -0.03, 0)) - d, centro + Vector((0, -0.03, 0)) + d], 0.012, "blanco", curvo=False, lados=6)


cu.color("parabrisas_yeti", (170, 222, 248), 0.06, metal=0.7)
