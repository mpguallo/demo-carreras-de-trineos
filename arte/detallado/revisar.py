"""Foto de cada piloto sobre la moto, con su color de carrocería."""
import math

import bpy
from mathutils import Vector

COLORES = {"nico": (30, 185, 195), "luna": (240, 125, 25), "teo": (200, 30, 35), "mila": (130, 70, 185),
           "bruno": (107, 127, 58), "sofi": (229, 173, 34)}


def mostrar(nombres):
    for c in bpy.context.view_layer.layer_collection.children:
        c.exclude = c.name not in nombres


def pintar(rgb):
    n = next(n for n in bpy.data.materials["dt_rojo"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*[((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb], 1)


def fotos(salida, pilotos, direccion=(1.0, -0.72, 0.22), ancho=700, alto=800, objetivo=(0.25, 0, 1.75), distancia=10.5,
          transparente=False, con_moto=True, lente=68):
    sc = bpy.context.scene
    temp = []

    def nuevo(nombre, datos):
        o = bpy.data.objects.new(nombre, datos)
        sc.collection.objects.link(o)
        temp.append(o)
        return o

    cam = nuevo("_cam", bpy.data.cameras.new("_cam"))
    cam.data.lens = lente
    meta = Vector(objetivo)
    cam.location = meta + Vector(direccion).normalized() * distancia
    cam.rotation_euler = (meta - cam.location).to_track_quat("-Z", "Y").to_euler()
    for nombre, energia, giro in (("_s1", 2.6, (55, 10, 60)), ("_s2", 0.9, (65, 0, -20))):
        luz = nuevo(nombre, bpy.data.lights.new(nombre, "SUN"))
        luz.data.energy = energia
        luz.rotation_euler = [math.radians(a) for a in giro]
    mundo = bpy.data.worlds.new("_m")
    mundo.use_nodes = True
    f = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    f.inputs["Color"].default_value, f.inputs["Strength"].default_value = (0.55, 0.65, 0.8, 1), 0.8
    antes = (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath,
             sc.render.film_transparent, sc.view_settings.view_transform)
    sc.camera, sc.world, sc.render.film_transparent = cam, mundo, transparente
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.view_settings.view_transform = "Standard"
    for pid in pilotos:
        mostrar((["DT_Moto"] if con_moto else []) + ["DT_" + pid])
        pintar(COLORES[pid])
        sc.render.filepath = f"{salida}/{pid}.png"
        bpy.ops.render.render(write_still=True)
    pintar((186, 14, 24))
    (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath,
     sc.render.film_transparent, sc.view_settings.view_transform) = antes
    for o in temp:
        bpy.data.objects.remove(o)
    bpy.data.worlds.remove(mundo)
