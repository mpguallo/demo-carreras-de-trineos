"""Construye cada modelo en su colección, lo exporta a GLB y hace fotos de revisión."""
import contextlib
import importlib
import io
import math
import sys

import bpy
from mathutils import Vector

ARTE = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23\arte"
for ruta in (ARTE + r"\detallado", ARTE + r"\escenario"):
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

import base  # noqa: E402

importlib.reload(base)
MODELOS = {}
for nombre in ("comun", "obstaculos", "senales", "casas", "cascadas", "fabrica", "accesorios"):
    modulo = importlib.import_module(nombre)
    modulo = importlib.reload(modulo)
    prefijo = "acc_" if nombre == "accesorios" else "esc_"
    for clave, funcion in getattr(modulo, "MODELOS", {}).items():
        MODELOS[prefijo + clave] = funcion


def mostrar(nombres):
    for capa in bpy.context.view_layer.layer_collection.children:
        capa.exclude = capa.name not in nombres


def construir(nombres):
    exp = {"__name__": "exp"}
    ruta = ARTE + r"\detallado\exportar.py"
    exec(compile(open(ruta, encoding="utf-8").read(), ruta, "exec"), exp)
    resultado = {}
    for nombre in nombres:
        base.COL = "ESC_" + nombre
        base.coleccion()
        mostrar([base.COL])
        base.limpiar()
        with contextlib.redirect_stdout(io.StringIO()):
            MODELOS[nombre]()
            resultado[nombre] = exp["exportar"](base.COL, nombre + ".glb", 1.0)
    base.COL = "DT_Moto"
    return resultado


def foto(nombre, ruta, direccion=(-1.0, -0.75, 0.5), ancho=600, alto=450):
    sc = bpy.context.scene
    mostrar(["ESC_" + nombre])
    pts = [o.matrix_world @ v.co for o in bpy.data.collections["ESC_" + nombre].objects for v in o.data.vertices]
    bajo = Vector([min(p[i] for p in pts) for i in range(3)])
    alto_p = Vector([max(p[i] for p in pts) for i in range(3)])
    centro, radio = (bajo + alto_p) / 2, (alto_p - bajo).length / 2
    temp = []

    def nuevo(n, datos):
        o = bpy.data.objects.new(n, datos)
        sc.collection.objects.link(o)
        temp.append(o)
        return o

    cam = nuevo("_cam", bpy.data.cameras.new("_cam"))
    cam.data.lens = 65
    cam.location = centro + Vector(direccion).normalized() * radio * 3.6
    cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    for n, energia, giro in (("_s1", 2.6, (50, -20, -50)), ("_s2", 0.8, (60, 20, 40))):
        luz = nuevo(n, bpy.data.lights.new(n, "SUN"))
        luz.data.energy = energia
        luz.rotation_euler = [math.radians(a) for a in giro]
    mundo = bpy.data.worlds.new("_m")
    mundo.use_nodes = True
    f = next(n for n in mundo.node_tree.nodes if n.type == "BACKGROUND")
    f.inputs["Color"].default_value, f.inputs["Strength"].default_value = (0.55, 0.65, 0.8, 1), 0.75
    antes = (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.view_settings.view_transform)
    sc.camera, sc.world = cam, mundo
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = ancho, alto, ruta
    sc.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)
    (sc.camera, sc.world, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.view_settings.view_transform) = antes
    for o in temp:
        bpy.data.objects.remove(o)
    bpy.data.worlds.remove(mundo)
