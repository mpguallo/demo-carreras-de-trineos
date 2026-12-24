"""Arma la moto y el zorro low-poly en Blender para revisarlos. No exporta."""
import importlib
import sys

import bpy

sys.path.insert(0, r"c:\Users\mapau\Documents\SeptimoCiclo\Arquitectura\Taller23\arte\lowpoly")
sys.dont_write_bytecode = True
import comun
import moto_carroceria
import moto_detalles
import moto_tren
import zorro

for modulo in (comun, moto_carroceria, moto_tren, moto_detalles, zorro):
    importlib.reload(modulo)  # para ver los cambios sin reiniciar Blender

# Se ocultan (sin borrar) los modelos anteriores
for coleccion in bpy.context.view_layer.layer_collection.children:
    coleccion.exclude = not coleccion.name.startswith("LP_")

moto = comun.Modelo("LP_Moto")
for parte in (moto_carroceria, moto_tren, moto_detalles):
    parte.construir(moto)
piloto = comun.Modelo("LP_Zorro")
zorro.construir(piloto)
print("triangulos moto:", moto.construir(), "| zorro:", piloto.construir())
