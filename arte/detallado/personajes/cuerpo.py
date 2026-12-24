"""Piezas comunes de los pilotos: cuerpo sentado, ropa, botas, guantes y cara."""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import base

# Ajustado a la moto detallada: asiento, manubrio y apoyo de los pies
CADERA = Vector((-0.70, 0, 1.80))
PECHO = CADERA + Vector((0.28, 0, 0.66))
CABEZA = CADERA + Vector((0.46, 0, 1.40))
MANO_X, MANO_Y, MANO_Z = 0.18, 0.84, 2.40


def color(nombre, rgb, rug=0.7, metal=0.0, brillo=0, barniz=0):
    base.PALETA[nombre] = (rgb, metal, rug, brillo, barniz)
    return nombre


color("piel", (236, 178, 138), 0.6)
color("pelo_cafe", (88, 56, 36), 0.6)
color("pupila", (16, 16, 22), 0.15, barniz=1)


def bola(p, radios, col, detalle=3, ruido=0.0, semilla=0):
    if isinstance(radios, (int, float)):
        radios = (radios,) * 3
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detalle, radius=1)
    rnd = random.Random(semilla)
    for v in bm.verts:
        f = 1 + rnd.uniform(-ruido, ruido)
        v.co = Vector((v.co.x * radios[0] * f, v.co.y * radios[1] * f, v.co.z * radios[2] * f)) + Vector(p)
    return base.objeto("bola", bm, col)


def forma(puntos, radios, col, lados=16):
    """Tubo de grosor variable con extremos redondeados (brazos, piernas, torso)."""
    pts = [Vector(p) for p in puntos]
    piezas = []
    bm, anillos, lateral = bmesh.new(), [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        base_lat = Vector((0, 1, 0)) if lateral is None else lateral
        lateral = (base_lat - d * base_lat.dot(d)).normalized()
        arriba = d.cross(lateral)
        r = radios[i]
        rx, ry = r if isinstance(r, tuple) else (r, r)
        anillos.append([bm.verts.new(p + lateral * (rx * math.cos(a)) + arriba * (ry * math.sin(a)))
                        for a in (2 * math.pi * k / lados for k in range(lados))])
    base.coser(bm, anillos)
    piezas.append(base.objeto("forma", bm, col))
    for p, r in ((pts[0], radios[0]), (pts[-1], radios[-1])):
        piezas.append(bola(p, min(r) if isinstance(r, tuple) else r, col, 2))
    return piezas


def fundir(piezas, col, voxel=0.024, conservar=0.25):
    """Une piezas solapadas en una sola superficie suave (tela o pelaje)."""
    planas = []
    for p in piezas:
        planas += p if isinstance(p, list) else [p]
    bm = bmesh.new()
    for o in planas:
        bm.from_mesh(o.data)
        bpy.data.objects.remove(o)
    o = base.objeto("fundido", bm, col, suave=False)
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.6, 5
    o.modifiers.new("d", "DECIMATE").ratio = conservar
    dg = bpy.context.evaluated_depsgraph_get()
    nueva = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = nueva
    o.data.shade_smooth()
    return o


def mechones(centro, radios, col, cantidad, largo, semilla, filtro=None, grosor=0.05):
    """Puntas de pelo repartidas sobre un elipsoide."""
    largo, grosor, cantidad = largo * 0.55, grosor * 1.35, int(cantidad * 1.25)  # pelaje suave, sin pinchos
    bm = bmesh.new()
    c = Vector(centro)
    rnd = random.Random(semilla)
    oro = math.pi * (3 - math.sqrt(5))
    for i in range(cantidad):
        z = 1 - 2 * (i + 0.5) / cantidad
        h = math.sqrt(1 - z * z)
        d = Vector((h * math.cos(oro * i), h * math.sin(oro * i), z))
        if filtro and not filtro(d):
            continue
        p = c + Vector((d.x * radios[0], d.y * radios[1], d.z * radios[2])) * 0.93
        caida = (d + Vector((-0.35, 0, -0.75))).normalized()
        a = caida.orthogonal().normalized() * grosor
        b = caida.cross(a).normalized() * grosor
        punta = bm.verts.new(p + caida * largo * rnd.uniform(0.7, 1.3) + d * 0.03)
        base_v = [bm.verts.new(p + a * math.cos(t) + b * math.sin(t)) for t in (0, 2.09, 4.19)]
        for k in range(3):
            bm.faces.new((base_v[k], base_v[(k + 1) % 3], punta))
    return base.objeto("mechones", bm, col, suave=False)


def cuerpo(chaqueta, detalle, pantalon, bota, guante, grosor=1.0, mochila="negro"):
    g = grosor
    # Chaqueta acolchada en gajos
    torso = [forma([CADERA + Vector((0, 0, 0.08)), CADERA + Vector((0.08, 0, 0.28)), CADERA + Vector((0.18, 0, 0.48)),
                    PECHO + Vector((0, 0, 0.02)), PECHO + Vector((0.08, 0, 0.26))],
                   [(0.34 * g, 0.29 * g), (0.37 * g, 0.32 * g), (0.42 * g, 0.35 * g), (0.45 * g, 0.34 * g), (0.21, 0.19)], chaqueta)]
    for s in (-1, 1):
        hombro = PECHO + Vector((0.02, s * 0.37 * g, 0.08))
        codo = Vector((-0.12, s * 0.80 * g, 2.16))
        muneca = Vector((MANO_X - 0.12, s * (MANO_Y - 0.01), MANO_Z - 0.04))
        torso.append(forma([hombro, hombro.lerp(codo, 0.5), codo], [0.20 * g, 0.17 * g, 0.14 * g], chaqueta))
        torso.append(forma([codo, codo.lerp(muneca, 0.5), muneca], [0.14 * g, 0.135 * g, 0.11 * g], chaqueta))
    fundir(torso, chaqueta)
    for z in (0.20, 0.38, 0.56):  # costuras del acolchado
        x = z * 0.42
        anillo = [CADERA + Vector((x + math.cos(a) * (0.36 + z * 0.16) * g, math.sin(a) * (0.31 + z * 0.08) * g, z))
                  for a in (2 * math.pi * i / 24 for i in range(25))]
        base.tubo("costura", anillo, 0.012, detalle, curvo=False, lados=6)
    base.tubo("cierre", [CADERA + Vector((0.43 * g, 0, 0.16)), PECHO + Vector((0.36 * g, 0, -0.12)),
                         PECHO + Vector((0.34 * g, 0, 0.14))], 0.018, "cromo")
    base.caja("tirador", PECHO + Vector((0.37 * g, 0, 0.12)), (0.03, 0.035, 0.11), "cromo", bisel=0.008)
    base.tubo("cinturon", [CADERA + Vector((0.03 + math.cos(a) * 0.37 * g, math.sin(a) * 0.32 * g, 0.13))
                           for a in (2 * math.pi * i / 24 for i in range(25))], 0.045, "negro", curvo=False, lados=8)
    base.caja("hebilla", CADERA + Vector((0.42 * g, 0, 0.13)), (0.05, 0.13, 0.10), "cromo", bisel=0.015)
    # Capucha caída y mochila
    fundir([forma([PECHO + Vector((-0.30, -0.24, 0.20)), PECHO + Vector((-0.36, 0, 0.30)), PECHO + Vector((-0.30, 0.24, 0.20))],
                  [0.13, 0.17, 0.13], detalle)], detalle)
    base.caja("mochila", PECHO + Vector((-0.50 * g, 0, -0.18)), (0.26, 0.46, 0.50), mochila, bisel=0.11, giro=(0, 0.35, 0))
    base.caja("bolsillo_mochila", PECHO + Vector((-0.66 * g, 0, -0.26)), (0.10, 0.32, 0.22), detalle, bisel=0.045, giro=(0, 0.35, 0))
    for s in (-1, 1):
        base.tubo("tirante", [PECHO + Vector((-0.20, s * 0.24, 0.30)), PECHO + Vector((0.20, s * 0.26, 0.30)),
                              PECHO + Vector((0.37 * g, s * 0.27, 0.02)), PECHO + Vector((0.20, s * 0.33, -0.34))], 0.036, "negro")
        base.caja("broche", PECHO + Vector((0.41 * g, s * 0.27, 0.0)), (0.05, 0.10, 0.09), "aluminio", bisel=0.015)
        base.caja("tapa_bolsillo", CADERA + Vector((0.43 * g, s * 0.21, 0.30)), (0.05, 0.17, 0.035), detalle, bisel=0.012)
    # Piernas
    piernas = [bola(CADERA + Vector((0, 0, -0.04)), (0.34 * g, 0.34 * g, 0.24), pantalon)]
    for s in (-1, 1):
        cadera = CADERA + Vector((0.02, s * 0.22, -0.06))
        rodilla = Vector((0.04, s * 0.80, 1.55))
        tobillo = Vector((0.26, s * 0.90, 0.98))
        piernas.append(forma([cadera, cadera.lerp(rodilla, 0.5), rodilla], [0.21 * g, 0.19 * g, 0.15 * g], pantalon))
        piernas.append(forma([rodilla, rodilla.lerp(tobillo, 0.5), tobillo], [0.15 * g, 0.145 * g, 0.12 * g], pantalon))
        bola(rodilla + Vector((0.13 * g, s * 0.02, 0.02)), (0.07, 0.13, 0.15), "acero_osc")
        base.caja("bolsillo", cadera.lerp(rodilla, 0.55) + Vector((0, s * 0.19 * g, 0)), (0.24, 0.09, 0.20), "negro", bisel=0.035)
        # Bota
        fundir([forma([tobillo + Vector((-0.02, 0, 0.08)), tobillo + Vector((0, 0, -0.18))], [0.17 * g, 0.19 * g], bota),
                forma([tobillo + Vector((0, 0, -0.18)), tobillo + Vector((0.30, 0, -0.22))], [0.18 * g, 0.15 * g], bota)], bota)
        base.caja("suela", tobillo + Vector((0.14, 0, -0.38)), (0.62, 0.38 * g, 0.09), "negro", bisel=0.04)
        for dz in (0.02, -0.11):
            base.tubo("correa", [tobillo + Vector((math.cos(a) * 0.19 * g, math.sin(a) * 0.19 * g, dz))
                                 for a in (2 * math.pi * i / 20 for i in range(21))], 0.028, "negro", curvo=False, lados=6)
            base.caja("hebilla_bota", tobillo + Vector((0.01, s * 0.21 * g, dz)), (0.09, 0.03, 0.06), "cromo", bisel=0.01)
        # Guante con dedos que rodean el puño
        m = Vector((MANO_X, s * MANO_Y, MANO_Z))
        mano = [bola(m + Vector((-0.05, 0, 0.03)), (0.12, 0.13, 0.10), guante)]
        for i in range(4):
            y = m.y + (i - 1.5) * 0.055
            mano.append(forma([Vector((m.x - 0.03, y, m.z + 0.08)), Vector((m.x + 0.08, y, m.z + 0.05)),
                               Vector((m.x + 0.09, y, m.z - 0.06))], [0.036] * 3, guante, lados=8))
        fundir(mano, guante, voxel=0.014, conservar=0.3)
        base.cilindro("punho", muneca_de(s, g), muneca_de(s, g).lerp(m, 0.45), 0.135 * g, detalle, bisel=0.02)


def muneca_de(s, g):
    codo = Vector((-0.12, s * 0.80 * g, 2.16))
    return codo.lerp(Vector((MANO_X - 0.12, s * (MANO_Y - 0.01), MANO_Z - 0.04)), 0.72)


def ojos(c, x, separacion, z, iris, tam=1.0, ceja="pupila", inclinacion=0.25):
    for s in (-1, 1):
        p = c + Vector((x, s * separacion, z))
        bola(p, (0.055 * tam, 0.098 * tam, 0.082 * tam), "blanco")
        bola(p + Vector((0.038 * tam, -s * 0.008, -0.004)), (0.030 * tam, 0.058 * tam, 0.060 * tam), iris)
        bola(p + Vector((0.060 * tam, -s * 0.01, -0.004)), (0.014 * tam, 0.031 * tam, 0.036 * tam), "pupila")
        bola(p + Vector((0.074 * tam, s * 0.014, 0.022 * tam)), 0.013 * tam, "blanco", 2)
        if ceja:
            base.tubo("parpado", [p + Vector((0.025, -s * 0.10 * tam, 0.035)), p + Vector((0.055, 0, 0.085 * tam)),
                                  p + Vector((0.01, s * 0.11 * tam, 0.06 * tam))], 0.014, "pupila")
            base.tubo("ceja", [p + Vector((0.02, -s * 0.09 * tam, 0.12 * tam - inclinacion * 0.12)),
                               p + Vector((0.035, 0, 0.155 * tam)),
                               p + Vector((-0.02, s * 0.12 * tam, 0.14 * tam + inclinacion * 0.12))], 0.018, ceja)


def antiparras(c, radio, altura, marco, lente, grande=1.0):
    """Gafas de nieve subidas sobre la frente, con su correa."""
    x = math.sqrt(max(radio ** 2 - altura ** 2, 0.01))
    base.tubo("correa", [c + Vector((x * math.cos(a) * 1.02, radio * 0.99 * math.sin(a) * x / radio * 1.12, altura))
                         for a in (2 * math.pi * i / 28 for i in range(29))], 0.045 * grande, "negro", curvo=False, lados=8)
    for s in (-1, 1):
        p = c + Vector((x * 1.04, s * 0.155 * grande, altura + 0.01))
        bola(p, (0.085 * grande, 0.175 * grande, 0.118 * grande), marco)
        bola(p + Vector((0.042 * grande, 0, 0)), (0.062 * grande, 0.138 * grande, 0.084 * grande), lente)
