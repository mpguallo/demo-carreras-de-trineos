"""Arma la moto detallada y saca una foto desde el ángulo de la referencia."""
import importlib
import math
import sys

import bpy
from mathutils import Vector

RAIZ = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23"
sys.path.insert(0, RAIZ + r"\arte\detallado")
sys.dont_write_bytecode = True
import base
import cabina
import calcomanias
import capo
import paisaje
import escape
import esquis
import oruga

for modulo in (base, capo, calcomanias, cabina, escape, oruga, esquis, paisaje):
    importlib.reload(modulo)

for c in bpy.context.view_layer.layer_collection.children:
    c.exclude = c.name != base.COL
base.coleccion()
bpy.context.view_layer.layer_collection.children[base.COL].exclude = False
base.limpiar()

casco = capo.construir()
calcomanias.construir(casco)
for parte in (cabina, escape, oruga, esquis):
    parte.construir()

tris = 0
for o in base.coleccion().objects:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print("objetos", len(base.coleccion().objects), "triangulos", tris)


def foto(archivo, direccion=(0.78, -1.0, 0.27), objetivo=(0.45, 0, 1.05), distancia=11.0, lente=66):
    """Render de estudio con suelo nevado; deja la escena como estaba."""
    sc = bpy.context.scene
    temporales = []

    def nuevo(nombre, datos):
        o = bpy.data.objects.new(nombre, datos)
        sc.collection.objects.link(o)
        temporales.append(o)
        return o

    cam = nuevo("_cam", bpy.data.cameras.new("_cam"))
    cam.data.lens = lente
    meta = Vector(objetivo)
    cam.location = meta + Vector(direccion).normalized() * distancia
    cam.rotation_euler = (meta - cam.location).to_track_quat("-Z", "Y").to_euler()
    for nombre, energia, giro, color in (("_sol", 2.1, (62, 10, 48), (1.0, 0.80, 0.55)),
                                         ("_relleno", 0.45, (60, 0, -55), (0.72, 0.82, 1.0))):
        luz = nuevo(nombre, bpy.data.lights.new(nombre, "SUN"))
        luz.data.energy, luz.data.color = energia, color
        luz.rotation_euler = [math.radians(a) for a in giro]
    me = bpy.data.meshes.new("_suelo")
    me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(paisaje._mat("p_suelo", (214, 228, 248)))
    nuevo("_suelo", me)

    mundo = bpy.data.worlds.new("_mundo")
    mundo.use_nodes = True
    fondo = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    # Cielo de atardecer: cálido en el horizonte y azul arriba
    nodos, enlaces = mundo.node_tree.nodes, mundo.node_tree.links
    coord, separar, rampa = nodos.new("ShaderNodeTexCoord"), nodos.new("ShaderNodeSeparateXYZ"), nodos.new("ShaderNodeValToRGB")
    enlaces.new(coord.outputs["Generated"], separar.inputs[0])
    enlaces.new(separar.outputs["Z"], rampa.inputs["Fac"])
    paradas = rampa.color_ramp.elements
    paradas[0].position, paradas[0].color = 0.0, (0.95, 0.66, 0.40, 1)
    paradas[1].position, paradas[1].color = 0.16, (0.50, 0.62, 0.80, 1)
    enlaces.new(rampa.outputs["Color"], fondo.inputs["Color"])
    fondo.inputs["Strength"].default_value = 0.68
    temporales += paisaje.construir(direccion)
    vista = sc.view_settings.view_transform
    sc.view_settings.view_transform = "Standard"
    antes = (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera, sc.world = cam, mundo
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.filepath = archivo
    bpy.ops.render.render(write_still=True)
    sc.view_settings.view_transform = vista
    sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = antes
    for o in temporales:
        bpy.data.objects.remove(o)
    bpy.data.worlds.remove(mundo)


foto(RAIZ + r"\docs\moto-detallada.png")
