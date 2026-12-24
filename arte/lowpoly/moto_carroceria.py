"""Moto: capó, asiento, caja trasera y parabrisas.

El nodo "Carroceria" es el que la app repinta según el piloto.
"""
C = "Carroceria"


def _capo(y, zb, zm, zt):
    """Contorno facetado: panza, costado, hombro y lomo."""
    return [(y * 0.55, zb), (y * 0.95, zb + (zm - zb) * 0.45), (y, zm), (y * 0.72, zt - (zt - zm) * 0.22), (y * 0.28, zt)]


def construir(m):
    # Capó: ancho al centro y morro caído
    m.secciones([
        (0.05, _capo(0.46, 0.66, 1.08, 1.50)),
        (0.60, _capo(0.74, 0.60, 1.14, 1.76)),
        (1.35, _capo(0.84, 0.62, 1.12, 1.66)),
        (2.05, _capo(0.74, 0.68, 1.02, 1.36)),
        (2.52, _capo(0.42, 0.78, 0.94, 1.10)),
    ], "carroceria", C)
    # Zócalo oscuro y franja blanca (bloques de color grandes)
    m.secciones([
        (0.20, [(0.30, 0.50), (0.60, 0.66), (0.50, 0.72)]),
        (1.40, [(0.45, 0.48), (0.82, 0.70), (0.62, 0.76)]),
        (2.30, [(0.25, 0.66), (0.56, 0.78), (0.40, 0.84)]),
    ], "negro")
    for s in (-1, 1):
        m.perfil([(0.55, 1.20), (1.90, 1.13), (2.22, 1.01), (1.78, 0.99), (0.55, 1.03)], s * 0.77, s * 0.86, "blanco")
        for i in range(3):  # branquias
            m.caja((1.45 + i * 0.2, s * 0.80, 0.86), (0.07, 0.08, 0.22), "negro", giro=(0, 0.5, 0))
    # Túnel trasero
    m.perfil([(-1.90, 0.98), (-1.75, 1.12), (0.25, 1.12), (0.25, 0.80), (-1.60, 0.82)], -0.38, 0.38, "carroceria", C)
    # Asiento de una pieza, subiendo hacia el tanque
    m.perfil([(-1.28, 1.12), (-1.32, 1.34), (-1.05, 1.44), (-0.45, 1.34), (0.02, 1.56), (0.28, 1.46), (0.20, 1.12)],
             -0.29, 0.29, "negro")
    # Caja trasera y parrilla
    m.caja((-1.66, 0, 1.30), (0.56, 0.74, 0.34), "amarillo")
    m.caja((-1.66, 0, 1.50), (0.40, 0.50, 0.07), "negro")
    m.tubo([(-1.80, -0.45, 1.08), (-2.16, -0.45, 1.48), (-2.16, 0.45, 1.48), (-1.80, 0.45, 1.08)],
           [0.04] * 4, "cromo", lados=5)
    m.caja((-2.02, 0, 0.84), (0.09, 0.82, 0.46), "negro", giro=(0, 0.35, 0))
    m.caja((-2.14, 0, 1.12), (0.08, 0.28, 0.12), "rojo_luz")
    # Parabrisas corto e inclinado
    m.tubo([(0.66, 0, 1.78), (0.52, 0, 2.02), (0.38, 0, 2.16)], [(0.46, 0.03), (0.36, 0.025), (0.20, 0.02)],
           "parabrisas", lados=8)
