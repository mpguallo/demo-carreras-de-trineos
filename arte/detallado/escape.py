"""Silenciador cromado con aletas y sus tubos."""
import base


def construir():
    for s in (-1, 1):
        y, z = s * 0.63, 1.00
        base.cilindro("Silenciador", (-1.86, y, z), (-0.98, y, z), 0.235, "cromo", lados=36, bisel=0.05)
        base.cilindro("Tapa", (-1.94, y, z), (-1.86, y, z), 0.19, "aluminio", lados=32, bisel=0.03)
        base.cilindro("Boca", (-1.99, y, z), (-1.93, y, z), 0.09, "negro")
        for x in (-1.72, -1.10):
            base.cilindro("Abrazadera", (x, y, z), (x + 0.07, y, z), 0.248, "aluminio", lados=36)
        base.cilindro("Nucleo", (-0.98, y, z), (-0.40, y, z), 0.11, "negro")
        for i in range(8):
            x = -0.96 + i * 0.07
            base.cilindro("Aleta", (x, y, z), (x + 0.028, y, z), 0.248 - i * 0.004, "cromo", lados=36, bisel=0.01)
        base.cilindro("Cuello", (-0.40, y, z), (-0.22, y, z), 0.12, "cromo", bisel=0.02)
        base.tubo("Colector", [(-0.24, y, z), (-0.06, y, z - 0.10), (0.10, s * 0.58, 0.74), (0.45, s * 0.50, 0.70)], 0.075, "cromo")
        base.tubo("TuboFino", [(-1.55, s * 0.55, 0.78), (-0.65, s * 0.66, 0.74), (-0.05, s * 0.68, 0.76),
                               (0.30, s * 0.66, 1.00)], 0.033, "cromo")
        base.tubo("Soporte", [(-1.45, y, z + 0.20), (-1.45, s * 0.42, 1.14)], 0.03, "aluminio", curvo=False)
