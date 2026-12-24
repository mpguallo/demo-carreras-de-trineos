"""Capó rojo redondeado, parachoques cromado y faros."""
import math

import bmesh

import base

C = "Carroceria"

# x, z_abajo, z_del_ancho_maximo, z_arriba, medio_ancho
CORTES = [
    (0.02, 0.86, 1.22, 1.56, 0.42), (0.10, 0.68, 1.18, 1.68, 0.56), (0.55, 0.56, 1.17, 1.86, 0.74),
    (1.15, 0.50, 1.13, 1.84, 0.84), (1.80, 0.46, 1.08, 1.70, 0.85), (2.30, 0.48, 1.02, 1.48, 0.75),
    (2.62, 0.56, 0.96, 1.27, 0.55), (2.76, 0.74, 0.95, 1.10, 0.28),
]


def casco():
    bm = bmesh.new()
    anillos = []
    for x, zb, zm, zt, w in CORTES:
        medio = [(w * 0.42, zb), (w * 0.82, zb + 0.07), (w * 0.97, zm - (zm - zb) * 0.45), (w, zm),
                 (w * 0.90, zm + (zt - zm) * 0.50), (w * 0.62, zm + (zt - zm) * 0.84), (w * 0.26, zt)]
        contorno = medio + [(-y, z) for y, z in reversed(medio)]
        anillos.append([bm.verts.new((x, y, z)) for y, z in contorno])
    base.coser(bm, anillos)
    return base.objeto("Capo", bm, "rojo", C, subdividir=3)


def _parachoques():
    lado = [(0.30, 0.80, 1.10), (0.75, 0.91, 1.06), (1.40, 0.96, 1.03), (2.05, 0.92, 1.02), (2.52, 0.70, 1.00),
            (2.80, 0.34, 1.00)]
    puntos = [(x, -y, z) for x, y, z in lado] + [(2.86, 0, 1.00)] + [(x, y, z) for x, y, z in reversed(lado)]
    base.tubo("Parachoques", puntos, 0.038, "cromo")
    for s in (-1, 1):
        for x, y, z in ((0.75, 0.91, 1.06), (2.05, 0.92, 1.02)):
            base.tubo("Anclaje", [(x, s * y, z), (x, s * (y - 0.22), z + 0.01)], 0.028, "aluminio", curvo=False)
            base.cilindro("Perno", (x, s * (y + 0.02), z), (x, s * (y + 0.06), z), 0.035, "cromo")


def _faros():
    base.caja("CajaFaros", (0.86, 0, 1.92), (0.62, 1.12, 0.36), "negro", bisel=0.13, giro=(0, 0.10, 0))
    base.caja("Visera", (0.84, 0, 2.11), (0.46, 0.92, 0.07), "negro", bisel=0.03, giro=(0, 0.10, 0))
    base.caja("Placa", (1.08, 0, 2.10), (0.04, 0.18, 0.06), "aluminio", bisel=0.012)
    for s in (-1, 1):
        base.caja(f"Marco{s}", (1.15, s * 0.265, 1.88), (0.10, 0.44, 0.22), "acero_osc", bisel=0.07)
        for i in (-1, 0, 1):
            y = s * 0.265 + i * 0.128
            base.cilindro("Aro", (1.17, y, 1.88), (1.215, y, 1.88), 0.069, "cromo")
            base.cilindro("Lente", (1.20, y, 1.88), (1.228, y, 1.88), 0.052, "luz", lados=20)


def construir():
    o = casco()
    _parachoques()
    _faros()
    return o
