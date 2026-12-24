"""Moto: faros, manubrio, escapes y parachoques."""


def _faros(m):
    m.caja((1.02, 0, 1.86), (0.58, 1.06, 0.36), "negro", punta=0.82)
    for y in (-0.34, -0.12, 0.12, 0.34):
        m.disco((1.28, y, 1.86), (1.35, y, 1.86), 0.115, "cromo", lados=6)
        m.disco((1.33, y, 1.86), (1.37, y, 1.86), 0.085, "luz", lados=6)


def _manubrio(m):
    m.tubo([(0.34, 0, 1.55), (0.28, 0, 2.08)], [0.09, 0.07], "negro")
    m.tubo([(0.22, -0.66, 2.15), (0.36, -0.30, 2.09), (0.36, 0.30, 2.09), (0.22, 0.66, 2.15)], [0.05] * 4, "cromo", lados=5)
    for s in (-1, 1):
        m.tubo([(0.25, s * 0.64, 2.14), (0.16, s * 0.94, 2.17)], [0.085, 0.085], "goma")
        m.caja((0.20, s * 0.97, 2.17), (0.12, 0.06, 0.12), "carroceria", "Carroceria")
    m.caja((0.36, 0, 2.13), (0.20, 0.30, 0.12), "negro", punta=0.7)


def _escapes(m):
    for s in (-1, 1):
        y = s * 0.55
        m.disco((-1.78, y, 0.96), (-0.62, y, 0.96), 0.19, "cromo", lados=8)
        m.disco((-1.94, y, 0.96), (-1.78, y, 0.96), 0.12, "negro", r2=0.18)
        for i in range(3):
            x = -0.58 + i * 0.13
            m.disco((x, y, 0.96), (x + 0.08, y, 0.96), 0.17, "acero")
        m.tubo([(-0.18, y, 0.96), (0.25, s * 0.60, 0.80), (0.62, s * 0.56, 0.90)], [0.07] * 3, "cromo", lados=5)


def _parachoques(m):
    lado = [(0.45, 0.82, 1.00), (1.45, 0.94, 0.94), (2.18, 0.80, 0.90), (2.66, 0.34, 0.88)]
    puntos = [(x, -y, z) for x, y, z in lado] + [(x, y, z) for x, y, z in reversed(lado)]
    m.tubo(puntos, [0.05] * len(puntos), "cromo", lados=5)


def construir(m):
    _faros(m)
    _manubrio(m)
    _escapes(m)
    _parachoques(m)
