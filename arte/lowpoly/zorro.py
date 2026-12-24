"""Luna Boreal, la zorra ártica, sentada sobre la moto."""
from mathutils import Vector

CADERA = Vector((-0.74, 0, 1.56))
PECHO = CADERA + Vector((0.30, 0, 0.70))
CABEZA = CADERA + Vector((0.46, 0, 1.42))


def _cuerpo(m):
    # Chaqueta acolchada: un solo volumen de la cintura a los hombros
    m.tubo([CADERA + Vector((0, 0, 0.06)), CADERA + Vector((0.08, 0, 0.26)), CADERA + Vector((0.20, 0, 0.50)),
            PECHO + Vector((0.01, 0, 0.04)), PECHO + Vector((0.08, 0, 0.26))],
           [(0.32, 0.27), (0.36, 0.30), (0.43, 0.35), (0.46, 0.33), (0.20, 0.18)], "naranja", lados=8)
    m.tubo([PECHO + Vector((-0.02, 0, 0.02)), PECHO + Vector((0.07, 0, 0.23))], [(0.475, 0.35), (0.25, 0.22)],
           "marino", lados=8)  # canesú oscuro
    m.tubo([CADERA + Vector((0, 0, -0.14)), CADERA + Vector((0.04, 0, 0.14))], [(0.30, 0.26), (0.34, 0.28)],
           "marino", lados=8)
    m.tubo([CADERA + Vector((0.03, 0, 0.11)), CADERA + Vector((0.06, 0, 0.21))], [(0.37, 0.31)] * 2, "negro", lados=8)
    m.tubo([PECHO + Vector((0.06, 0, 0.20)), PECHO + Vector((0.12, 0, 0.40))], [0.20, 0.17], "azul", lados=8)
    # Cierre, hebillas, capucha y mochila
    m.tubo([CADERA + Vector((0.44, 0, 0.22)), PECHO + Vector((0.35, 0, -0.20)), PECHO + Vector((0.33, 0, 0.10))],
           [0.025] * 3, "cromo", lados=4)
    m.tubo([PECHO + Vector((-0.22, 0, 0.06)), PECHO + Vector((-0.30, 0, 0.30)), PECHO + Vector((-0.12, 0, 0.40))],
           [(0.34, 0.16), (0.28, 0.15), (0.16, 0.08)], "naranja_osc")
    m.caja(PECHO + Vector((-0.46, 0, -0.18)), (0.26, 0.48, 0.52), "marino_claro", giro=(0, 0.35, 0))
    for s in (-1, 1):
        m.caja(PECHO + Vector((0.33, s * 0.24, 0.02)), (0.07, 0.09, 0.14), "naranja_osc")
        m.tubo([PECHO + Vector((0.02, s * 0.24, 0.32)), PECHO + Vector((0.33, s * 0.25, 0.10)),
                PECHO + Vector((0.28, s * 0.27, -0.34))], [0.05] * 3, "negro", lados=4)


def _brazos_y_piernas(m):
    for s in (-1, 1):
        hombro = PECHO + Vector((0.02, s * 0.36, 0.10))
        codo = Vector((-0.02, s * 0.74, 1.92))
        mano = Vector((0.20, s * 0.80, 2.14))
        m.tubo([hombro, hombro.lerp(codo, 0.55), codo], [0.21, 0.165, 0.145], "naranja")
        m.tubo([hombro + Vector((0, 0, 0.03)), hombro.lerp(codo, 0.32)], [0.225, 0.19], "marino")
        m.tubo([codo, codo.lerp(mano, 0.72)], [0.15, 0.125], "naranja")
        m.tubo([codo.lerp(mano, 0.55), codo.lerp(mano, 0.80)], [0.155, 0.155], "marino")
        m.gema(mano, (0.15, 0.14, 0.13), "marino")
        m.caja(mano + Vector((0.08, 0, -0.06)), (0.13, 0.22, 0.10), "naranja_osc", giro=(0, 0.5, 0))

        cadera = CADERA + Vector((0.02, s * 0.20, -0.04))
        rodilla = Vector((0.00, s * 0.63, 1.36))
        tobillo = Vector((0.20, s * 0.69, 0.92))
        m.tubo([cadera, cadera.lerp(rodilla, 0.5), rodilla], [0.21, 0.19, 0.155], "marino")
        m.tubo([rodilla, tobillo], [0.155, 0.125], "marino")
        m.gema(rodilla + Vector((0.12, s * 0.02, 0.03)), (0.09, 0.14, 0.15), "acero")
        # Botas grandes: caña, pie y suela
        m.tubo([tobillo + Vector((-0.03, 0, 0.10)), tobillo + Vector((0.01, 0, -0.18))], [0.17, 0.19], "naranja")
        m.tubo([tobillo + Vector((-0.03, 0, 0.11)), tobillo + Vector((-0.02, 0, 0.04))], [0.185, 0.185], "marino")
        m.caja((0.34, s * 0.69, 0.70), (0.52, 0.34, 0.22), "naranja", punta=0.7)
        m.caja((0.34, s * 0.69, 0.56), (0.58, 0.37, 0.09), "negro", punta=0.8)


def _cabeza(m):
    c = CABEZA
    # Cráneo facetado: más ancho en las mejillas
    m.secciones([
        (c.x - 0.36, [(0.16, c.z - 0.20), (0.26, c.z), (0.20, c.z + 0.20), (0.08, c.z + 0.28)]),
        (c.x - 0.08, [(0.28, c.z - 0.34), (0.47, c.z - 0.04), (0.38, c.z + 0.28), (0.16, c.z + 0.42)]),
        (c.x + 0.26, [(0.24, c.z - 0.31), (0.40, c.z - 0.06), (0.30, c.z + 0.22), (0.13, c.z + 0.32)]),
    ], "blanco")
    # Hocico afilado y nariz
    m.tubo([c + Vector((0.20, 0, -0.13)), c + Vector((0.50, 0, -0.16)), c + Vector((0.72, 0, -0.15))],
           [(0.24, 0.17), (0.13, 0.10), (0.05, 0.045)], "blanco")
    m.gema(c + Vector((0.73, 0, -0.12)), (0.07, 0.085, 0.06), "negro")
    m.tubo([c + Vector((0.44, -0.11, -0.25)), c + Vector((0.60, 0, -0.24)), c + Vector((0.44, 0.11, -0.25))],
           [0.018] * 3, "negro", lados=4)
    for s in (-1, 1):
        # Ojos grandes y almendrados con ceja
        m.caja(c + Vector((0.33, s * 0.19, 0.05)), (0.07, 0.19, 0.13), "negro", giro=(s * 0.25, 0, s * 0.35))
        m.gema(c + Vector((0.37, s * 0.185, 0.045)), (0.035, 0.065, 0.058), "cian")
        m.gema(c + Vector((0.40, s * 0.175, 0.045)), (0.015, 0.025, 0.030), "negro")
        m.gema(c + Vector((0.40, s * 0.205, 0.075)), (0.01, 0.018, 0.018), "blanco")
        m.caja(c + Vector((0.34, s * 0.20, 0.155)), (0.06, 0.22, 0.035), "negro", giro=(s * 0.30, 0, s * 0.35))
        # Mechones de las mejillas
        for dz, largo in ((-0.08, 0.34), (-0.22, 0.25)):
            base = c + Vector((0.00, s * 0.34, dz))
            m.disco(base, base + Vector((-0.10, s * largo, -0.07)), 0.12, "blanco", lados=4, r2=0.0)
        # Orejas altas con interior gris
        base = c + Vector((-0.06, s * 0.24, 0.30))
        punta = c + Vector((-0.14, s * 0.42, 0.92))
        m.tubo([base, base.lerp(punta, 0.45), punta], [(0.21, 0.10), (0.16, 0.07), (0.01, 0.01)], "blanco", lados=5)
        m.tubo([base + Vector((0.09, 0, 0.06)), base.lerp(punta, 0.45) + Vector((0.085, 0, 0)),
                base.lerp(punta, 0.82) + Vector((0.04, 0, 0))],
               [(0.11, 0.03), (0.09, 0.025), (0.01, 0.01)], "nieve_sombra", lados=5)


def _gorro_y_antiparras(m):
    c = CABEZA
    m.tubo([c + Vector((-0.06, 0, 0.20)), c + Vector((-0.07, 0, 0.34))], [(0.42, 0.42), (0.40, 0.40)],
           "naranja_osc", lados=10)
    m.tubo([c + Vector((-0.07, 0, 0.33)), c + Vector((-0.11, 0, 0.50)), c + Vector((-0.17, 0, 0.58))],
           [(0.39, 0.39), (0.27, 0.27), (0.07, 0.07)], "naranja", lados=10)
    m.tubo([c + Vector((-0.06, 0, 0.29)), c + Vector((-0.062, 0, 0.36))], [(0.43, 0.43)] * 2, "negro", lados=10)
    for s in (-1, 1):
        centro = c + Vector((0.36, s * 0.15, 0.36))
        m.caja(centro, (0.10, 0.30, 0.19), "marino", giro=(0, -0.3, s * 0.30), punta=0.85)
        m.caja(centro + Vector((0.045, s * 0.005, 0.006)), (0.04, 0.23, 0.12), "visor", giro=(0, -0.3, s * 0.30))


def _cola(m):
    camino = [(-1.05, 0, 1.58), (-1.36, 0, 1.68), (-1.68, 0, 1.92), (-1.88, 0, 2.24), (-1.90, 0, 2.52),
              (-1.80, 0, 2.74)]
    m.tubo(camino[:5], [0.11, 0.22, 0.32, 0.30, 0.20], "blanco", lados=7)
    m.tubo(camino[4:], [0.20, 0.01], "nieve_sombra", lados=7)


def construir(m):
    _cuerpo(m)
    _brazos_y_piernas(m)
    _cabeza(m)
    _gorro_y_antiparras(m)
    _cola(m)
