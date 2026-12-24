"""Herramientas low-poly: paleta, formas básicas y armado de modelos.

Convención: frente +X, arriba +Z. Todo con sombreado plano.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

PALETA = {  # nombre: (color sRGB, metal, rugosidad, brillo)
    "carroceria": ((205, 36, 40), 0.1, 0.38, 0),
    "negro": ((34, 35, 42), 0.0, 0.6, 0),
    "goma": ((55, 57, 66), 0.0, 0.85, 0),
    "cromo": ((205, 212, 224), 0.85, 0.3, 0),
    "acero": ((122, 130, 145), 0.6, 0.45, 0),
    "amarillo": ((247, 190, 36), 0.0, 0.45, 0),
    "blanco": ((244, 247, 252), 0.0, 0.75, 0),
    "nieve_sombra": ((200, 214, 235), 0.0, 0.8, 0),
    "azul": ((44, 118, 205), 0.0, 0.5, 0),
    "cian": ((60, 205, 235), 0.0, 0.3, 0.7),
    "marino": ((40, 52, 80), 0.0, 0.7, 0),
    "marino_claro": ((62, 78, 112), 0.0, 0.7, 0),
    "naranja": ((242, 127, 27), 0.0, 0.6, 0),
    "naranja_osc": ((196, 92, 20), 0.0, 0.65, 0),
    "visor": ((255, 180, 45), 0.6, 0.18, 0),
    "parabrisas": ((120, 190, 235), 0.4, 0.15, 0),
    "luz": ((240, 250, 255), 0.0, 0.3, 3.0),
    "rojo_luz": ((255, 60, 45), 0.0, 0.3, 1.5),
}


def material(nombre):
    existente = bpy.data.materials.get("lp_" + nombre)
    if existente:
        return existente
    rgb, metal, rugosidad, brillo = PALETA[nombre]
    lineal = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in rgb]
    m = bpy.data.materials.new("lp_" + nombre)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*lineal, 1)
    n.inputs["Metallic"].default_value = metal
    n.inputs["Roughness"].default_value = rugosidad
    if brillo:
        n.inputs["Emission Color"].default_value = (*lineal, 1)
        n.inputs["Emission Strength"].default_value = brillo
    m.diffuse_color = (*lineal, 1)
    return m


class Modelo:
    """Junta las piezas por nodo y color; crea un objeto por cada combinación."""

    def __init__(self, nombre):
        self.nombre = nombre
        self.partes = {}

    def agregar(self, bm, color, nodo=None):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.partes.setdefault((nodo or color, color), bmesh.new()).from_mesh(me)
        bpy.data.meshes.remove(me)

    # ---- formas -----------------------------------------------------------
    def tubo(self, puntos, radios, color, lados=6, nodo=None, giro=0.0):
        """Volumen continuo que sigue los puntos. Cada radio es r o (ancho, alto).

        Es la pieza principal de brazos, piernas, torso y cola: se estrecha
        y ensancha sin las bolas sueltas en las articulaciones.
        """
        pts = [Vector(p) for p in puntos]
        bm = bmesh.new()
        anillos, lateral = [], None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if lateral is None:
                base = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
                lateral = (base - d * base.dot(d)).normalized()
            else:
                lateral = (lateral - d * lateral.dot(d)).normalized()
            arriba = d.cross(lateral)
            r = radios[i]
            rx, ry = r if isinstance(r, tuple) else (r, r)
            anillos.append([bm.verts.new(p + lateral * (rx * math.cos(a)) + arriba * (ry * math.sin(a)))
                            for a in (giro + 2 * math.pi * k / lados for k in range(lados))])
        self._coser(bm, anillos)
        self.agregar(bm, color, nodo)

    def secciones(self, cortes, color, nodo=None):
        """Casco facetado a lo largo de X.

        Cada corte es (x, [(y, z), ...]) con la mitad derecha del contorno,
        de abajo hacia arriba; la mitad izquierda se refleja.
        """
        bm = bmesh.new()
        anillos = []
        for x, medio in cortes:
            contorno = medio + [(-y, z) for y, z in reversed(medio)]
            anillos.append([bm.verts.new((x, y, z)) for y, z in contorno])
        self._coser(bm, anillos)
        self.agregar(bm, color, nodo)

    def perfil(self, puntos_xz, y0, y1, color, nodo=None):
        """Silueta lateral (x, z) extruida entre y0 e y1."""
        bm = bmesh.new()
        a = [bm.verts.new((x, y0, z)) for x, z in puntos_xz]
        b = [bm.verts.new((x, y1, z)) for x, z in puntos_xz]
        self._coser(bm, [a, b])
        self.agregar(bm, color, nodo)

    def caja(self, centro, tam, color, nodo=None, giro=(0, 0, 0), punta=1.0):
        """Caja; `punta` < 1 estrecha la cara delantera."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            f = punta if v.co.x > 0 else 1.0
            v.co = Vector((v.co.x * tam[0], v.co.y * tam[1] * f, v.co.z * tam[2] * f))
        for angulo, eje in zip(giro, "XYZ"):
            if angulo:
                bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(angulo, 3, eje))
        bmesh.ops.translate(bm, verts=bm.verts, vec=centro)
        self.agregar(bm, color, nodo)

    def gema(self, centro, radios, color, nodo=None, detalle=1):
        """Icosfera de pocas caras, escalada."""
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=detalle, radius=1)
        bmesh.ops.scale(bm, verts=bm.verts, vec=radios)
        bmesh.ops.translate(bm, verts=bm.verts, vec=centro)
        self.agregar(bm, color, nodo)

    def disco(self, a, b, r, color, lados=8, nodo=None, r2=None):
        a, b = Vector(a), Vector(b)
        d = b - a
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r,
                              radius2=r if r2 is None else r2, depth=d.length)
        bmesh.ops.rotate(bm, verts=bm.verts, matrix=d.to_track_quat("Z", "Y").to_matrix())
        bmesh.ops.translate(bm, verts=bm.verts, vec=(a + b) / 2)
        self.agregar(bm, color, nodo)

    @staticmethod
    def _coser(bm, anillos):
        n = len(anillos[0])
        for a, b in zip(anillos, anillos[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(anillos[0][::-1])
        bm.faces.new(anillos[-1])

    # ---- salida -----------------------------------------------------------
    def construir(self):
        col = bpy.data.collections.get(self.nombre)
        if col:
            for o in list(col.objects):
                bpy.data.objects.remove(o)
        else:
            col = bpy.data.collections.new(self.nombre)
            bpy.context.scene.collection.children.link(col)
        triangulos = 0
        for (nodo, color), bm in self.partes.items():
            me = bpy.data.meshes.new(nodo)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(material(color))
            me.calc_loop_triangles()
            triangulos += len(me.loop_triangles)
            o = bpy.data.objects.new(f"{self.nombre}.{nodo}", me)
            o["nodo"] = nodo
            col.objects.link(o)
        return triangulos
