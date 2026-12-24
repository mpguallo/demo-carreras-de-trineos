"""Fábrica de regalos: la pista entra por la nave."""
import math
import random

import comun as c


def _engrane(x, y, z, r, color):
    c.palo((x - 0.2, y, z), (x + 0.2, y, z), r, color, lados=20)
    c.palo((x - 0.3, y, z), (x + 0.3, y, z), r * 0.3, "negro", lados=12)
    for k in range(10):
        a = 2 * math.pi * k / 10
        c.caja((x, y + math.cos(a) * r, z + math.sin(a) * r), (0.4, r * 0.28, r * 0.28), color, 0.05, (a, 0, 0))


def fabrica():
    rnd = random.Random(5)
    for lado in (-1, 1):
        y = lado * 12.2
        c.caja((0, y, 4.5), (12.0, 3.4, 9.0), "ladrillo", 0.15)
        for _ in range(60):
            c.caja((rnd.choice((-6.03, 6.03)), y + rnd.uniform(-1.4, 1.4), rnd.uniform(0.4, 8.6)), (0.08, 0.7, 0.3),
                   rnd.choice(("piedra_osc", "crema", "rojo_vivo")), 0.02)
        for x in (-6.15, 6.15):
            c.caja((x, y, 3.0), (0.2, 2.0, 2.0), "madera_osc", 0.05)
            c.caja((x * 1.012, y, 3.0), (0.14, 1.7, 1.7), "ventana", 0.02)
            c.caja((x * 1.025, y, 3.0), (0.06, 0.12, 1.7), "madera_osc", 0)
        c.baston((-6.7, lado * 10.1, 0), 8.6, 0.38, (0, -lado))
        # Cinta transportadora con regalos, del lado de adentro
        c.caja((0, lado * 10.0, 1.0), (13.0, 1.2, 0.35), "negro", 0.12)
        for x in (-5.5, -1.8, 1.8, 5.5):
            c.palo((x, lado * 10.0, 0), (x, lado * 10.0, 0.9), 0.18, "piedra")
        for k, color in enumerate(("turquesa", "rojo_vivo", "morado", "verde_hoja", "naranja_vivo")):
            c.regalo((-5 + k * 2.5, lado * 10.0, 1.15), 0.85, color, "amarillo_vivo" if k % 2 else "blanco", k * 0.4)
        for k, color in enumerate(("rojo_vivo", "turquesa", "morado")):
            c.regalo((-7.6 - (k == 2) * 0.9, lado * (11.6 + k * 1.3), 0), 1.5 - k * 0.2, color, "amarillo_vivo", k)
        _engrane(-6.35, lado * 13.0, 6.8, 1.15, "amarillo_vivo")
        _engrane(-6.45, lado * 11.4, 5.5, 0.7, "turquesa")
        for x, alto in ((-3.0, 15.6), (2.6, 14.2)):
            for k in range(int((alto - 9) / 0.8)):
                c.palo((x, lado * 13.0, 9.0 + k * 0.8), (x, lado * 13.0, 9.8 + k * 0.8), 0.75,
                       "rojo_vivo" if k % 2 else "blanco", lados=14)
            c.nieve((x, lado * 13.0, 9.0 + int((alto - 9) / 0.8) * 0.8), (0.9, 0.9, 0.3), 2)
            for k in range(3):
                c.bola((x + k * 0.5, lado * 13.0, alto + 0.8 + k), (0.55 + k * 0.2,) * 3, "blanco", 2, arrugas=0.15, semilla=k)
        c.nieve((0, lado * 13.0, 0.02), (8.5, 3.6, 0.5), 3)
    c.caja((0, 0, 10.4), (12.6, 28.4, 0.9), "turquesa", 0.25)
    for k in range(11):
        c.nieve((0, -13 + k * 2.6, 10.95), (6.4, 1.8, 0.75), k)
    for x in (-6.35, 6.35):
        c.carambanos((x, -14, 10.0), (x, 14, 10.0), 34, 0.9, "nieve", 0.2, 8)
        c.guirnalda([(x * 1.02, -10, 9.9), (x * 1.02, -5, 9.4), (x * 1.02, 0, 9.9), (x * 1.02, 5, 9.4), (x * 1.02, 10, 9.9)], 0.8, 0.2)
    c.caja((-6.5, 0, 12.6), (0.4, 16.6, 2.3), "rojo_vivo", 0.2)
    c.letrero("FÁBRICA DE REGALOS", (-6.74, 0, 12.6), 1.3, "blanco")
    c.caja((6.5, 0, 12.6), (0.4, 12.0, 2.0), "rojo_vivo", 0.2)
    c.letrero("¡VUELVE PRONTO!", (6.74, 0, 12.6), 1.1, "blanco", "+x")
    for y in (-6.0, 0.0, 6.0):
        c.palo((0, y, 10.0), (0, y, 9.3), 0.06, "negro")
        c.palo((0, y, 9.4), (0, y, 8.9), 0.2, "negro", lados=12, r2=0.7)
        c.bola((0, y, 8.95), (0.4, 0.4, 0.25), "ventana", 2)


MODELOS = {"fabrica": fabrica}
