"""Herramientas de modelado detallado: materiales, superficies suaves y calcomanías.

Convención: frente +X, arriba +Z, lado visible en la referencia -Y.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

COL = "DT_Moto"

PALETA = {  # nombre: (sRGB, metal, rugosidad, brillo, barniz)
    "rojo": ((186, 14, 24), 0.25, 0.22, 0, 1.0),
    "negro": ((24, 25, 30), 0.0, 0.42, 0, 0.3),
    "cuero": ((32, 33, 38), 0.0, 0.55, 0, 0),
    "goma": ((40, 42, 48), 0.0, 0.8, 0, 0),
    "cromo": ((228, 232, 240), 1.0, 0.12, 0, 0),
    "aluminio": ((172, 178, 188), 0.9, 0.34, 0, 0),
    "acero_osc": ((88, 92, 102), 0.8, 0.45, 0, 0),
    "amarillo": ((240, 186, 20), 0.1, 0.32, 0, 0.6),
    "blanco": ((246, 247, 250), 0.0, 0.45, 0, 0),
    "azul": ((28, 92, 186), 0.0, 0.4, 0, 0),
    "naranja": ((230, 92, 24), 0.0, 0.4, 0, 0),
    "verde_azul": ((24, 140, 160), 0.0, 0.4, 0, 0),
    "luz": ((238, 248, 255), 0.0, 0.1, 7.0, 0),
    "piloto_rojo": ((255, 40, 30), 0.0, 0.2, 1.2, 0),
    "nieve": ((242, 247, 255), 0.0, 0.7, 0, 0),
}


def material(nombre):
    m = bpy.data.materials.get("dt_" + nombre)
    if m:
        return m
    rgb, metal, rug, brillo, barniz = PALETA[nombre]
    lineal = [((c / 255 + 0.055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in rgb]
    m = bpy.data.materials.new("dt_" + nombre)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    valores = {"Base Color": (*lineal, 1), "Metallic": metal, "Roughness": rug, "Coat Weight": barniz}
    if brillo:
        valores.update({"Emission Color": (*lineal, 1), "Emission Strength": brillo})
    for clave, valor in valores.items():
        n.inputs[clave].default_value = valor
    m.diffuse_color = (*lineal, 1)
    return m


def coleccion():
    col = bpy.data.collections.get(COL)
    if not col:
        col = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(col)
    return col


def limpiar():
    for o in list(coleccion().objects):
        bpy.data.objects.remove(o)


def objeto(nombre, bm, color, nodo=None, suave=True, subdividir=0, bisel=0.0, angulo=45):
    """Convierte un bmesh en objeto y aplica bisel o subdivisión."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material(color))
    o = bpy.data.objects.new(nombre, me)
    o["nodo"] = nodo or color
    coleccion().objects.link(o)
    if bisel:
        m = o.modifiers.new("bisel", "BEVEL")
        m.width, m.segments, m.limit_method = bisel, 3, "ANGLE"
    if subdividir:
        m = o.modifiers.new("sub", "SUBSURF")
        m.levels = m.render_levels = subdividir
    if bisel or subdividir:
        dg = bpy.context.evaluated_depsgraph_get()
        nueva = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        o.data = nueva
        bpy.data.meshes.remove(me)
    if suave:
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(angulo))
    return o


def suavizar(puntos, pasos=8):
    """Curva Catmull-Rom que pasa por los puntos."""
    p = [Vector(puntos[0])] + [Vector(v) for v in puntos] + [Vector(puntos[-1])]
    salida = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(pasos):
            t = k / pasos
            salida.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    salida.append(p[-2])
    return salida


def coser(bm, anillos, tapas=True):
    n = len(anillos[0])
    for a, b in zip(anillos, anillos[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if tapas:
        bm.faces.new(anillos[0][::-1])
        bm.faces.new(anillos[-1])


def tubo(nombre, puntos, radio, color, nodo=None, lados=12, curvo=True, pasos=8):
    pts = suavizar(puntos, pasos) if curvo else [Vector(p) for p in puntos]
    bm, anillos, lateral = bmesh.new(), [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if lateral is None:
            lateral = d.orthogonal().normalized()
        else:
            lateral = (lateral - d * lateral.dot(d)).normalized()
        arriba = d.cross(lateral)
        r = radio(i / (len(pts) - 1)) if callable(radio) else radio
        anillos.append([bm.verts.new(p + (lateral * math.cos(a) + arriba * math.sin(a)) * r)
                        for a in (2 * math.pi * k / lados for k in range(lados))])
    coser(bm, anillos)
    return objeto(nombre, bm, color, nodo)


def cilindro(nombre, a, b, r, color, nodo=None, lados=28, bisel=0.012, r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    bmesh.ops.rotate(bm, verts=bm.verts, matrix=d.to_track_quat("Z", "Y").to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=(a + b) / 2)
    return objeto(nombre, bm, color, nodo, bisel=bisel)


def toro(nombre, centro, radio, grosor, color, nodo=None):
    """Aro en un plano X-Z (rueda)."""
    pts = [Vector(centro) + Vector((math.cos(a) * radio, 0, math.sin(a) * radio))
           for a in (2 * math.pi * i / 40 for i in range(41))]
    return tubo(nombre, pts, grosor, color, nodo, lados=8, curvo=False)


def caja(nombre, centro, tam, color, nodo=None, bisel=0.04, giro=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, verts=bm.verts, vec=tam)
    for angulo, eje in zip(giro, "XYZ"):
        if angulo:
            bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(angulo, 3, eje))
    bmesh.ops.translate(bm, verts=bm.verts, vec=centro)
    return objeto(nombre, bm, color, nodo, bisel=bisel)


def perfil(nombre, puntos_xz, y0, y1, color, nodo=None, bisel=0.02):
    """Silueta lateral extruida."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in puntos_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in puntos_xz]
    coser(bm, [a, b])
    return objeto(nombre, bm, color, nodo, bisel=bisel, angulo=40)


def arbol(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])


def pegar(nombre, malla_plana, superficie, centro, direccion, color, separacion, nodo=None):
    """Proyecta una figura plana (en u,v) sobre una superficie curva.

    `direccion` apunta desde fuera hacia la superficie.
    """
    d = Vector(direccion).normalized()
    u = d.cross(Vector((0, 0, 1))).normalized()
    if u.length < 0.5:
        u = Vector((0, 1, 0))
    v = u.cross(d).normalized()
    for vert in malla_plana.verts:
        origen = Vector(centro) + u * vert.co.x + v * vert.co.y - d * 2.0
        punto, normal, _, _ = superficie.ray_cast(origen, d)
        if punto is None:
            punto, normal, _, _ = superficie.find_nearest(origen + d * 2.0)
        vert.co = punto - d * separacion
    o = objeto(nombre, malla_plana, color, nodo)
    # Las caras deben mirar hacia afuera.
    if o.data.polygons and sum((p.normal for p in o.data.polygons), Vector()).dot(d) > 0:
        o.data.flip_normals()
    return o


def placa(ancho, alto, redondeo=0.25, cortes=10):
    """Rectángulo redondeado subdividido, listo para `pegar`."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=cortes * 2, y_segments=cortes, size=0.5)
    r = min(ancho, alto) * redondeo
    for v in bm.verts:
        x, y = v.co.x * ancho, v.co.y * alto
        dx, dy = max(abs(x) - (ancho / 2 - r), 0), max(abs(y) - (alto / 2 - r), 0)
        largo = math.hypot(dx, dy)
        if largo > r:
            x = math.copysign(ancho / 2 - r + dx * r / largo, x)
            y = math.copysign(alto / 2 - r + dy * r / largo, y)
        v.co = Vector((x, y, 0))
    return bm


def texto(cadena, tam):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = cadena, tam, "CENTER", "CENTER"
    cu.offset = tam * 0.018  # negrita
    o = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
    return bm
