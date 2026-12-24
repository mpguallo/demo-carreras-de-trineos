"""Aligera los modelos para el juego y los exporta a GLB.

Une las piezas por nodo y material (menos llamadas de dibujo) y reduce
triángulos. Los modelos originales de Blender no se tocan.
"""
import os

import bmesh
import bpy

SALIDA = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23\mobile\assets\models"


def exportar(nombre_coleccion, archivo, proporcion):
    grupos = {}
    for o in bpy.data.collections[nombre_coleccion].objects:
        if o.type == "MESH" and o.data.polygons:
            nodo = "Carroceria" if o["nodo"] == "Carroceria" else o.data.materials[0].name
            if nodo == "Carroceria":
                # Los esquís se separan para poder pintarlos de otro color en el garaje.
                z = max(v.co.z for v in o.data.vertices)
                y = sum(v.co.y for v in o.data.vertices) / len(o.data.vertices)
                if z < 0.85 and abs(y) > 0.8:
                    nodo = "Esquis"
            grupos.setdefault(nodo, []).append(o)

    temporal = bpy.data.collections.new("_exportar")
    bpy.context.scene.collection.children.link(temporal)
    nuevos, triangulos = [], 0
    for nodo, objetos in grupos.items():
        bm = bmesh.new()
        for o in objetos:
            bm.from_mesh(o.data)
        for f in bm.faces:
            f.material_index = 0
        me = bpy.data.meshes.new(nodo)
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        me.materials.append(objetos[0].data.materials[0])
        o = bpy.data.objects.new(nodo, me)
        o.name = nodo
        temporal.objects.link(o)
        if len(me.polygons) > 300:
            reducir = o.modifiers.new("d", "DECIMATE")
            reducir.ratio = proporcion
        nuevos.append(o)

    bpy.ops.object.select_all(action="DESELECT")
    for o in nuevos:
        o.select_set(True)
    bpy.context.view_layer.objects.active = nuevos[0]
    ruta = os.path.join(SALIDA, archivo)
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False)
    grafo = bpy.context.evaluated_depsgraph_get()
    for o in nuevos:
        me = o.evaluated_get(grafo).to_mesh()
        me.calc_loop_triangles()
        triangulos += len(me.loop_triangles)
    for o in nuevos:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    bpy.data.collections.remove(temporal)
    return triangulos, os.path.getsize(ruta) // 1024
