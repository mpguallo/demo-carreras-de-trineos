"""Ilustración de la portada: los seis pilotos corriendo hacia la cámara.

Necesita las colecciones DT_* (moto y pilotos) y ESC_* (escenario) ya construidas.
Todo lo que crea queda en la colección PORTADA.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

SALIDA = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23\mobile\assets\images\portada.png"
COLORES = {"nico": (30, 185, 195), "luna": (240, 125, 25), "teo": (200, 30, 35), "mila": (130, 70, 185),
           "bruno": (107, 127, 58), "sofi": (229, 173, 34)}


def lineal(rgb):
    return (*[((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb], 1)


def mate(nombre, rgb, rugosidad=0.9, brillo=0.0):
    m = bpy.data.materials.get(nombre) or bpy.data.materials.new(nombre)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = lineal(rgb)
    n.inputs["Roughness"].default_value = rugosidad
    n.inputs["Emission Color"].default_value = lineal(rgb)
    n.inputs["Emission Strength"].default_value = brillo
    return m


def construir():
    col = bpy.data.collections.get("PORTADA") or bpy.data.collections.new("PORTADA")
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o)

    def copiar(coleccion, matriz, cambio=None):
        for o in bpy.data.collections[coleccion].objects:
            if o.type != "MESH":
                continue
            n = o.copy()
            if cambio and o.data.materials and o.data.materials[0].name == "dt_rojo" and o["nodo"] == "Carroceria":
                n.data = o.data.copy()
                n.data.materials[0] = cambio
            n.matrix_world = matriz @ o.matrix_world
            col.objects.link(n)

    def poner(x, y, z=0.0, giro=0.0, escala=1.0, ladeo=0.0):
        return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(giro, 4, "Z") @ Matrix.Rotation(ladeo, 4, "X")
                @ Matrix.Scale(escala, 4))

    # Seis en formación: dos delante, los demás escalonados.
    formacion = {"nico": (6.5, -2.4, 0.0, -0.06), "luna": (5.0, 2.9, 0.0, 0.07), "teo": (1.2, -6.8, 0.9, -0.12),
                 "bruno": (0.0, 7.4, 0.0, 0.13), "mila": (-4.5, -2.6, 0.0, -0.04), "sofi": (-5.5, 3.0, 1.5, 0.08)}
    for pid, (x, y, z, giro) in formacion.items():
        pintura = mate("portada_" + pid, COLORES[pid], 0.25)
        m = poner(x, y, z, giro, 1.0, giro * 0.8)
        copiar("DT_Moto", m, pintura)
        copiar("DT_" + pid, m)

    def malla(nombre, verts, caras, material):
        me = bpy.data.meshes.new(nombre)
        me.from_pydata(verts, [], caras)
        me.materials.append(material)
        o = bpy.data.objects.new(nombre, me)
        col.objects.link(o)
        return o

    nieve = mate("portada_nieve", (232, 242, 255), 0.8)
    malla("suelo", [(-400, -300, -0.02), (60, -300, -0.02), (60, 300, -0.02), (-400, 300, -0.02)], [(0, 1, 2, 3)], nieve)
    huella = mate("portada_huella", (168, 194, 222), 0.8)
    for pid, (x, y, z, giro) in formacion.items():
        for d in (-1.0, 1.0):
            largo = 40
            a, b = Vector((x - 1, y + d, 0.01)), Vector((x - largo, y + d - math.tan(giro) * largo, 0.01))
            malla("huella", [a + Vector((0, -0.2, 0)), a + Vector((0, 0.2, 0)), b + Vector((0, 0.2, 0)), b + Vector((0, -0.2, 0))],
                  [(0, 1, 2, 3)], huella)

    copiar("ESC_esc_santa", poner(-42, 0, 0, 0, 1.15))
    copiar("ESC_esc_chocolate", poner(-66, -40, 0, 0.35, 1.2))
    copiar("ESC_esc_cascada_hielo", poner(-52, 33, 0, math.pi / 2 - 0.4, 1.7))
    rnd = random.Random(8)
    for i in range(70):
        lado = -1 if i % 2 else 1
        x, y = rnd.uniform(-95, -2), lado * rnd.uniform(17, 62)
        if x > -20:
            y = lado * rnd.uniform(15, 30)
        copiar("ESC_esc_arbol", poner(x, y, 0, rnd.uniform(0, 6.3), rnd.uniform(0.8, 1.7)))
    for x, y in ((-6, -15), (-9, 15)):
        copiar("ESC_esc_farol", poner(x, y, 0, 0 if y < 0 else math.pi, 1.5))

    roca = mate("portada_monte", (96, 108, 156), 1.0)
    for i in range(11):
        y = -190 + i * 38 + rnd.uniform(-8, 8)
        x, r, h = -175 + rnd.uniform(-20, 15), rnd.uniform(28, 46), rnd.uniform(30, 58)
        for material, desde in ((roca, 0.0), (nieve, 0.62)):
            n = 9
            base_ = [(x + math.cos(2 * math.pi * k / n) * r * (1 - desde) * 1.02,
                      y + math.sin(2 * math.pi * k / n) * r * (1 - desde) * 1.02, h * desde) for k in range(n)]
            malla("monte", base_ + [(x, y, h * 1.005)], [(k, (k + 1) % n, n) for k in range(n)], material)

    # Copos cayendo y polvo de nieve detrás de cada moto
    bpy.context.view_layer.update()
    copo = bpy.data.meshes.new("copo")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    bm.to_mesh(copo)
    bm.free()
    copo.materials.append(mate("portada_copo", (255, 255, 255), 0.6, 0.6))

    def grano(p, r):
        o = bpy.data.objects.new("copo", copo)
        o.location, o.scale = p, (r, r, r)
        col.objects.link(o)

    for _ in range(420):
        grano((rnd.uniform(-60, 14), rnd.uniform(-35, 35), rnd.uniform(0.5, 24)), rnd.uniform(0.04, 0.13))
    for x, y, z, giro in formacion.values():
        for _ in range(55):
            t = rnd.random()
            grano((x - 2.2 - t * 4, y + rnd.uniform(-1.3, 1.3) * (0.5 + t), rnd.uniform(0, 1.6) * (0.3 + t)), rnd.uniform(0.07, 0.28) * (1.1 - t * 0.6))


def mundo_atardecer():
    m = bpy.data.worlds.new("_cielo")
    m.use_nodes = True
    nt = m.node_tree
    fondo = next(n for n in nt.nodes if n.type == "BACKGROUND")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(coord.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rampa.inputs[0])
    nt.links.new(rampa.outputs[0], fondo.inputs["Color"])
    el = rampa.color_ramp.elements
    el[0].position, el[0].color = 0.0, lineal((255, 190, 140))
    el[1].position, el[1].color = 0.1, lineal((150, 120, 196))
    for pos, rgb in ((0.22, (58, 80, 160)), (0.6, (14, 26, 70))):
        e = el.new(pos)
        e.color = lineal(rgb)
    fondo.inputs["Strength"].default_value = 0.85
    return m


def foto(ruta=SALIDA, ancho=1600, alto=900):
    sc = bpy.context.scene
    for capa in bpy.context.view_layer.layer_collection.children:
        capa.exclude = capa.name != "PORTADA"
    temp = []

    def nuevo(n, datos):
        o = bpy.data.objects.new(n, datos)
        sc.collection.objects.link(o)
        temp.append(o)
        return o

    cam = nuevo("_cam", bpy.data.cameras.new("_cam"))
    cam.data.lens = 46
    cam.location = Vector((37, 0, 9.5))
    cam.rotation_euler = (Vector((0, 0, 5.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    for n, energia, color, giro in (("_s1", 2.6, (1.0, 0.82, 0.62), (52, 0, 62)), ("_s2", 1.1, (0.55, 0.68, 1.0), (60, 0, -60))):
        luz = nuevo(n, bpy.data.lights.new(n, "SUN"))
        luz.data.energy, luz.data.color = energia, color
        luz.rotation_euler = [math.radians(a) for a in giro]
    mundo = mundo_atardecer()
    antes = (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.view_settings.view_transform)
    sc.camera, sc.world = cam, mundo
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = ancho, alto, ruta
    sc.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)
    (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.view_settings.view_transform) = antes
    for o in temp:
        bpy.data.objects.remove(o)
    bpy.data.worlds.remove(mundo)
