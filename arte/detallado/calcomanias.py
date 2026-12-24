"""Calcomanías, rejillas, aberturas y nervaduras pegadas sobre el capó."""
import base

C = "Carroceria"


def _etiqueta(superficie, cadena, centro, direccion, ancho, alto, fondo, letra):
    base.pegar("Borde", base.placa(ancho + 0.035, alto + 0.03), superficie, centro, direccion, "blanco", 0.006)
    base.pegar("Fondo", base.placa(ancho, alto), superficie, centro, direccion, fondo, 0.011)
    tam = min(alto * 0.72, ancho / (len(cadena) * 0.66))
    base.pegar("Letras", base.texto(cadena, tam), superficie, centro, direccion, letra, 0.017)


def construir(capo):
    s = base.arbol(capo)
    for lado in (-1, 1):
        d = (0, -lado, -0.12)  # hacia el costado
        y = lado * 0.6
        _etiqueta(s, "IMAGINE", (0.95, y, 1.55), (-0.15, -lado, -0.55), 0.62, 0.14, "azul", "blanco")
        _etiqueta(s, "ACCIRAH", (0.72, y, 1.36), d, 0.44, 0.15, "amarillo", "negro")
        _etiqueta(s, "BOREAL", (0.33, y, 1.45), d, 0.24, 0.13, "verde_azul", "amarillo")
        _etiqueta(s, "RACING", (1.33, y, 1.32), d, 0.34, 0.11, "blanco", "rojo")
        _etiqueta(s, "POLAR 7", (0.34, y, 1.19), d, 0.34, 0.19, "verde_azul", "blanco")
        _etiqueta(s, "WARNING", (0.55, y, 1.04), d, 0.38, 0.20, "naranja", "blanco")
        _etiqueta(s, "99", (1.42, y, 1.08), d, 0.17, 0.09, "amarillo", "negro")
        # Abertura oscura por donde entra la suspensión
        base.pegar("AberturaBorde", base.placa(0.66, 0.36, 0.5), s, (1.14, y, 0.80), d, "acero_osc", 0.004)
        base.pegar("Abertura", base.placa(0.57, 0.28, 0.5), s, (1.14, y, 0.79), d, "negro", 0.009)
        # Rejillas inclinadas del morro
        for i in range(5):
            bm = base.placa(0.085, 0.34, 0.5)
            for v in bm.verts:
                v.co.x += v.co.y * 0.55
            base.pegar("Rejilla", bm, s, (1.78 + i * 0.16, y, 0.74), (-0.30, -lado, 0.10), "negro", 0.008)
        # Nervaduras del lomo
        for dy, ancho in ((0.20, 0.022), (0.40, 0.018)):
            puntos = []
            for i in range(9):
                x = 1.20 + i * 0.16
                p, n, _, _ = s.ray_cast((x, lado * dy * (1 - i * 0.035), 3.0), (0, 0, -1))
                if p:
                    puntos.append(p + n * 0.004)
            base.tubo("Nervadura", puntos, ancho, "rojo", C, lados=8, pasos=3)
    # Placa frontal y botón
    _etiqueta(s, "ARCTIC", (2.0, 0, 1.55), (-0.45, 0, -1), 0.34, 0.11, "verde_azul", "blanco")
    p, n, _, _ = s.ray_cast((2.33, 0, 3.0), (0, 0, -1))
    base.cilindro("Boton", p - n * 0.02, p + n * 0.045, 0.06, "negro")
