"""Manubrio, asiento, caja amarilla, parrilla y chasis trasero."""
import base

C = "Carroceria"


def _manubrio():
    base.tubo("Columna", [(0.52, 0, 1.74), (0.40, 0, 2.22)], 0.07, "negro")
    for s in (-1, 1):
        base.tubo("Barra", [(0.38, 0, 2.20), (0.40, s * 0.22, 2.22), (0.34, s * 0.38, 2.36), (0.24, s * 0.56, 2.40),
                            (0.20, s * 0.72, 2.40)], 0.038, "cromo")
        base.cilindro("Puno", (0.20, s * 0.68, 2.40), (0.17, s * 1.00, 2.40), 0.062, "goma")
        for i in range(4):
            y = s * (0.73 + i * 0.065)
            base.cilindro("Estria", (0.196 - i * 0.006, y, 2.40), (0.195 - i * 0.006, y + s * 0.02, 2.40), 0.069, "negro", bisel=0)
        base.cilindro("Tope", (0.17, s * 1.00, 2.40), (0.167, s * 1.04, 2.40), 0.068, "negro")
        base.tubo("Maneta", [(0.34, s * 0.60, 2.40), (0.46, s * 0.70, 2.37), (0.40, s * 0.94, 2.34)], 0.020, "negro")
        base.caja("Control", (0.26, s * 0.63, 2.40), (0.13, 0.12, 0.13), "negro", bisel=0.035)
        base.tubo("Cable", [(0.30, s * 0.60, 2.38), (0.55, s * 0.34, 2.18), (0.62, s * 0.12, 1.86)], 0.012, "negro")
    base.cilindro("BotonRojo", (0.26, -0.63, 2.46), (0.26, -0.63, 2.51), 0.035, "rojo")
    base.caja("Tablero", (0.40, 0, 2.34), (0.20, 0.36, 0.17), "negro", bisel=0.05, giro=(0, -0.3, 0))
    base.tubo("Puente", [(0.36, -0.22, 2.22), (0.40, -0.10, 2.33), (0.40, 0.10, 2.33), (0.36, 0.22, 2.22)], 0.028, "cromo")


def _asiento():
    base.perfil("Asiento", [(-1.22, 1.22), (-1.27, 1.52), (-1.02, 1.66), (-0.62, 1.60), (-0.40, 1.46), (-0.18, 1.50),
                            (0.00, 1.68), (0.20, 1.60), (0.22, 1.20)], -0.31, 0.31, "cuero", bisel=0.11)
    for s in (-1, 1):
        base.tubo("Costura", [(-1.16, s * 0.315, 1.40), (-0.66, s * 0.318, 1.45), (-0.22, s * 0.318, 1.38),
                              (0.14, s * 0.315, 1.47)], 0.009, "acero_osc", lados=6)
    for i in range(4):
        x = -0.98 + i * 0.13
        base.tubo("Pliegue", [(x, -0.25, 1.62 - i * 0.012), (x, 0, 1.66 - i * 0.012), (x, 0.25, 1.62 - i * 0.012)], 0.014, "negro", lados=6)


def _caja_trasera():
    base.perfil("CajaAmarilla", [(-1.98, 1.22), (-1.96, 1.54), (-1.80, 1.62), (-1.28, 1.60), (-1.22, 1.22)],
                -0.40, 0.40, "amarillo", bisel=0.07)
    base.caja("Tapa", (-1.60, 0, 1.635), (0.44, 0.52, 0.05), "negro", bisel=0.02)
    for i in range(5):
        base.caja("Ranura", (-1.74 + i * 0.07, 0, 1.667), (0.025, 0.40, 0.018), "acero_osc", bisel=0.006)
    for s in (-1, 1):
        base.caja("Broche", (-1.62, s * 0.41, 1.38), (0.20, 0.035, 0.09), "negro", bisel=0.015)
        base.cilindro("PilotoAmbar", (-1.34, s * 0.40, 1.40), (-1.34, s * 0.43, 1.40), 0.04, "naranja")


def _parrilla_y_chasis():
    base.tubo("Parrilla", [(-1.72, -0.44, 1.12), (-2.12, -0.44, 1.30), (-2.24, -0.42, 1.66), (-2.24, 0.42, 1.66),
                           (-2.12, 0.44, 1.30), (-1.72, 0.44, 1.12)], 0.038, "cromo", pasos=6)
    base.perfil("Tunel", [(-1.95, 1.04), (-1.82, 1.24), (0.20, 1.24), (0.20, 0.92), (-1.55, 0.92)],
                -0.40, 0.40, "rojo", C, bisel=0.035)
    for s in (-1, 1):
        base.tubo("Larguero", [(-1.96, s * 0.43, 1.12), (-1.0, s * 0.43, 1.17), (0.15, s * 0.43, 1.15)], 0.028, "cromo")
        for i in range(6):
            x = -1.75 + i * 0.36
            base.cilindro("Remache", (x, s * 0.40, 1.04), (x, s * 0.425, 1.04), 0.028, "aluminio")
    base.perfil("Faldon", [(-2.22, 0.50), (-2.10, 0.48), (-1.90, 1.06), (-1.98, 1.14)], -0.45, 0.45, "negro", bisel=0.012)
    base.caja("LuzTrasera", (-2.03, 0, 1.08), (0.07, 0.30, 0.12), "piloto_rojo", bisel=0.03)


def construir():
    _manubrio()
    _asiento()
    _caja_trasera()
    _parrilla_y_chasis()
