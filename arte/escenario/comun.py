"""Piezas compartidas del escenario: colores, nieve, carámbanos, letreros.

Unidades del juego: la pista mide 16 de ancho. Arriba +Z; la pista avanza en +X.
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

import base

base.PALETA.update({
    "madera": ((158, 98, 52), 0, 0.75, 0, 0),
    "madera_osc": ((100, 60, 34), 0, 0.8, 0, 0),
    "madera_clara": ((214, 164, 102), 0, 0.7, 0, 0),
    "cuerda": ((196, 160, 104), 0, 0.9, 0, 0),
    "piedra": ((134, 132, 138), 0, 0.85, 0, 0),
    "piedra_osc": ((104, 92, 88), 0, 0.9, 0, 0),
    "ladrillo": ((168, 74, 56), 0, 0.85, 0, 0),
    "crema": ((232, 196, 140), 0, 0.7, 0, 0),
    "hielo": ((130, 210, 240), 0.1, 0.12, 0.12, 1.0),
    "hielo_claro": ((196, 238, 252), 0.0, 0.15, 0.18, 0.8),
    "agua": ((64, 186, 214), 0.1, 0.08, 0.25, 1.0),
    "chocolate": ((112, 62, 34), 0.0, 0.14, 0, 1.0),
    "chocolate_claro": ((164, 102, 60), 0.0, 0.2, 0, 0.8),
    "rojo_vivo": ((214, 40, 44), 0, 0.4, 0, 0.5),
    "verde_pino": ((40, 108, 72), 0, 0.8, 0, 0),
    "verde_hoja": ((64, 140, 84), 0, 0.75, 0, 0),
    "turquesa": ((34, 182, 196), 0, 0.45, 0, 0),
    "naranja_vivo": ((242, 116, 30), 0, 0.45, 0, 0.3),
    "amarillo_vivo": ((250, 196, 40), 0, 0.4, 0, 0),
    "morado": ((134, 80, 190), 0, 0.45, 0, 0),
    "ventana": ((255, 196, 90), 0, 0.3, 2.2, 0),
    "bombillo_rojo": ((255, 60, 60), 0, 0.3, 2.5, 0),
    "bombillo_verde": ((60, 240, 110), 0, 0.3, 2.5, 0),
    "bombillo_azul": ((70, 160, 255), 0, 0.3, 2.5, 0),
    "bombillo_amarillo": ((255, 214, 60), 0, 0.3, 2.5, 0),
})

BOMBILLOS = ("bombillo_rojo", "bombillo_amarillo", "bombillo_verde", "bombillo_azul")


def bola(centro, radios, color, sub=2, aplastar=None, arrugas=0.0, semilla=1, suave=True, giro=0.0):
    """Elipsoide; `aplastar` recorta la parte de abajo (nieve), `arrugas` la hace irregular."""
    rnd = random.Random(semilla)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        k = 1 + rnd.uniform(-arrugas, arrugas)
        v.co = Vector((v.co.x * radios[0] * k, v.co.y * radios[1] * k, v.co.z * radios[2] * k))
        if aplastar is not None and v.co.z < -radios[2] * aplastar:
            v.co.z = -radios[2] * aplastar
    if giro:
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(giro, 3, "Z"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=centro)
    return base.objeto("bola", bm, color, suave=suave, angulo=60 if suave else 20)


def nieve(centro, radios, semilla=1):
    return bola(centro, radios, "nieve", 2, aplastar=0.25, arrugas=0.09, semilla=semilla)


def caja(centro, tam, color, bisel=0.06, giro=(0, 0, 0)):
    return base.caja("caja", centro, tam, color, bisel=bisel, giro=giro)


def palo(a, b, r, color, lados=10, r2=None):
    return base.cilindro("palo", a, b, r, color, lados=lados, bisel=0, r2=r2)


def carambanos(a, b, cantidad, largo, color="hielo_claro", radio=0.14, semilla=3):
    rnd = random.Random(semilla)
    a, b = Vector(a), Vector(b)
    for i in range(cantidad):
        p = a.lerp(b, (i + 0.5) / cantidad)
        h = largo * rnd.uniform(0.4, 1.0)
        palo(p, p - Vector((0, 0, h)), radio * rnd.uniform(0.7, 1.2), color, lados=6, r2=0.0)


def guirnalda(puntos, separacion=0.55, radio=0.11, cable="verde_pino"):
    """Cable con bombillos de colores que brillan de noche."""
    pts = base.suavizar(puntos, 8)
    base.tubo("cable", pts, 0.035, cable, curvo=False, lados=5)
    recorrido, n = 0.0, 0
    for a, b in zip(pts, pts[1:]):
        recorrido += (b - a).length
        if recorrido >= separacion:
            recorrido, n = 0.0, n + 1
            bola(b - Vector((0, 0, radio)), (radio, radio, radio * 1.35), BOMBILLOS[n % 4], 1)


def letrero(cadena, centro, tam, color, cara="-x"):
    """Texto de pie. `cara` es hacia dónde mira."""
    bm = base.texto(cadena, tam)
    for v in bm.verts:
        u, w = v.co.x, v.co.y
        v.co = Vector(centro) + Vector({"-x": (0, -u, w), "+x": (0, u, w), "-y": (u, 0, w)}[cara])
    return base.objeto("letra", bm, color, suave=False)


def arbolito(pos, alto=3.0, adornos=True, semilla=5):
    x, y, z = pos
    palo((x, y, z), (x, y, z + alto * 0.22), alto * 0.07, "madera_osc")
    rnd = random.Random(semilla)
    for i in range(3):
        base_z, r = z + alto * (0.16 + i * 0.24), alto * (0.34 - i * 0.075)
        palo((x, y, base_z), (x, y, base_z + alto * 0.36), r, "verde_pino", lados=12, r2=0.0)
        nieve((x, y, base_z + alto * 0.2), (r * 0.52, r * 0.52, alto * 0.05), semilla + i)
        if adornos:
            for k in range(5):
                a = rnd.uniform(0, 2 * math.pi)
                bola((x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72, base_z + alto * 0.09),
                     (alto * 0.03,) * 3, BOMBILLOS[(k + i) % 4], 1)


def regalo(pos, lado, color="rojo_vivo", cinta="amarillo_vivo", giro=0.0):
    x, y, z = pos
    c = Vector((x, y, z + lado / 2))
    caja(c, (lado, lado, lado), color, lado * 0.06, (0, 0, giro))
    caja(c, (lado * 1.04, lado * 0.16, lado * 1.04), cinta, 0.01, (0, 0, giro))
    caja(c, (lado * 0.16, lado * 1.04, lado * 1.04), cinta, 0.01, (0, 0, giro))
    for s in (-1, 1):
        bola(c + Vector((s * lado * 0.14, 0, lado * 0.6)), (lado * 0.17, lado * 0.1, lado * 0.11), cinta, 1, giro=giro)


def baston(pos, alto=2.6, radio=0.14, hacia=(1, 0)):
    """Bastón de caramelo a rayas."""
    x, y, z = pos
    dx, dy = hacia
    curva = [(x, y, z), (x, y, z + alto * 0.78), (x + dx * alto * 0.07, y + dy * alto * 0.07, z + alto * 0.95),
             (x + dx * alto * 0.19, y + dy * alto * 0.19, z + alto), (x + dx * alto * 0.29, y + dy * alto * 0.29, z + alto * 0.88)]
    pts = base.suavizar(curva, 14)
    paso = max(1, len(pts) // 14)
    for i in range(0, len(pts) - 1, paso):
        base.tubo("raya", pts[i:i + paso + 1], radio, "rojo_vivo" if (i // paso) % 2 else "blanco", curvo=False, lados=10)
