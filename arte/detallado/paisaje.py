"""Fondo de la foto: pinos nevados, montículos y huellas (no se exporta al juego)."""
import math
import random

import bmesh
import bpy
from mathutils import Vector

import base


def _mat(nombre, rgb, rugosidad=0.9):
    base.PALETA.setdefault(nombre, (rgb, 0.0, rugosidad, 0, 0))
    return base.material(nombre)


def _malla(nombre, bm, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def _falda(z0, z1, radio, semilla, ramas=16):
    rnd = random.Random(semilla)
    bm = bmesh.new()
    punta = bm.verts.new((0, 0, z1))
    borde = []
    for i in range(ramas * 2):
        a = math.pi * i / ramas
        r = radio * (1.0 if i % 2 == 0 else 0.62) * rnd.uniform(0.85, 1.12)
        borde.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z0 + (-0.22 if i % 2 == 0 else 0.1) + rnd.uniform(-0.08, 0.08))))
    centro = bm.verts.new((0, 0, z0 + 0.2))
    for i, a in enumerate(borde):
        b = borde[(i + 1) % len(borde)]
        bm.faces.new((a, b, punta))
        bm.faces.new((b, a, centro))
    return bm


def _pino():
    """Mallas de un pino alto (se reutilizan en todos)."""
    tronco = bmesh.new()
    bmesh.ops.create_cone(tronco, cap_ends=True, segments=10, radius1=0.28, radius2=0.12, depth=8)
    bmesh.ops.translate(tronco, verts=tronco.verts, vec=(0, 0, 4))
    mallas = [_malla("_tronco", tronco, _mat("p_tronco", (84, 56, 40)))]
    for i in range(8):
        z, r = 1.8 + i * 0.9, 2.3 - i * 0.24
        mallas.append(_malla("_rama", _falda(z, z + 1.45, r, i), _mat("p_hoja", (34, 66, 58))))
        mallas.append(_malla("_nieve", _falda(z + 0.24, z + 1.52, r * 0.86, i), _mat("p_nieve_pino", (225, 236, 252))))
    return mallas


def construir(direccion_camara):
    """Devuelve los objetos creados, detrás de la moto respecto a la cámara."""
    rnd = random.Random(5)
    creados = []

    def poner(me, pos, escala=(1, 1, 1), giro=0.0):
        o = bpy.data.objects.new("_fondo", me)
        o.location, o.scale, o.rotation_euler.z = pos, escala, giro
        bpy.context.scene.collection.objects.link(o)
        creados.append(o)

    frente = -Vector((direccion_camara[0], direccion_camara[1], 0)).normalized()
    lado = Vector((-frente.y, frente.x, 0))
    pino = _pino()
    for i in range(130):
        lejos = rnd.uniform(9, 75)
        ancho = rnd.uniform(-1, 1) * (8 + lejos * 0.5)
        if abs(ancho) < 2.5 + lejos * 0.05:  # claro central, como un camino
            continue
        p = frente * lejos + lado * ancho
        s, giro = rnd.uniform(0.55, 1.15), rnd.uniform(0, 6.3)
        for me in pino:
            poner(me, p, (s, s, s), giro)

    bola = bmesh.new()
    bmesh.ops.create_icosphere(bola, subdivisions=4, radius=1)
    monton = _malla("_monton", bola, _mat("p_suelo", (214, 228, 248)))
    monton.shade_smooth()
    for i in range(60):
        p = Vector((rnd.uniform(-18, 18), rnd.uniform(-10, 22), -0.05))
        if -3.5 < p.x < 4.5 and -3.5 < p.y < 2.5:
            continue
        s = rnd.uniform(0.6, 1.8)
        poner(monton, p, (s * 1.6, s, s * 0.3), rnd.uniform(0, 3.1))
    copo = bmesh.new()
    bmesh.ops.create_icosphere(copo, subdivisions=1, radius=0.02)
    copo_me = _malla("_copo", copo, base.material("nieve"))
    for i in range(260):
        poner(copo_me, (rnd.uniform(-6, 8), rnd.uniform(-5, 8), rnd.uniform(0.2, 7)), (rnd.uniform(0.4, 1.1),) * 3)
    return creados
