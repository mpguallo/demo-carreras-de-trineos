"""Cascada de hielo (al lado de la pista) y cascada de chocolate (se cruza)."""
import math
import random

import bmesh
from mathutils import Vector

import base
import comun as c


def _roca(p, r, semilla, color="piedra", nevar=True):
    c.bola(p, r, color, 1, aplastar=0.75, arrugas=0.2, semilla=semilla, suave=False)
    if nevar:
        c.nieve((p[0], p[1], p[2] + r[2] * 0.86), (r[0] * 0.85, r[1] * 0.85, r[2] * 0.25), semilla)


def _lamina(puntos, ancho, eje, color, grosor=0.25, ondas=0.14, semilla=2):
    """Cortina de líquido que sigue una línea; `eje` es la dirección del ancho."""
    rnd = random.Random(semilla)
    pts = base.suavizar(puntos, 6)
    eje = Vector(eje).normalized()
    bm, anillos = bmesh.new(), []
    for p in pts:
        d = eje * (ancho / 2 * rnd.uniform(1 - ondas, 1 + ondas))
        n = eje.cross(Vector((0, 0, 1))).normalized() * grosor / 2
        arriba = Vector((0, 0, grosor / 2))
        anillos.append([bm.verts.new(v) for v in (p - d - n + arriba, p + d - n + arriba, p + d + n - arriba, p - d + n - arriba)])
    base.coser(bm, anillos)
    base.objeto("lamina", bm, color, angulo=60)
    claro = "hielo_claro" if color in ("agua", "hielo") else "chocolate_claro"
    for k in (-0.28, 0.06, 0.31):
        base.tubo("veta", [p + eje * ancho * k + eje.cross(Vector((0, 0, 1))).normalized() * grosor * 0.55 for p in pts],
                  0.09, claro, curvo=False, lados=5)


def _espuma(p, ancho, color, semilla):
    rnd = random.Random(semilla)
    for _ in range(9):
        c.bola((p[0] + rnd.uniform(-0.5, 0.5), p[1] + rnd.uniform(-ancho, ancho), p[2] + rnd.uniform(0, 0.3)),
               (rnd.uniform(0.2, 0.55),) * 3, color, 1)


def cascada_hielo():
    """Frente hacia -Y; tres saltos con rocas, carámbanos y un estanque."""
    for i, (x, y, z, rx, rz) in enumerate(((-4.2, 1.6, 2.0, 2.4, 3.0), (4.2, 1.6, 2.2, 2.4, 3.2), (-3.9, 2.8, 6.0, 2.2, 3.0),
                                          (3.9, 2.8, 6.3, 2.2, 3.2), (-3.4, 3.8, 9.6, 2.0, 2.4), (3.4, 3.8, 9.8, 2.0, 2.5),
                                          (0, 4.6, 4.0, 3.2, 5.0), (0, 5.2, 8.6, 2.6, 2.8), (-6.0, -0.4, 0.9, 1.5, 1.4),
                                          (6.0, -0.4, 0.9, 1.5, 1.4))):
        _roca((x, y, z), (rx, rx * 0.95, rz), i + 3)
    _lamina([(0, 5.4, 11.7), (0, 3.4, 11.4), (0, 2.4, 10.4), (0, 2.1, 8.0)], 2.8, (1, 0, 0), "agua", semilla=1)
    _lamina([(0, 2.3, 8.0), (0, 0.7, 7.6), (0, 0.0, 6.4), (0, -0.1, 4.2)], 3.4, (1, 0, 0), "agua", semilla=2)
    _lamina([(0, 0.2, 4.2), (0, -1.2, 3.8), (0, -1.9, 2.6), (0, -2.1, 0.3)], 4.0, (1, 0, 0), "agua", semilla=3)
    for i, (y, z, w) in enumerate(((2.0, 8.0, 3.2), (-0.1, 4.2, 3.8), (-2.2, 0.35, 4.2))):
        _espuma((0, y, z), w / 2, "nieve", i + 6)
    for y, z, x0, x1 in ((3.0, 10.9, 1.7, 3.6), (1.2, 7.4, 1.9, 4.4), (-0.6, 3.7, 2.2, 4.8)):
        for s in (-1, 1):
            c.carambanos((s * x0, y, z), (s * x1, y, z), 7, 2.2, "hielo_claro", 0.2, int(z * 10) + s)
            c.nieve((s * (x0 + x1) / 2, y + 0.3, z + 0.15), ((x1 - x0) * 0.7, 0.9, 0.4), int(z))
    c.bola((0, -3.6, 0.0), (6.0, 2.8, 0.22), "agua", 3)
    for k, (x, y) in enumerate(((-2.2, -4.2), (1.4, -5.0), (3.1, -3.4))):
        c.bola((x, y, 0.22), (0.8, 0.6, 0.16), "hielo_claro", 1, suave=False, arrugas=0.1, semilla=k)
    for k in range(14):
        a = math.pi + k * math.pi / 13
        c.nieve((math.cos(a) * 6.2, -3.4 + math.sin(a) * 3.0, 0.15), (1.0, 0.8, 0.5), k)
    for x, y in ((-6.6, -2.2), (6.7, -2.0)):
        c.arbolito((x, y, 0), 3.6, False)
    for x, y in ((-5.0, -3.6), (4.9, -4.2)):
        for k in range(3):
            c.palo((x + k * 0.35, y, 0), (x + k * 0.5 - 0.2, y, 1.4 - k * 0.3), 0.24, "hielo", lados=5, r2=0.0)


def chocolate():
    """Montaña partida en dos con un puente: la pista pasa bajo la cascada."""
    for lado in (-1, 1):
        for i, (x, y, z, r, rz) in enumerate(((0, 13.4, 2.4, 3.2, 3.4), (-2.6, 11.8, 1.4, 1.8, 2.0), (2.6, 11.9, 1.6, 1.9, 2.3),
                                             (0.2, 13.0, 7.0, 2.8, 3.0), (0, 12.3, 10.8, 2.4, 2.4), (1.0, 16.4, 3.0, 2.6, 3.8),
                                             (-1.2, 16.0, 1.6, 2.2, 2.4))):
            _roca((x, lado * y, z), (r, r * 0.9, rz), i + 20 + lado, "piedra_osc")
        # Chorro lateral que cae junto a la pista hasta un charco
        _lamina([(-1.4, lado * 11.0, 11.6), (-2.6, lado * 10.4, 9.0), (-3.1, lado * 10.2, 4.0), (-3.3, lado * 10.1, 0.2)],
                2.2, (0, 1, 0), "chocolate", 0.5, 0.2, 5 + lado)
        _espuma((-3.3, lado * 10.2, 0.3), 1.1, "chocolate_claro", 9 + lado)
        c.bola((-3.0, lado * 11.0, 0.05), (3.4, 2.2, 0.22), "chocolate", 3)
        for k in range(4):
            c.caja((-4.6 + k * 0.8, lado * (10.6 + (k % 2)), 0.3), (0.45, 0.45, 0.35), "blanco", 0.14, (0, 0, k * 0.7))
        for k in range(3):
            c.baston((-6.2 + k * 1.9, lado * 9.4, 0), 2.6, 0.16, (1, 0))
        c.carambanos((-2.2, lado * 9.9, 10.4), (2.2, lado * 9.9, 10.4), 9, 2.2, "nieve", 0.24, 30 + lado)
    for k in range(9):
        y = -10 + k * 2.5
        _roca((0.9 + (k % 2) * 0.4, y, 12.4 + (k % 3) * 0.2), (2.0, 1.9, 1.4), 50 + k, "piedra_osc", nevar=False)
    c.caja((-0.8, 0, 12.9), (3.8, 19.0, 0.6), "chocolate", 0.25)
    for k, y in enumerate((-6.3, 0.0, 6.3)):
        _lamina([(-0.8, y, 13.2), (-2.6, y, 12.9), (-3.1, y, 11.6), (-3.2, y, 9.3 - (k == 1) * 0.5)], 3.0, (0, 1, 0),
                "chocolate", 0.4, 0.22, 40 + k)
        _espuma((-3.2, y, 9.2 - (k == 1) * 0.5), 1.4, "chocolate_claro", 44 + k)
    c.carambanos((-2.7, -9.5, 11.9), (-2.7, 9.5, 11.9), 30, 1.3, "chocolate", 0.2, 61)
    for k in range(10):
        c.nieve((1.1, -10 + k * 2.2, 13.9), (1.9, 1.5, 0.7), 70 + k)
    c.caja((-3.6, 0, 14.6), (0.3, 11.0, 1.7), "madera", 0.15)
    c.letrero("CHOCOLATE", (-3.78, 0, 14.6), 1.4, "blanco")
    for y in (-5.0, 5.0):
        c.palo((-3.5, y, 12.8), (-3.5, y, 14.0), 0.18, "madera_osc")


MODELOS = {"cascada_hielo": cascada_hielo, "chocolate": chocolate}
