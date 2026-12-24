"""Decorado nevado: pino, cabaña, muñeco de nieve, roca y montaña (GLB)."""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

_base = {"__name__": "entorno"}
_path = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23\arte\modelos.py"
exec(compile(open(_path, encoding="utf-8").read(), "modelos.py", "exec"), _base)
Kit, mat = _base["Kit"], _base["mat"]

SNOW = mat("e_nieve", (246, 250, 255), 0.0, 0.85)
SHADE = mat("e_nieve_sombra", (196, 214, 238), 0.0, 0.9)
PINE = mat("e_pino", (32, 82, 66), 0.0, 0.95)
PINE2 = mat("e_pino2", (44, 104, 80), 0.0, 0.95)
TRUNK = mat("e_tronco", (105, 70, 48), 0.0, 0.95)
WOOD = mat("e_madera", (150, 96, 58), 0.0, 0.9)
DARK = mat("e_oscuro", (45, 36, 34), 0.0, 0.9)
WARM = mat("e_ventana", (255, 196, 90), 0.0, 0.5, 2.0)
ROCK = mat("e_roca", (110, 120, 140), 0.0, 0.95)
ROCK2 = mat("e_monte", (125, 150, 190), 0.0, 1.0)
RED = mat("e_rojo", (196, 44, 50), 0.0, 0.8)
CARROT = mat("e_zanahoria", (238, 126, 28), 0.0, 0.8)


def skirt(k, z0, z1, radius, m, seed, teeth=11, inner=0.0):
    """Falda de ramas: cono con el borde dentado y caído."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    top = bm.verts.new((0, 0, z1))
    ring = []
    for i in range(teeth * 2):
        a = math.pi * i / teeth
        r = radius * (1.0 if i % 2 == 0 else 0.7) * rnd.uniform(0.9, 1.1)
        z = z0 + (-0.25 if i % 2 == 0 else 0.15) + rnd.uniform(-0.1, 0.1)
        ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
    under = bm.verts.new((0, 0, z0 + inner))
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        bm.faces.new((a, b, top))
        bm.faces.new((b, a, under))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k.add(bm, m)


def pine():
    k = Kit("Pino")
    k.cone((0, 0, 0), (0, 0, 2.2), 0.42, 0.3, TRUNK, seg=10)
    for i, (z, h, r) in enumerate(((1.4, 2.4, 2.9), (2.7, 2.3, 2.45), (3.95, 2.1, 2.0), (5.15, 1.9, 1.55), (6.25, 1.8, 1.1))):
        skirt(k, z, z + h, r, PINE if i % 2 else PINE2, i)
        skirt(k, z + h * 0.34, z + h + 0.08, r * 0.7, SNOW, i + 20, inner=0.2)
    k.ball((0, 0, 0.1), 1.3, SNOW, (1, 1, 0.3), sub=2, jitter=0.1)
    k.build(outline=0)
    k.export("pino.glb")


def gable(k, x0, x1, half, z0, z1, m):
    bm = bmesh.new()
    pts = [(-half, z0), (half, z0), (0, z1)]
    a = [bm.verts.new((x0, y, z)) for y, z in pts]
    b = [bm.verts.new((x1, y, z)) for y, z in pts]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(3):
        bm.faces.new((a[i], b[i], b[(i + 1) % 3], a[(i + 1) % 3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k.add(bm, m)


def cabin():
    k = Kit("Cabana")
    for i in range(8):
        z = 0.25 + i * 0.42
        for y in (-2.1, 2.1):
            k.cone((-2.9, y, z), (2.9, y, z), 0.24, 0.24, WOOD, seg=10)
        for x in (-2.6, 2.6):
            k.cone((x, -2.4, z + 0.18), (x, 2.4, z + 0.18), 0.24, 0.24, WOOD, seg=10)
    gable(k, -2.6, 2.6, 2.2, 3.4, 5.3, WOOD)
    slope = math.atan2(1.9, 2.7)
    for s in (-1, 1):
        for m, lift, width in ((DARK, 0.0, 3.5), (SNOW, 0.24, 3.45)):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, verts=bm.verts, vec=(6.6, width, 0.22 if m is DARK else 0.36))
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.1, segments=2, affect="EDGES")
            bmesh.ops.rotate(bm, verts=bm.verts, matrix=__import__("mathutils").Matrix.Rotation(-s * slope, 3, "X"))
            bmesh.ops.translate(bm, verts=bm.verts, vec=(0, s * 1.38, 4.42 + lift))
            k.add(bm, m)
    # Puerta y ventanas miran hacia -Y
    k.box((0, -2.36, 1.05), (1.15, 0.12, 2.0), DARK)
    for x in (-1.75, 1.75):
        k.box((x, -2.36, 1.8), (1.15, 0.12, 1.05), DARK)
        k.box((x, -2.42, 1.8), (0.95, 0.06, 0.85), WARM, bevel=0.01)
        k.box((x, -2.46, 1.8), (0.07, 0.05, 0.85), DARK, bevel=0)
        k.box((x, -2.46, 1.8), (0.95, 0.05, 0.07), DARK, bevel=0)
        k.ball((x, -2.42, 1.22), 0.62, SNOW, (1, 0.35, 0.22), sub=2, jitter=0.08)
    k.box((1.6, 0.7, 5.2), (0.6, 0.6, 1.5), ROCK)
    k.ball((1.6, 0.7, 6.0), 0.46, SNOW, (1, 1, 0.45), sub=2)
    for i, x in enumerate((-2.9, -2.2, -1.5, -0.8, -0.1, 0.6, 1.3, 2.0, 2.7)):
        k.cone((x, -2.85, 3.42), (x, -2.85, 3.0 - (i % 3) * 0.14), 0.09, 0.0, SNOW, seg=8)
    k.ball((0, 0, 0.0), 3.6, SNOW, (1.15, 0.95, 0.12), sub=3, jitter=0.05)
    k.build(outline=0.03)
    k.export("cabana.glb")


def snowman():
    k = Kit("Muneco")
    for z, r in ((0.95, 1.05), (2.35, 0.75), (3.4, 0.55)):
        k.ball((0, 0, z), r, SNOW, sub=3)
    for y in (-0.18, 0.18):
        k.ball((0.5, y, 3.56), 0.075, DARK, sub=2)
    k.cone((0.52, 0, 3.38), (1.05, 0, 3.33), 0.12, 0.0, CARROT)
    for z in (2.15, 2.45, 2.75):
        k.ball((math.sqrt(max(0.75 ** 2 - (z - 2.35) ** 2, 0)), 0, z), 0.085, DARK, sub=2)
    k.cone((0, 0, 2.88), (0, 0, 3.12), 0.56, 0.52, RED, seg=20)
    k.limb([(0.42, 0.3, 2.98), (0.66, 0.42, 2.35)], 0.12, RED)
    k.cone((0, 0, 3.82), (0, 0, 3.9), 0.62, 0.62, DARK, seg=20)
    k.cone((0, 0, 3.9), (0, 0, 4.5), 0.4, 0.42, DARK, seg=20)
    k.cone((0, 0, 3.94), (0, 0, 4.06), 0.43, 0.43, RED, seg=20)
    for s in (-1, 1):
        k.limb([(0, s * 0.65, 2.5), (0.1, s * 1.4, 2.85), (0.2, s * 1.75, 3.3)], 0.055, TRUNK, seg=6)
        k.limb([(0.1, s * 1.4, 2.85), (0.3, s * 1.8, 2.85)], 0.04, TRUNK, seg=6)
    k.build(outline=0.025)
    k.export("muneco.glb")


def rock():
    k = Kit("Roca")
    for p, r in (((0, 0, 0.5), 1.3), ((1.1, 0.4, 0.3), 0.8), ((-0.9, -0.5, 0.2), 0.7)):
        k.ball(p, r, ROCK, (1.1, 1, 0.75), sub=2, jitter=0.22)
        k.ball((p[0], p[1], p[2] + r * 0.45), r * 0.82, SNOW, (1.1, 1, 0.45), sub=2, jitter=0.1)
    k.build(outline=0)
    k.export("roca.glb")


def mountain():
    k = Kit("Monte")
    for p, r, h, seed in (((0, 0, 0), 40, 46, 1), ((24, 14, 0), 28, 30, 2), ((-28, 8, 0), 30, 34, 3)):
        rnd = random.Random(seed)
        bm = bmesh.new()
        seg = 18
        rings = []
        for lvl, (fr, fz) in enumerate(((1.0, 0.0), (0.68, 0.32), (0.4, 0.62), (0.17, 0.86))):
            rings.append([bm.verts.new((p[0] + r * fr * rnd.uniform(0.85, 1.15) * math.cos(2 * math.pi * i / seg),
                                        p[1] + r * fr * rnd.uniform(0.85, 1.15) * math.sin(2 * math.pi * i / seg),
                                        h * fz * rnd.uniform(0.92, 1.08))) for i in range(seg)])
        peak = bm.verts.new((p[0], p[1], h))
        rock_faces, snow_faces = [], []
        for lvl, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(seg):
                (snow_faces if lvl > 1 or (lvl == 1 and i % 3 == 0) else rock_faces).append(
                    bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])))
        for i in range(seg):
            snow_faces.append(bm.faces.new((rings[-1][i], rings[-1][(i + 1) % seg], peak)))
        for faces, m in ((rock_faces, ROCK2), (snow_faces, SHADE)):
            part = bm.copy()
            part.faces.ensure_lookup_table()
            bm.faces.index_update()
            keep = {f.index for f in faces}
            bmesh.ops.delete(part, geom=[f for f in part.faces if f.index not in keep], context="FACES")
            k.add(part, m)
        bm.free()
    k.build(outline=0)
    k.export("monte.glb")


for build in (pine, cabin, snowman, rock, mountain):
    build()
# Se dejan ocultos para no tapar la moto en la escena.
for name in ("Pino", "Cabana", "Muneco", "Roca", "Monte"):
    for o in bpy.data.collections[name].objects:
        o.hide_set(True)
        o.hide_render = True
