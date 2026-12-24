"""Cabaña de troncos y casa de Santa Claus (la pista pasa por dentro)."""
import math
import random

import bmesh

import base
import comun as c


def _troncos(x0, x1, y0, y1, alto, r=0.32):
    """Paredes de troncos cruzados en las esquinas."""
    z = r
    while z < alto:
        for y in (y0, y1):
            c.palo((x0 - 0.45, y, z), (x1 + 0.45, y, z), r, "madera", lados=10)
            for x, s in ((x0 - 0.45, -1), (x1 + 0.45, 1)):
                c.palo((x, y, z), (x + s * 0.03, y, z), r * 0.75, "madera_clara", lados=10)
        for x in (x0, x1):
            c.palo((x, y0 - 0.45, z + r), (x, y1 + 0.45, z + r), r, "madera_osc", lados=10)
        z += r * 1.85


def _techo_x(x0, x1, y0, y1, z, cumbre, grosor=0.55, nevado=True, color="madera_osc"):
    """Techo a dos aguas con la cumbre a lo largo de X."""
    ym = (y0 + y1) / 2
    for a, b in ((y0 - 0.7, ym), (y1 + 0.7, ym)):
        bm = bmesh.new()
        sec = [(a, z - 0.25), (b, cumbre), (b, cumbre + grosor), (a, z - 0.25 + grosor)]
        caras = [[bm.verts.new((x, y, h)) for y, h in sec] for x in (x0 - 0.6, x1 + 0.6)]
        base.coser(bm, caras)
        base.objeto("techo", bm, color, bisel=0.05)
        if nevado:
            rnd = random.Random(int(abs(a) * 10))
            for i in range(9):
                t = (i % 3 + 0.5) / 3
                x = x0 + (x1 - x0) * ((i // 3) + 0.5) / 3
                y, h = a + (b - a) * t, z - 0.25 + grosor + (cumbre - z + 0.25) * t
                c.nieve((x, y, h + 0.02), ((x1 - x0) / 4.2, abs(b - a) / 4.0, 0.42 + rnd.random() * 0.2), i)
        c.carambanos((x0 - 0.5, a, z - 0.25), (x1 + 0.5, a, z - 0.25), int((x1 - x0) * 1.6), 0.9)


def _ventana(x, y, z, ancho, alto, cara):
    if cara == "-y":
        c.caja((x, y, z), (ancho + 0.3, 0.16, alto + 0.3), "madera_osc", 0.04)
        c.caja((x, y - 0.06, z), (ancho, 0.1, alto), "ventana", 0.02)
        c.caja((x, y - 0.13, z), (0.09, 0.05, alto), "madera_osc", 0)
        c.caja((x, y - 0.13, z), (ancho, 0.05, 0.09), "madera_osc", 0)
        c.nieve((x, y - 0.15, z - alto / 2 - 0.12), (ancho * 0.66, 0.2, 0.12), 3)
    else:
        s = -1 if cara == "-x" else 1
        c.caja((x, y, z), (0.16, ancho + 0.3, alto + 0.3), "madera_osc", 0.04)
        c.caja((x + s * 0.06, y, z), (0.1, ancho, alto), "ventana", 0.02)
        c.caja((x + s * 0.13, y, z), (0.05, 0.09, alto), "madera_osc", 0)
        c.caja((x + s * 0.13, y, z), (0.05, ancho, 0.09), "madera_osc", 0)
        c.nieve((x + s * 0.15, y, z - alto / 2 - 0.12), (0.2, ancho * 0.66, 0.12), 3)


def _chimenea(x, y, z0, z1):
    rnd = random.Random(4)
    z = z0
    while z < z1:
        for i in range(2):
            for j in range(2):
                c.caja((x - 0.35 + i * 0.7, y - 0.35 + j * 0.7, z), (0.68, 0.68, 0.42), rnd.choice(("piedra", "piedra_osc")), 0.1)
        z += 0.44
    c.nieve((x, y, z), (0.95, 0.95, 0.25), 2)
    for i in range(4):
        c.bola((x + 0.3 * i, y + 0.15 * i, z + 0.8 + i * 0.85), (0.4 + i * 0.16,) * 3, "blanco", 2, arrugas=0.14, semilla=i)


def cabana():
    """Vista principal hacia -Y."""
    _troncos(-4, 4, -2.6, 2.6, 3.9)
    c.caja((0, 0, 1.9), (7.8, 5.0, 3.8), "madera_osc", 0)
    for x in (-4.0, 4.0):
        bm = bmesh.new()
        base.coser(bm, [[bm.verts.new((x + d, y, z)) for y, z in ((-2.6, 3.8), (2.6, 3.8), (0, 6.0))] for d in (-0.15, 0.15)])
        base.objeto("hastial", bm, "madera")
        _ventana(x * 1.06, 0, 4.6, 0.9, 0.8, "-x" if x < 0 else "+x")
    _techo_x(-4, 4, -2.6, 2.6, 3.9, 6.1)
    c.caja((-1.6, -2.9, 1.35), (1.45, 0.2, 2.5), "madera_clara", 0.06)
    c.bola((-1.15, -3.02, 1.3), (0.1, 0.06, 0.1), "negro", 1)
    _ventana(1.3, -2.94, 1.9, 1.5, 1.3, "-y")
    _ventana(-3.2, -2.94, 1.9, 0.8, 1.1, "-y")
    for x, s in ((-4.5, -1), (4.5, 1)):
        _ventana(x, -0.6, 1.9, 1.3, 1.3, "-x" if s < 0 else "+x")
    # Porche con baranda, escalones, leña y farol
    c.caja((0, -3.9, 0.25), (8.6, 2.2, 0.3), "madera", 0.04)
    for x in (-3.9, -2.7, -0.4, 3.9):
        c.palo((x, -4.85, 0.3), (x, -4.85, 3.5), 0.18, "madera_osc")
    for a, b in ((-3.9, -2.7), (-0.4, 3.9)):
        c.palo((a, -4.85, 1.35), (b, -4.85, 1.35), 0.1, "madera_clara")
        x = a + 0.4
        while x < b:
            c.palo((x, -4.85, 0.35), (x, -4.85, 1.35), 0.07, "madera_clara", lados=6)
            x += 0.5
        c.nieve(((a + b) / 2, -4.85, 1.48), ((b - a) / 2.2, 0.14, 0.09), 5)
    for k in range(3):
        c.caja((-1.55, -5.2 - k * 0.42, 0.24 - k * 0.09), (2.1, 0.45, 0.14), "madera_clara", 0.03)
    for i, (dy, z) in enumerate(((0, 0.66), (0.0, 0.66), (0.0, 1.12))):
        for k in range(3 - i // 2 * 2):
            x = 1.5 + k * 0.55 + (i // 2) * 0.55 + i % 2 * 1.65
            c.palo((x, -4.4 + dy, z), (x, -3.5 + dy, z), 0.25, "madera_osc")
            c.palo((x, -4.42 + dy, z), (x, -4.4 + dy, z), 0.19, "madera_clara")
    c.caja((-0.55, -4.95, 2.6), (0.35, 0.35, 0.5), "ventana", 0.05)
    _chimenea(1.8, 0.9, 5.2, 7.2)
    for x, y in ((-5.3, -3.4), (5.2, -2.8)):
        c.arbolito((x, y, 0), 2.4, False)
    c.nieve((0, -0.5, 0.02), (6.6, 5.6, 0.45), 31)


def santa():
    """Casa de Santa sobre la pista: dos alas y un gran techo que la cruza."""
    for lado in (-1, 1):
        y0, y1 = sorted((lado * 10.4, lado * 16.0))
        _troncos(-4.5, 4.5, y0, y1, 7.4, 0.42)
        c.caja((0, (y0 + y1) / 2, 3.7), (8.8, y1 - y0 - 0.2, 7.4), "madera_osc", 0)
        for y in (lado * 12.0, lado * 14.4):
            _ventana(-5.05, y, 2.4, 1.3, 1.6, "-x")
            _ventana(-5.05, y, 5.4, 1.3, 1.3, "-x")
            _ventana(5.05, y, 2.4, 1.3, 1.6, "+x")
        c.baston((-5.4, lado * 9.7, 0), 7.4, 0.34, (0, -lado))
        c.baston((5.4, lado * 9.7, 0), 7.4, 0.34, (0, -lado))
        c.arbolito((-6.8, lado * 14.8, 0), 5.0, True, 8)
        for i, (dx, col, cin) in enumerate((((-6.2), "turquesa", "blanco"), (-7.2, "rojo_vivo", "amarillo_vivo"),
                                            (-6.0, "morado", "amarillo_vivo"))):
            c.regalo((dx, lado * (11.0 + i * 1.1), 0), 1.1 - i * 0.15, col, cin, i * 0.5)
        c.nieve((0, lado * 13.4, 0.02), (7.5, 4.6, 0.6), 41)
        c.caja((-4.6, lado * 9.95, 6.9), (0.5, 0.5, 0.7), "ventana", 0.08)
    c.palo((-5.0, -10.4, 9.6), (-5.0, 10.4, 9.6), 0.45, "madera_osc")
    c.palo((5.0, -10.4, 9.6), (5.0, 10.4, 9.6), 0.45, "madera_osc")
    for x in (-4.8, 4.8):
        for lado in (-1, 1):
            c.palo((x, lado * 10.4, 7.0), (x, lado * 7.4, 9.6), 0.3, "madera")
        bm = bmesh.new()
        base.coser(bm, [[bm.verts.new((x + d, y, z)) for y, z in ((-12, 9.8), (12, 9.8), (0, 15.6))] for d in (-0.15, 0.15)])
        base.objeto("hastial", bm, "crema")
        s = -1 if x < 0 else 1
        for lado in (-1, 1):
            c.palo((x + s * 0.2, lado * 12, 9.8), (x + s * 0.2, 0, 15.6), 0.28, "madera")
        c.guirnalda([(x + s * 0.6, -12.2, 9.5), (x + s * 0.6, -6, 8.9), (x + s * 0.6, 0, 9.5),
                     (x + s * 0.6, 6, 8.9), (x + s * 0.6, 12.2, 9.5)], 0.9, 0.2)
    _techo_x(-4.8, 4.8, -13.5, 13.5, 9.4, 16.0, 0.7, True, "madera_osc")
    c.caja((-5.2, 0, 11.0), (0.3, 11.6, 1.7), "rojo_vivo", 0.15)
    c.letrero("CASA DE SANTA", (-5.38, 0, 11.0), 1.2, "blanco")
    c.caja((5.2, 0, 11.0), (0.3, 11.6, 1.7), "rojo_vivo", 0.15)
    c.letrero("¡FELIZ NAVIDAD!", (5.38, 0, 11.0), 1.05, "blanco", "+x")
    # Corona con lazo
    for k in range(26):
        a = 2 * math.pi * k / 26
        c.bola((-5.3, math.cos(a) * 1.25, 13.3 + math.sin(a) * 1.25), (0.3, 0.42, 0.42), "verde_hoja" if k % 2 else "verde_pino", 1,
               arrugas=0.2, semilla=k)
        if k % 4 == 0:
            c.bola((-5.6, math.cos(a) * 1.25, 13.3 + math.sin(a) * 1.25), (0.16,) * 3, "bombillo_rojo", 1)
    for s in (-1, 1):
        c.bola((-5.6, s * 0.5, 12.05), (0.2, 0.55, 0.32), "rojo_vivo", 2)
    _chimenea(0.5, 7.5, 12.0, 15.6)


MODELOS = {"cabana": cabana, "santa": santa}
