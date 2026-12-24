"""Construye un piloto en su propia colección. Uso desde Blender: armar_piloto("luna")."""
import importlib
import sys

import bpy

RAIZ = r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23"
sys.path.insert(0, RAIZ + r"\arte\detallado")
sys.dont_write_bytecode = True
import base

# id de piloto -> módulo en personajes/
PILOTOS = {"luna": "zorro", "nico": "chico", "bruno": "yeti", "teo": "pinguino", "mila": "osa", "sofi": "coneja"}


def armar_piloto(pid):
    from personajes import cuerpo
    importlib.reload(cuerpo)
    modulo = importlib.import_module("personajes." + PILOTOS[pid])
    importlib.reload(modulo)
    base.COL = "DT_" + pid
    col = base.coleccion()
    capa = bpy.context.view_layer.layer_collection.children[col.name]
    capa.exclude = False
    base.limpiar()
    modulo.construir()
    base.COL = "DT_Moto"
    return col
