"""Moto: oruga, ruedas, esquís y suspensión."""
import math

Z, R, X0, X1 = 0.46, 0.36, -1.55, 0.20


def _contorno(radio):
    """Óvalo de la oruga (x, z) con pocas caras."""
    delante = [(X1 + radio * math.cos(a), Z + radio * math.sin(a)) for a in (math.pi / 2 - math.pi * i / 4 for i in range(5))]
    detras = [(X0 + radio * math.cos(a), Z + radio * math.sin(a)) for a in (-math.pi / 2 - math.pi * i / 4 for i in range(5))]
    return delante + detras


def _oruga(m):
    fuera, dentro = _contorno(R), _contorno(R - 0.09)
    n = len(fuera)
    for i in range(n):
        j = (i + 1) % n
        m.perfil([fuera[i], fuera[j], dentro[j], dentro[i]], -0.42, 0.42, "goma")
    # Tacos grandes, repartidos a lo largo del recorrido
    puntos = _contorno(R + 0.015)
    largos = [math.dist(puntos[i], puntos[(i + 1) % n]) for i in range(n)]
    total, paso = sum(largos), 0.24
    d, i, previo = 0.0, 0, 0.0
    while d < total:
        while d > previo + largos[i]:
            previo += largos[i]
            i += 1
        a, b = puntos[i], puntos[(i + 1) % n]
        t = (d - previo) / largos[i]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        m.caja((a[0] + (b[0] - a[0]) * t, 0, a[1] + (b[1] - a[1]) * t), (0.10, 0.90, 0.07), "negro", giro=(0, -ang, 0))
        d += paso


def _ruedas(m):
    for x, z, r in ((X0, Z, 0.27), (-0.95, 0.34, 0.18), (-0.40, 0.34, 0.18), (X1, Z, 0.27)):
        for s in (-1, 1):
            m.disco((x, s * 0.30, z), (x, s * 0.43, z), r, "acero", lados=10)
            m.disco((x, s * 0.43, z), (x, s * 0.47, z), r * 0.45, "cromo", lados=6)
    for s in (-1, 1):
        m.caja((-0.68, s * 0.46, 0.36), (1.50, 0.05, 0.10), "carroceria", "Carroceria")


def _esqui(m, s):
    y = s * 1.04
    # Tabla con la punta levantada
    m.perfil([(0.90, 0.14), (1.02, 0.04), (2.45, 0.04), (2.78, 0.16), (2.98, 0.42), (2.86, 0.44), (2.66, 0.24),
              (2.40, 0.15), (1.02, 0.16)], y - 0.17, y + 0.17, "negro")
    m.caja((1.62, y, 0.21), (0.82, 0.20, 0.12), "carroceria", "Carroceria", punta=0.6)
    m.tubo([(1.66, y, 0.24), (2.20, y, 0.56), (2.56, y, 0.62), (2.90, y, 0.42)], [0.075, 0.07, 0.07, 0.05],
           "carroceria", lados=6, nodo="Carroceria")
    # Amortiguador con muelle en anillos
    m.caja((1.45, y, 0.32), (0.26, 0.22, 0.16), "acero")
    m.tubo([(1.45, y, 0.38), (1.45, y, 0.82)], [0.055, 0.055], "cromo")
    for i in range(3):
        z = 0.46 + i * 0.12
        m.disco((1.45, y, z), (1.45, y, z + 0.06), 0.13, "amarillo", lados=8)
    m.tubo([(1.45, y, 0.80), (1.15, s * 0.52, 0.92)], [0.06, 0.06], "cromo")
    m.tubo([(1.45, y, 0.44), (1.25, s * 0.46, 0.70)], [0.045, 0.045], "acero", lados=5)


def construir(m):
    _oruga(m)
    _ruedas(m)
    for s in (-1, 1):
        _esqui(m, s)
