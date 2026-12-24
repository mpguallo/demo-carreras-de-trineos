"""Construye en Blender la moto de nieve y los 6 pilotos, y los exporta a GLB.

Frente del vehículo: +X. Arriba: +Z. Se ejecuta dentro de Blender.
La carrocería se exporta como un nodo aparte ("Carroceria") para que la app
pueda cambiarle el color según el piloto.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23"
OUT = os.path.join(ROOT, "mobile", "assets", "models")
os.makedirs(OUT, exist_ok=True)


def mat(name, rgb, metal=0.0, rough=0.55, glow=0.0):
    """Material PBR; el color se da en sRGB (0-255)."""
    linear = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in rgb]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*linear, 1)
    n.inputs["Metallic"].default_value = metal
    n.inputs["Roughness"].default_value = rough
    if glow:
        n.inputs["Emission Color"].default_value = (*linear, 1)
        n.inputs["Emission Strength"].default_value = glow
    m.diffuse_color = (*linear, 1)
    return m


RED = mat("m_rojo", (200, 30, 35), 0.1, 0.3)
BLACK = mat("m_negro", (28, 28, 32), 0.0, 0.5)
RUBBER = mat("m_goma", (45, 45, 50), 0.0, 0.85)
CHROME = mat("m_cromo", (215, 220, 228), 1.0, 0.22)
STEEL = mat("m_acero", (140, 146, 155), 0.8, 0.4)
YELLOW = mat("m_amarillo", (240, 190, 35), 0.1, 0.4)
WHITE = mat("m_blanco", (245, 248, 252), 0.0, 0.8)
FUR_BLUE = mat("m_pelaje", (210, 228, 245), 0.0, 0.9)
LIGHT = mat("m_luz", (235, 248, 255), 0.0, 0.3, 4.0)
BLUE = mat("m_azul", (40, 120, 205))
CYAN = mat("m_cian", (45, 200, 225), 0.0, 0.3, 0.8)
TEAL = mat("m_turquesa", (30, 185, 195))
LIME = mat("m_lima", (190, 230, 45))
NAVY = mat("m_marino", (38, 50, 75))
ORANGE = mat("m_naranja", (240, 125, 25))
BROWN = mat("m_cafe", (125, 78, 45), 0.0, 0.75)
CINNAMON = mat("m_canela", (182, 112, 62), 0.0, 0.85)
OLIVE = mat("m_oliva", (95, 100, 78))
SKIN = mat("m_piel", (232, 176, 135))
YSKIN = mat("m_piel_yeti", (125, 160, 205))
HAIR = mat("m_pelo", (80, 52, 35), 0.0, 0.8)
PURPLE = mat("m_morado", (130, 70, 185))
GOLD = mat("m_dorado", (240, 185, 40), 0.55, 0.35)
PINK = mat("m_rosa", (240, 150, 170))
VISOR = mat("m_visor", (255, 165, 30), 0.7, 0.12)
VISOR2 = mat("m_visor_morado", (150, 90, 225), 0.7, 0.12)
GLASS = mat("m_vidrio", (140, 215, 245), 0.5, 0.1)


def replace_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get()
    old = o.data
    o.data = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    bpy.data.meshes.remove(old)


def fuse(o):
    """Une las piezas solapadas en una sola superficie suave."""
    remesh = o.modifiers.new("r", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", 0.028
    smooth = o.modifiers.new("s", "SMOOTH")
    smooth.factor, smooth.iterations = 0.6, 6
    o.modifiers.new("d", "DECIMATE").ratio = 0.22
    replace_mesh(o)
    for poly in o.data.polygons:
        poly.use_smooth = True


def add_outline(col, width):
    """Contorno negro: copia inflada con las caras invertidas."""
    ink = mat("m_contorno", (14, 14, 20), 0.0, 1.0)
    ink.use_backface_culling = True
    n = next(n for n in ink.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Specular IOR Level"].default_value = 0.0
    bm = bmesh.new()
    for o in list(col.objects):
        part = bmesh.new()
        part.from_mesh(o.data)
        bmesh.ops.remove_doubles(part, verts=part.verts, dist=0.001)
        part.normal_update()
        moves = [(v, v.normal * width) for v in part.verts]
        for v, d in moves:
            v.co += d
        bmesh.ops.reverse_faces(part, faces=part.faces)
        me = bpy.data.meshes.new("tmp")
        part.to_mesh(me)
        part.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    for f in bm.faces:
        f.material_index = 0
    me = bpy.data.meshes.new("Contorno")
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(ink)
    o = bpy.data.objects.new(f"{col.name}.Contorno", me)
    o["nodo"] = "Contorno"
    col.objects.link(o)


class Kit:
    """Acumula mallas por grupo y crea un objeto por (grupo, material)."""

    def __init__(self, name):
        self.col = bpy.data.collections.get(name)
        if self.col:
            for o in list(self.col.objects):
                bpy.data.objects.remove(o)
        else:
            self.col = bpy.data.collections.new(name)
            bpy.context.scene.collection.children.link(self.col)
        self.parts = {}

    def add(self, bm, m, group=None):
        key = (group or m.name, m.name)
        target = self.parts.setdefault(key, bmesh.new())
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        target.from_mesh(me)
        bpy.data.meshes.remove(me)

    def ball(self, p, r, m, scale=(1, 1, 1), group=None, sub=3, rot=None, jitter=0.0):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        if jitter:
            rnd = random.Random(int((p[0] * 37 + p[1] * 101 + p[2] * 13) * 100))
            for v in bm.verts:
                v.co *= 1 + rnd.uniform(-jitter, jitter)
        bmesh.ops.scale(bm, verts=bm.verts, vec=scale)
        if rot:
            bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(rot[0], 3, rot[1]))
        bmesh.ops.translate(bm, verts=bm.verts, vec=p)
        for f in bm.faces:
            f.smooth = not jitter
        self.add(bm, m, group)

    def cone(self, a, b, r1, r2, m, group=None, seg=16):
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d.length)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=d.to_track_quat("Z", "Y").to_matrix())
        bmesh.ops.translate(bm, verts=bm.verts, vec=(a + b) / 2)
        for f in bm.faces:
            f.smooth = len(f.verts) == 4
        self.add(bm, m, group)

    def limb(self, pts, r, m, group=None, seg=12):
        """Tubo redondeado que pasa por los puntos (brazos, barras, cables)."""
        for a, b in zip(pts, pts[1:]):
            self.cone(a, b, r, r, m, group, seg)
        for p in pts:
            self.ball(p, r, m, group=group, sub=2)

    def box(self, center, size, m, group=None, bevel=0.05, pitch=0.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, verts=bm.verts, vec=size)
        if bevel:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, profile=0.5, affect="EDGES")
        if pitch:
            bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(pitch, 3, "Y"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=center)
        self.add(bm, m, group)

    def loft(self, sections, m, group=None, seg=28):
        """Cascarón suave a partir de secciones (x, z_centro, medio_ancho, medio_alto)."""
        bm = bmesh.new()
        rings = []
        for x, z, w, h in sections:
            ring = []
            for i in range(seg):
                t = 2 * math.pi * i / seg
                c, s = math.cos(t), math.sin(t)
                ring.append(bm.verts.new((x, w * math.copysign(abs(c) ** 0.7, c), z + h * math.copysign(abs(s) ** 0.7, s))))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for i in range(seg):
                bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])).smooth = True
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, m, group)

    def build(self, soft=(), outline=0.02):
        for (group, mname), bm in self.parts.items():
            name = group if group != mname else mname
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(bpy.data.materials[mname])
            o = bpy.data.objects.new(f"{self.col.name}.{name}", me)
            o["nodo"] = name
            self.col.objects.link(o)
            if group in soft or mname in soft:
                fuse(o)
        if outline:
            add_outline(self.col, outline)

    def export(self, filename):
        # Se exporta con nombres de nodo limpios y luego se restauran.
        objs = list(self.col.objects)
        old = [o.name for o in objs]
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.name = o["nodo"]
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, filename), export_format="GLB",
                                  use_selection=True, export_animations=False)
        for o, n in zip(objs, old):
            o.name = n


# ---------------------------------------------------------------- moto de nieve
def snowmobile():
    k = Kit("MotoNieve")
    body = "Carroceria"
    # Capó redondeado
    k.loft([(0.15, 1.12, 0.50, 0.42), (0.55, 1.20, 0.68, 0.55), (1.15, 1.20, 0.80, 0.55),
            (1.75, 1.08, 0.82, 0.44), (2.20, 0.98, 0.68, 0.31), (2.45, 0.93, 0.38, 0.18)], RED, body)
    k.box((-0.75, 0, 0.93), (2.2, 0.74, 0.2), RED, body, 0.06)
    # Rejillas de ventilación
    for s in (-1, 1):
        for i in range(4):
            k.box((1.78 + i * 0.14, s * (0.77 - i * 0.05), 0.86 - i * 0.008), (0.055, 0.06, 0.24), BLACK, bevel=0.015, pitch=0.45)
    # Asiento, caja trasera, parrilla y faldón
    k.loft([(-1.25, 1.22, 0.26, 0.12), (-0.95, 1.27, 0.34, 0.19), (-0.35, 1.24, 0.32, 0.17), (0.15, 1.36, 0.27, 0.22)], BLACK)
    k.box((-1.62, 0, 1.22), (0.62, 0.72, 0.36), YELLOW, bevel=0.09)
    k.box((-1.66, 0, 1.415), (0.34, 0.42, 0.04), BLACK, bevel=0.01)
    k.limb([(-1.75, -0.40, 1.02), (-2.12, -0.40, 1.45), (-2.12, 0.40, 1.45), (-1.75, 0.40, 1.02)], 0.035, CHROME)
    k.box((-2.05, 0, 0.82), (0.06, 0.8, 0.5), BLACK, bevel=0.02, pitch=0.35)
    # Escape cromado con aletas
    for s in (-1, 1):
        k.cone((-1.75, s * 0.52, 0.93), (-0.65, s * 0.52, 0.93), 0.2, 0.2, CHROME, seg=24)
        k.cone((-1.9, s * 0.52, 0.93), (-1.75, s * 0.52, 0.93), 0.14, 0.2, BLACK)
        for i in range(7):
            x = -0.62 + i * 0.075
            k.cone((x, s * 0.52, 0.93), (x + 0.04, s * 0.52, 0.93), 0.175, 0.175, STEEL)
        k.limb([(-0.1, s * 0.52, 0.93), (0.2, s * 0.56, 0.78), (0.6, s * 0.55, 0.9)], 0.06, CHROME)
    # Oruga con ruedas y tacos
    zc, r, x0, x1 = 0.44, 0.34, -1.6, 0.25
    path = []
    n = 18
    for i in range(n + 1):
        path.append((x0 + (x1 - x0) * i / n, zc + r))
    for i in range(1, 12):
        a = math.pi / 2 - math.pi * i / 12
        path.append((x1 + r * math.cos(a), zc + r * math.sin(a)))
    for i in range(n + 1):
        path.append((x1 - (x1 - x0) * i / n, zc - r))
    for i in range(1, 12):
        a = -math.pi / 2 - math.pi * i / 12
        path.append((x0 + r * math.cos(a), zc + r * math.sin(a)))
    for a, b in zip(path, path[1:] + path[:1]):
        d = Vector((b[0] - a[0], 0, b[1] - a[1]))
        mid = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2))
        ang = -math.atan2(d.z, d.x)
        k.box(mid, (d.length + 0.02, 0.76, 0.07), RUBBER, bevel=0, pitch=ang)
        k.box(mid, (0.04, 0.8, 0.12), BLACK, bevel=0, pitch=ang)
    for x, rad in ((x0, 0.27), (-0.95, 0.17), (-0.4, 0.17), (x1, 0.27)):
        z = zc if rad > 0.2 else zc - 0.1
        for s in (-1, 1):
            k.cone((x, s * 0.32, z), (x, s * 0.42, z), rad, rad, STEEL, seg=24)
            k.cone((x, s * 0.42, z), (x, s * 0.435, z), rad * 0.55, rad * 0.55, CHROME, seg=20)
            k.cone((x, s * 0.43, z), (x, s * 0.47, z), rad * 0.18, rad * 0.18, BLACK)
    for s in (-1, 1):
        k.box((-0.7, s * 0.40, 0.36), (1.45, 0.06, 0.1), RED, body, 0.02)
    # Esquís delanteros con asa roja
    for s in (-1, 1):
        y = s * 1.02
        k.box((1.72, y, 0.1), (1.55, 0.3, 0.07), BLACK, bevel=0.025)
        k.limb([(2.45, y, 0.12), (2.68, y, 0.2), (2.86, y, 0.38)], 0.075, BLACK)
        k.box((1.55, y, 0.19), (0.7, 0.2, 0.12), RED, body, 0.04)
        k.limb([(1.6, y, 0.22), (2.2, y, 0.55), (2.55, y, 0.62), (2.74, y, 0.52), (2.82, y, 0.38)], 0.065, RED, body)
        k.box((1.45, y, 0.34), (0.24, 0.24, 0.2), STEEL)
        k.limb([(1.45, y, 0.4), (1.45, y, 0.68)], 0.07, CHROME)
        k.limb([(1.45, y, 0.64), (1.15, s * 0.5, 0.9)], 0.055, CHROME)
        k.limb([(1.45, y, 0.45), (1.3, s * 0.45, 0.68)], 0.045, STEEL)
    # Parachoques cromado que rodea el capó
    k.limb([(0.45, -0.79, 1.03), (1.2, -0.9, 1.0), (1.85, -0.88, 0.94), (2.3, -0.66, 0.9), (2.56, -0.3, 0.88),
            (2.56, 0.3, 0.88), (2.3, 0.66, 0.9), (1.85, 0.88, 0.94), (1.2, 0.9, 1.0), (0.45, 0.79, 1.03)], 0.045, CHROME)
    # Caja de faros
    k.box((1.02, 0, 1.79), (0.62, 1.04, 0.36), BLACK, bevel=0.13, pitch=0.08)
    for y in (-0.37, -0.23, -0.09, 0.16, 0.30, 0.44):
        k.ball((1.35, y - 0.035, 1.765), 0.072, LIGHT, sub=2)
        k.cone((1.3, y - 0.035, 1.765), (1.34, y - 0.035, 1.765), 0.09, 0.09, CHROME)
    # Manubrio
    k.limb([(0.6, 0, 1.55), (0.45, 0, 2.02)], 0.07, BLACK)
    k.limb([(0.25, -0.72, 2.12), (0.45, -0.3, 2.04), (0.45, 0.3, 2.04), (0.25, 0.72, 2.12)], 0.045, CHROME)
    for s in (-1, 1):
        k.limb([(0.28, s * 0.66, 2.11), (0.19, s * 0.9, 2.14)], 0.072, RUBBER)
        k.limb([(0.42, s * 0.52, 2.09), (0.42, s * 0.82, 2.1)], 0.02, BLACK)
    k.box((0.5, 0, 2.08), (0.22, 0.3, 0.14), BLACK, bevel=0.04)
    # Calcomanías de colores
    for s in (-1, 1):
        for x, z, w, h, m in ((0.72, 1.42, 0.44, 0.13, BLUE), (0.72, 1.22, 0.40, 0.16, YELLOW),
                              (0.62, 0.98, 0.32, 0.22, BLUE), (1.22, 1.36, 0.26, 0.10, WHITE)):
            y = s * (0.685 if x < 0.7 else 0.73 if x < 1 else 0.80)
            k.box((x, y, z), (w, 0.05, h), WHITE, bevel=0.01)
            k.box((x, y + s * 0.012, z), (w - 0.06, 0.05, h - 0.045), m, bevel=0.008)
    # Parabrisas, luz trasera, resortes, pernos, costuras y letreros
    k.loft([(0.62, 1.86, 0.40, 0.03), (0.78, 2.02, 0.32, 0.025), (0.86, 2.12, 0.18, 0.02)], VISOR2)
    k.box((-2.16, 0, 1.12), (0.08, 0.3, 0.13), mat("m_stop", (255, 40, 30), 0.0, 0.3, 2.0), bevel=0.02)
    for s in (-1, 1):
        coil = []
        for i in range(61):
            t, a = i / 60, i * math.pi / 5
            coil.append(Vector((1.45 + 0.11 * math.cos(a), s * 1.02 + 0.11 * math.sin(a), 0.42 + 0.26 * t)))
        k.limb(coil, 0.022, YELLOW, seg=6)
        for x, z in ((0.45, 1.45), (0.45, 0.95), (1.35, 1.55), (1.95, 1.3)):
            k.ball((x, s * (0.62 if x < 1 else 0.74 if x < 1.5 else 0.66), z), 0.035, CHROME, sub=1)
        for i in range(8):
            x = -1.05 + i * 0.13
            k.limb([(x, s * 0.30, 1.37), (x + 0.02, s * 0.24, 1.43)], 0.012, STEEL, seg=6)
        k.limb([(0.2, s * 0.42, 1.55), (0.9, s * 0.62, 1.66), (1.7, s * 0.56, 1.45), (2.3, s * 0.3, 1.14)], 0.02, CHROME)
        k.box((-1.62, s * 0.37, 1.22), (0.44, 0.03, 0.07), BLACK, bevel=0.01)
        label(k, "ARTICO 7", (1.05, s * 0.86, 1.16), 0.17, s, WHITE)
        label(k, "TURBO", (0.62, s * 0.74, 0.80), 0.15, s, YELLOW)
    k.build(outline=0.016)
    return k


def label(k, text, pos, size, side, m):
    """Letrero en relieve pegado al costado."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = text, size, "CENTER", "CENTER", 0.02
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    rot = Matrix.Rotation(math.pi / 2, 4, "X")
    if side > 0:
        rot = Matrix.Rotation(math.pi, 4, "Z") @ rot
    me.transform(Matrix.Translation(pos) @ rot)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    k.add(bm, m)


# --------------------------------------------------------------------- pilotos
HIP = Vector((-0.72, 0, 1.55))


def rider(name, jacket, trim, pants, boot, glove, size=1.0, belly=1.0):
    """Cuerpo sentado sobre la moto, con las manos en el manubrio."""
    k = Kit(name)
    chest = HIP + Vector((0.3, 0, 0.66))
    k.ball(HIP, 0.33 * size, pants, (1.05, 1.1 * belly, 0.85))
    k.limb([HIP + Vector((0, 0, 0.1)), chest], 0.33 * size * belly, jacket, seg=20)
    k.ball(chest, 0.38 * size, jacket, (0.95, 1.12, 1.0))
    k.limb([chest + Vector((0.3, -0.0, -0.45)), chest + Vector((0.36, 0, 0.2))], 0.035, trim)
    for s in (-1, 1):
        shoulder = chest + Vector((0.02, s * 0.36 * size, 0.1))
        elbow = Vector((-0.05, s * 0.72 * size, 1.9))
        hand = Vector((0.23, s * 0.8, 2.13))
        k.limb([shoulder, elbow], 0.15 * size, jacket)
        k.limb([elbow, hand - Vector((0.1, 0, 0.02))], 0.125 * size, jacket)
        k.cone(elbow.lerp(hand, 0.45), elbow.lerp(hand, 0.62), 0.14 * size, 0.14 * size, trim)
        k.ball(hand, 0.135 * size, glove)
        knee = Vector((-0.02, s * 0.62, 1.34))
        foot = Vector((0.2, s * 0.68, 0.72))
        k.limb([HIP + Vector((0, s * 0.2, 0)), knee], 0.18 * size, pants)
        k.limb([knee, foot], 0.14 * size, pants)
        k.ball(knee + Vector((0.12, 0, 0.04)), 0.11 * size, STEEL, (0.7, 1, 1.1))
        k.ball(foot + Vector((0.1, 0, -0.03)), 0.19 * size, boot, (1.55, 1, 0.85))
        k.cone(foot + Vector((0, 0, 0.0)), foot + Vector((-0.02, 0, 0.2)), 0.17 * size, 0.16 * size, boot)
    # Capucha, mochila, cinturon, bolsillos, franjas, dedos y suelas
    k.ball(chest + Vector((-0.3, 0, 0.2)), 0.24 * size, jacket, (0.9, 1.3, 0.85))
    k.box(chest + Vector((-0.46 * size, 0, -0.14)), (0.26, 0.46 * size, 0.5), BLACK, bevel=0.11)
    k.box(chest + Vector((-0.6 * size, 0, -0.2)), (0.08, 0.3, 0.2), trim, bevel=0.04)
    k.cone(HIP + Vector((0.03, 0, 0.14)), HIP + Vector((0.07, 0, 0.24)), 0.355 * size * belly, 0.355 * size * belly, BLACK, seg=24)
    k.box(HIP + Vector((0.4 * size * belly, 0, 0.19)), (0.06, 0.13, 0.1), CHROME, bevel=0.02)
    for s in (-1, 1):
        k.limb([chest + Vector((0.3 * size, s * 0.2, 0.3)), chest + Vector((0.34 * size, s * 0.3, 0.0)),
                chest + Vector((0.2 * size, s * 0.34, -0.3))], 0.045, BLACK)
        k.box(chest + Vector((0.34 * size, s * 0.2, -0.3)), (0.08, 0.17, 0.035), trim, bevel=0.012)
        k.box((-0.3, s * 0.72, 1.4), (0.24, 0.1, 0.2), BLACK, bevel=0.04, pitch=0.3)
        k.cone((-0.04, s * 0.63, 1.2), (0.02, s * 0.645, 1.08), 0.155 * size, 0.155 * size, trim)
        hand = Vector((0.23, s * 0.8, 2.13))
        for i in range(3):
            y = hand.y + (i - 1) * 0.07
            k.limb([Vector((hand.x, y, hand.z + 0.07)), Vector((hand.x + 0.13, y, hand.z + 0.03)),
                    Vector((hand.x + 0.13, y, hand.z - 0.09))], 0.035, glove, seg=8)
        foot = Vector((0.2, s * 0.68, 0.72))
        k.box(foot + Vector((0.12, 0, -0.17)), (0.54, 0.34 * size, 0.09), BLACK, bevel=0.035)
        for dz in (0.05, 0.15):
            k.cone(foot + Vector((0, 0, dz)), foot + Vector((-0.004, 0, dz + 0.05)), 0.19 * size, 0.19 * size, BLACK)
    head = HIP + Vector((0.42, 0, 1.36))
    return k, chest, head


def eyes(k, head, r, iris, x=0.0, spread=0.13, z=0.04, big=1.0):
    for s in (-1, 1):
        p = head + Vector((r * 0.87 + x, s * spread, z))
        k.ball(p, 0.08 * big, WHITE, (0.6, 1, 1), sub=2)
        k.ball(p + Vector((0.045 * big, 0, 0)), 0.048 * big, iris, (0.6, 1, 1), sub=2)
        k.ball(p + Vector((0.075 * big, 0, 0)), 0.022 * big, BLACK, (0.6, 1, 1), sub=2)


def goggles(k, head, r, frame, lens, lift=0.62):
    """Antiparras subidas sobre la frente."""
    z = r * lift
    x = math.sqrt(max(r * r - z * z, 0))
    k.limb([head + Vector((x * math.cos(t) * 1.04, x * math.sin(t) * 1.04, z)) for t in
            [i * math.pi / 8 for i in range(-8, 9)]], 0.045, BLACK)
    for s in (-1, 1):
        p = head + Vector((x * 1.04, s * 0.16, z + 0.02))
        k.ball(p, 0.16, frame, (0.6, 1.1, 0.8), sub=2)
        k.ball(p + Vector((0.055, 0, 0)), 0.12, lens, (0.55, 1.1, 0.75), sub=2)


def fox():
    k, chest, head = rider("Zorro", ORANGE, NAVY, NAVY, ORANGE, NAVY)
    r = 0.43
    k.ball(head, r, WHITE, (0.95, 1.05, 0.95))
    k.cone(head + Vector((0.26, 0, -0.08)), head + Vector((0.66, 0, -0.14)), 0.24, 0.06, WHITE)
    k.ball(head + Vector((0.67, 0, -0.13)), 0.075, BLACK, sub=2)
    eyes(k, head, r, CYAN, spread=0.15, big=1.1)
    for s in (-1, 1):
        k.cone(head + Vector((0.05, s * 0.3, -0.1)), head + Vector((0.0, s * 0.62, -0.2)), 0.16, 0.0, WHITE)
        tip = head + Vector((-0.08, s * 0.4, 0.82))
        base = head + Vector((-0.04, s * 0.24, 0.3))
        k.cone(base, tip, 0.2, 0.0, WHITE)
        k.cone(base + Vector((0.09, 0, 0.05)), base.lerp(tip, 0.82) + Vector((0.07, 0, 0)), 0.11, 0.0, STEEL)
    k.ball(head + Vector((-0.04, 0, 0.17)), 0.41, ORANGE, (1.0, 1.06, 0.72))
    goggles(k, head, 0.46, BLUE, VISOR, 0.55)
    k.ball(chest + Vector((0.02, 0, 0.3)), 0.27, BLUE, (1, 1, 0.6))
    k.ball(chest + Vector((-0.28, 0, 0.18)), 0.26, ORANGE, (0.8, 1.2, 0.8))
    for s in (-1, 1):
        k.ball(chest + Vector((-0.02, s * 0.32, 0.22)), 0.2, NAVY, (1.2, 1, 0.6))
    for p, rad in (((-1.15, 0, 1.62), 0.17), ((-1.42, 0, 1.78), 0.26), ((-1.66, 0, 2.02), 0.31),
                   ((-1.84, 0, 2.3), 0.25), ((-1.9, 0, 2.54), 0.14)):
        k.ball(p, rad, WHITE, jitter=0.07)
    return k


def boy():
    k, chest, head = rider("Chico", NAVY, TEAL, BLACK, NAVY, BLACK)
    r = 0.39
    k.ball(head, r, SKIN, (0.95, 1.0, 1.05))
    k.ball(head + Vector((0.37, 0, -0.04)), 0.06, SKIN, sub=2)
    k.limb([head + Vector((0.33, -0.1, -0.17)), head + Vector((0.365, 0, -0.2)), head + Vector((0.33, 0.1, -0.17))], 0.028, WHITE)
    eyes(k, head, r, BLUE, x=-0.02)
    for s in (-1, 1):
        k.limb([head + Vector((0.36, s * 0.06, 0.15)), head + Vector((0.34, s * 0.21, 0.18))], 0.028, HAIR)
        k.ball(head + Vector((-0.02, s * 0.39, -0.02)), 0.09, SKIN, sub=2)
    k.ball(head + Vector((-0.09, 0, 0.1)), 0.41, HAIR, (1, 1.04, 0.95))
    for x, y, z, tx, tz, m in ((0.1, 0, 0.36, 0.35, 0.72, WHITE), (-0.06, 0.14, 0.38, 0.0, 0.8, WHITE),
                               (-0.06, -0.14, 0.38, 0.05, 0.78, WHITE), (-0.22, 0, 0.36, -0.32, 0.7, WHITE),
                               (-0.3, 0.2, 0.22, -0.55, 0.4, HAIR), (-0.3, -0.2, 0.22, -0.55, 0.4, HAIR)):
        k.cone(head + Vector((x, y, z - 0.08)), head + Vector((tx, y * 1.3, tz)), 0.15, 0.0, m)
    goggles(k, head, 0.43, TEAL, VISOR2, 0.55)
    k.ball(chest + Vector((0.04, 0, 0.32)), 0.27, STEEL, (1, 1, 0.6))
    for s in (-1, 1):
        k.box(chest + Vector((0.31, s * 0.22, 0.02)), (0.1, 0.2, 0.13), TEAL, bevel=0.03)
        k.box(chest + Vector((0.34, s * 0.22, 0.13)), (0.08, 0.2, 0.05), LIME, bevel=0.015)
    k.box(chest + Vector((-0.45, 0, -0.1)), (0.26, 0.5, 0.55), OLIVE, bevel=0.1)
    return k


def yeti():
    k, chest, head = rider("Yeti", WHITE, BROWN, WHITE, YSKIN, BROWN, size=1.22, belly=1.05)
    r = 0.47
    for p, rad in ((chest + Vector((-0.08, 0, 0.0)), 0.46), (HIP + Vector((0.05, 0, 0.12)), 0.4)):
        k.ball(p, rad, WHITE, (0.95, 1.15, 1), jitter=0.06)
    k.ball(head, r, WHITE, (0.95, 1.05, 1.0), jitter=0.05)
    k.ball(head + Vector((0.2, 0, -0.04)), 0.34, YSKIN, (0.9, 1.0, 0.95))
    k.ball(head + Vector((0.5, 0, -0.08)), 0.12, PURPLE, (0.8, 1.3, 0.8), sub=2)
    eyes(k, head, r, BLUE, x=0.02, spread=0.13, z=0.06, big=0.9)
    for s in (-1, 1):
        k.limb([head + Vector((0.46, s * 0.04, 0.16)), head + Vector((0.43, s * 0.26, 0.25))], 0.06, WHITE)
        k.cone(head + Vector((0.47, s * 0.12, -0.26)), head + Vector((0.53, s * 0.14, -0.14)), 0.045, 0.0, WHITE)
        k.ball(head + Vector((-0.02, s * 0.46, 0.02)), 0.13, YSKIN, (0.7, 0.8, 1), sub=2)
        k.ball(chest + Vector((0.3, s * 0.27, -0.08)), 0.22, OLIVE, (0.65, 0.85, 1.6))
        k.ball(chest + Vector((0.06, s * 0.34, 0.3)), 0.21, WHITE, (1, 1, 0.6), jitter=0.1)
    k.limb([head + Vector((0.45, -0.14, -0.22)), head + Vector((0.49, 0, -0.25)), head + Vector((0.45, 0.14, -0.22))], 0.035, NAVY)
    k.ball(head + Vector((0.27, 0, -0.42)), 0.24, WHITE, (0.9, 1.3, 0.9), jitter=0.12)
    k.ball(head + Vector((-0.07, 0, 0.19)), 0.46, BROWN, (1, 1.06, 0.72))
    goggles(k, head, 0.5, STEEL, GLASS, 0.58)
    k.ball(head + Vector((-0.12, 0, 0.58)), 0.14, WHITE, jitter=0.18)
    k.cone(HIP + Vector((0.02, 0, 0.06)), HIP + Vector((0.08, 0, 0.2)), 0.45, 0.45, BROWN, seg=24)
    k.box(HIP + Vector((0.52, 0, 0.13)), (0.08, 0.2, 0.15), STEEL, bevel=0.03)
    k.limb([chest + Vector((0.45, -0.25, 0.0)), chest + Vector((0.45, 0.25, 0.0))], 0.04, BROWN)
    return k


def penguin():
    k = Kit("Pinguino")
    c = Vector((-0.6, 0, 1.92))
    k.ball(c, 0.6, NAVY, (0.95, 1.05, 1.1))
    k.ball(c + Vector((0.16, 0, -0.1)), 0.5, WHITE, (0.95, 0.95, 1.05))
    k.ball(c + Vector((0.02, 0, 0.05)), 0.62, RED, (0.97, 1.04, 0.66))
    k.limb([c + Vector((0.62, 0, -0.25)), c + Vector((0.6, 0, 0.38))], 0.025, CHROME)
    for i in range(3):
        a = i * math.pi / 3
        d = Vector((0, math.cos(a), math.sin(a))) * 0.13
        k.limb([c + Vector((0.56, 0.27, 0.12)) - d, c + Vector((0.56, 0.27, 0.12)) + d], 0.022, WHITE)
    head = c + Vector((0.14, 0, 0.82))
    r = 0.46
    k.ball(head, r, NAVY, (0.95, 1.08, 0.98))
    k.ball(head + Vector((0.12, 0, -0.13)), 0.37, WHITE, (0.95, 1.05, 0.85))
    k.ball(head + Vector((0.24, 0, 0.07)), 0.27, BLACK, (0.85, 1.35, 0.75))
    for s in (-1, 1):
        k.ball(head + Vector((0.46, s * 0.14, 0.09)), 0.07, CYAN, (0.45, 1, 1.25), sub=2)
        k.ball(head + Vector((-0.02, s * 0.49, 0.02)), 0.15, CHROME, (1, 0.6, 1), sub=2)
        k.ball(head + Vector((-0.02, s * 0.57, 0.02)), 0.07, CYAN, (1, 0.5, 1), sub=2)
    k.cone(head + Vector((0.42, 0, -0.1)), head + Vector((0.72, 0, -0.17)), 0.15, 0.02, ORANGE)
    goggles(k, head, 0.48, BROWN, GLASS, 0.68)
    for s in (-1, 1):
        shoulder = c + Vector((0.08, s * 0.55, 0.18))
        elbow = Vector((-0.12, s * 0.82, 1.92))
        hand = Vector((0.23, s * 0.8, 2.13))
        k.limb([shoulder, elbow, hand], 0.14, RED)
        k.cone(elbow.lerp(hand, 0.62), elbow.lerp(hand, 0.82), 0.15, 0.15, BLACK)
        k.ball(hand, 0.14, NAVY)
        knee = Vector((-0.08, s * 0.55, 1.28))
        foot = Vector((0.18, s * 0.68, 0.72))
        k.limb([c + Vector((0, s * 0.28, -0.42)), knee, foot], 0.13, NAVY)
        k.ball(foot + Vector((0.14, 0, -0.04)), 0.2, ORANGE, (1.6, 1.1, 0.5))
        k.cone(foot + Vector((0, 0, 0.02)), foot + Vector((-0.02, 0, 0.18)), 0.16, 0.15, CHROME)
    # Cohete en la espalda
    b = c + Vector((-0.66, 0, -0.05))
    k.cone(b + Vector((0, 0, -0.3)), b + Vector((-0.08, 0, 0.4)), 0.22, 0.22, CHROME, seg=20)
    k.cone(b + Vector((-0.08, 0, 0.4)), b + Vector((-0.15, 0, 0.84)), 0.22, 0.0, RED, seg=20)
    for s in (-1, 1):
        k.box(b + Vector((-0.02, s * 0.27, -0.2)), (0.18, 0.14, 0.34), RED, bevel=0.04)
    k.ball(b + Vector((-0.19, 0, 0.14)), 0.07, CYAN, sub=2)
    k.cone(b + Vector((0, 0, -0.3)), b + Vector((0.02, 0, -0.42)), 0.14, 0.18, STEEL)
    k.cone(b + Vector((0.02, 0, -0.42)), b + Vector((0.08, 0, -0.85)), 0.14, 0.0, LIGHT)
    return k


def bear():
    k, chest, head = rider("Osa", PURPLE, WHITE, NAVY, PURPLE, WHITE, size=1.08)
    r = 0.44
    k.ball(head, r, CINNAMON, (0.95, 1.05, 0.95))
    k.ball(head + Vector((0.34, 0, -0.13)), 0.2, SKIN, (1, 1.15, 0.85))
    k.ball(head + Vector((0.53, 0, -0.09)), 0.07, BLACK, sub=2)
    eyes(k, head, r, HAIR, spread=0.15, big=0.95)
    for s in (-1, 1):
        k.ball(head + Vector((-0.04, s * 0.33, 0.34)), 0.16, CINNAMON, (0.7, 1, 1))
        k.ball(head + Vector((0.05, s * 0.33, 0.34)), 0.09, PINK, (0.6, 1, 1), sub=2)
        k.ball(head + Vector((-0.04, s * 0.46, 0.0)), 0.16, PURPLE, (1, 0.65, 1))
    k.limb([head + Vector((-0.04, -0.44, 0.1)), head + Vector((-0.04, -0.25, 0.4)), head + Vector((-0.04, 0, 0.47)),
            head + Vector((-0.04, 0.25, 0.4)), head + Vector((-0.04, 0.44, 0.1))], 0.04, WHITE)
    k.ball(chest + Vector((0.03, 0, 0.3)), 0.32, WHITE, (1, 1.05, 0.5), jitter=0.05)
    return k


def bunny():
    k, chest, head = rider("Coneja", GOLD, WHITE, NAVY, GOLD, WHITE, size=0.95)
    r = 0.4
    k.ball(head, r, FUR_BLUE, (0.95, 1.05, 0.98))
    k.ball(head + Vector((0.32, 0, -0.13)), 0.16, WHITE, (1, 1.25, 0.85))
    k.ball(head + Vector((0.48, 0, -0.08)), 0.05, PINK, sub=2)
    eyes(k, head, r, PURPLE, spread=0.14, big=1.15)
    for s in (-1, 1):
        base = head + Vector((-0.08, s * 0.16, 0.3))
        tip = head + Vector((-0.3, s * 0.3, 1.08))
        k.limb([base, base.lerp(tip, 0.55), tip], 0.11, FUR_BLUE)
        k.limb([base.lerp(tip, 0.2) + Vector((0.09, 0, 0)), base.lerp(tip, 0.85) + Vector((0.09, 0, 0))], 0.045, PINK)
    goggles(k, head, 0.43, GOLD, GLASS, 0.6)
    k.ball(chest + Vector((0.03, 0, 0.3)), 0.28, WHITE, (1, 1.05, 0.55), jitter=0.05)
    star = chest + Vector((0.37, 0.2, 0.02))
    for i in range(5):
        a = i * 2 * math.pi / 5
        k.cone(star, star + Vector((0.02, math.sin(a) * 0.15, math.cos(a) * 0.15)), 0.045, 0.0, WHITE)
    k.ball((-1.12, 0, 1.62), 0.2, WHITE, jitter=0.12)
    return k


# id de piloto (el mismo que usan el backend y la app) -> constructor
PILOTS = {"nico": boy, "luna": fox, "bruno": yeti, "teo": penguin, "mila": bear, "sofi": bunny}


def build_all():
    old = bpy.data.collections.get("CarroTrineo")
    if old:  # se conserva el diseño anterior, solo se oculta
        layer = bpy.context.view_layer.layer_collection.children.get("CarroTrineo")
        if layer:
            layer.exclude = True
    moto = snowmobile()
    moto.export("moto.glb")
    for pid, make in PILOTS.items():
        k = make()
        jacket = {"nico": NAVY, "luna": ORANGE, "bruno": WHITE, "teo": NAVY, "mila": PURPLE, "sofi": GOLD}[pid]
        fur = {"nico": SKIN, "luna": WHITE, "bruno": YSKIN, "teo": WHITE, "mila": CINNAMON, "sofi": FUR_BLUE}[pid]
        k.build(soft={jacket.name, fur.name}, outline=0.014)
        k.export(f"{pid}.glb")
    for name in ("Zorro", "Chico", "Yeti", "Pinguino", "Osa", "Coneja"):
        for o in bpy.data.collections[name].objects:
            o.hide_set(name != "Zorro")
            o.hide_render = name != "Zorro"


if __name__ != "entorno":
    build_all()
if __name__ != "entorno":
    print(sorted((f, os.path.getsize(os.path.join(OUT, f))) for f in os.listdir(OUT)))
