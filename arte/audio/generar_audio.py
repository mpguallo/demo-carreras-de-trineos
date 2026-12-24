"""Sintetiza la música y los efectos del juego (composición propia, sin muestras)."""
import math
import os
import random
import struct
import wave

HZ = 22050
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mobile", "assets", "audio")


def nota(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def pista(segundos):
    return [0.0] * int(segundos * HZ)


def tono(buf, inicio, dur, frec, vol, forma="seno", ataque=0.005, caida=3.0, barrido=0.0, vueltas=False):
    """Suma una nota. `vueltas` hace que la cola continúe al principio (bucles)."""
    fase, base = 0.0, int(inicio * HZ)
    total = int(dur * HZ)
    for i in range(total):
        t = i / HZ
        f = frec + barrido * t / dur
        fase += f / HZ
        x = fase % 1.0
        if forma == "seno":
            s = math.sin(2 * math.pi * x)
        elif forma == "campana":
            s = math.sin(2 * math.pi * x) + 0.45 * math.sin(2 * math.pi * x * 2.76) * math.exp(-t * 9) + 0.25 * math.sin(4 * math.pi * x)
        elif forma == "cuadrada":
            s = (0.6 if x < 0.4 else -0.6) + 0.2 * math.sin(2 * math.pi * x)
        elif forma == "triangulo":
            s = 4 * abs(x - 0.5) - 1
        else:
            s = 2 * x - 1
        env = min(1.0, t / ataque) * math.exp(-t * caida) * min(1.0, (dur - t) / 0.02)
        j = base + i
        if j >= len(buf):
            if not vueltas:
                break
            j %= len(buf)
        buf[j] += s * env * vol


def ruido(buf, inicio, dur, vol, caida=20.0, suavidad=0.0, semilla=1, vueltas=False):
    rnd, previo = random.Random(semilla), 0.0
    base = int(inicio * HZ)
    for i in range(int(dur * HZ)):
        previo = previo * suavidad + rnd.uniform(-1, 1) * (1 - suavidad)
        t = i / HZ
        j = base + i
        if j >= len(buf):
            if not vueltas:
                break
            j %= len(buf)
        buf[j] += previo * math.exp(-t * caida) * vol * min(1.0, (dur - t) / 0.02)


def guardar(nombre, buf, pico=0.85):
    mayor = max(1e-9, max(abs(v) for v in buf))
    k = min(1.0, pico / mayor) * 32767
    with wave.open(os.path.join(SALIDA, nombre + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(HZ)
        w.writeframes(b"".join(struct.pack("<h", int(v * k)) for v in buf))


def cancion(nombre, bpm, acordes, melodia, carrera):
    """Bucle de compases de 4/4: bajo, acordes, campanas y percusión."""
    paso = 60 / bpm / 2  # corcheas
    buf = pista(len(acordes) * 8 * paso)
    for c, (raiz, tipo) in enumerate(acordes):
        t0 = c * 8 * paso
        tercera = 3 if tipo == "m" else 4
        for k in range(8):
            t = t0 + k * paso
            bajo = raiz - 24 + (7 if k in (2, 6) else 12 if k == 7 and carrera else 0)
            if carrera or k % 2 == 0:
                tono(buf, t, paso * 0.95, nota(bajo), 0.34, "triangulo", caida=4, vueltas=True)
            if k % 2 == 1:
                for n in (raiz, raiz + tercera, raiz + 7):
                    tono(buf, t, paso * 0.8, nota(n), 0.055, "cuadrada", caida=9, vueltas=True)
            # Cascabeles
            ruido(buf, t, 0.09, 0.09 if k % 2 else 0.05, 38, 0.0, c * 8 + k, True)
            if carrera and k % 4 == 0:
                tono(buf, t, 0.16, 120, 0.55, "seno", caida=18, barrido=-75, vueltas=True)
            if carrera and k % 4 == 2:
                ruido(buf, t, 0.14, 0.22, 24, 0.35, k + c, True)
        k = 0
        for midi, dur in melodia[c % len(melodia)]:
            if midi:
                tono(buf, t0 + k * paso, paso * dur * 1.6, nota(midi), 0.2, "campana", caida=3.2, vueltas=True)
                if carrera:
                    tono(buf, t0 + k * paso, paso * dur * 0.9, nota(midi - 12), 0.05, "sierra", caida=5, vueltas=True)
            k += dur
    guardar(nombre, buf)


def main():
    os.makedirs(SALIDA, exist_ok=True)
    DO, FA, SOL, LAm, REm = (60, ""), (65, ""), (67, ""), (69, "m"), (62, "m")
    melodia_menu = [
        [(76, 2), (79, 2), (84, 3), (0, 1)], [(81, 2), (79, 2), (76, 4)], [(77, 2), (81, 2), (86, 2), (84, 2)], [(83, 2), (81, 2), (79, 4)],
        [(76, 2), (79, 2), (84, 2), (88, 2)], [(86, 2), (84, 2), (81, 4)], [(77, 1), (79, 1), (81, 2), (83, 2), (86, 2)], [(84, 6), (0, 2)],
    ]
    melodia_carrera = [
        [(72, 1), (72, 1), (76, 1), (79, 1), (84, 2), (79, 2)], [(81, 1), (79, 1), (76, 1), (72, 1), (76, 2), (79, 2)],
        [(77, 1), (77, 1), (81, 1), (84, 1), (89, 2), (84, 2)], [(83, 1), (81, 1), (79, 1), (77, 1), (74, 2), (79, 2)],
        [(84, 2), (83, 1), (84, 1), (88, 2), (84, 2)], [(81, 1), (84, 1), (88, 1), (84, 1), (81, 4)],
        [(86, 1), (84, 1), (81, 1), (77, 1), (83, 1), (86, 1), (89, 1), (86, 1)], [(84, 2), (79, 2), (84, 3), (0, 1)],
    ]
    cancion("musica_menu", 112, [DO, LAm, FA, SOL, DO, FA, SOL, DO], melodia_menu, False)
    cancion("musica_carrera", 148, [DO, LAm, FA, SOL, DO, LAm, REm, DO], melodia_carrera, True)

    def efecto(nombre, dur, pasos):
        buf = pista(dur)
        pasos(buf)
        guardar(nombre, buf)

    efecto("clic", 0.09, lambda b: tono(b, 0, 0.09, 880, 0.6, "triangulo", caida=30, barrido=500))
    efecto("cuenta", 0.3, lambda b: tono(b, 0, 0.3, nota(72), 0.6, "campana", caida=7))
    efecto("salida", 0.8, lambda b: [tono(b, 0, 0.8, nota(n), 0.35, "campana", caida=3) for n in (84, 88, 91)])
    efecto("regalo", 0.5, lambda b: [tono(b, i * 0.07, 0.3, nota(n), 0.4, "campana", caida=8) for i, n in enumerate((84, 88, 91, 96))])
    efecto("turbo_listo", 0.6, lambda b: [tono(b, i * 0.1, 0.35, nota(n), 0.4, "cuadrada", caida=6) for i, n in enumerate((72, 79, 84))])
    efecto("turbo", 1.3, lambda b: (ruido(b, 0, 1.3, 0.7, 1.8, 0.86), tono(b, 0, 1.1, 110, 0.35, "sierra", 0.05, 1.6, 620)))
    efecto("salto", 0.55, lambda b: tono(b, 0, 0.55, 260, 0.6, "seno", caida=3, barrido=720))
    efecto("choque", 0.6, lambda b: (ruido(b, 0, 0.45, 0.9, 9, 0.75), tono(b, 0, 0.5, 150, 0.7, "triangulo", caida=7, barrido=-100)))
    efecto("bola", 0.7, lambda b: (ruido(b, 0, 0.7, 0.9, 5, 0.92), tono(b, 0, 0.4, 90, 0.6, "seno", caida=8, barrido=-40)))
    efecto("santa", 1.2, lambda b: [tono(b, i * 0.18, 0.7, nota(n), 0.4, "campana", caida=3.5) for i, n in enumerate((79, 84, 79, 84, 88))])
    efecto("meta", 1.8, lambda b: [tono(b, t, d, nota(n), 0.3, "campana", caida=2.2)
                                   for t, d, n in ((0, .4, 72), (.18, .4, 76), (.36, .4, 79), (.54, 1.2, 84), (.54, 1.2, 76), (.54, 1.2, 79))])
    def fuegos(b):
        rnd = random.Random(9)
        for i in range(7):
            t = i * 0.36 + rnd.uniform(0, 0.12)
            tono(b, t, 0.3, 500 + rnd.uniform(0, 300), 0.18, "seno", caida=6, barrido=900)
            ruido(b, t + 0.28, 0.6, 0.8, 7, 0.55, i)
    efecto("fuegos", 3.4, fuegos)

    def publico(b):
        rnd, previo, lento = random.Random(4), 0.0, 0.0
        for i in range(len(b)):
            t = i / HZ
            previo = previo * 0.6 + rnd.uniform(-1, 1) * 0.4
            lento = lento * 0.97 + previo * 0.03
            fuerza = min(1.0, t / 0.4) * min(1.0, (3.2 - t) / 1.2)
            b[i] = (previo - lento) * fuerza * (0.8 + 0.2 * math.sin(2 * math.pi * 5 * t))
    efecto("publico", 3.2, publico)

    # Motor: bucle de un segundo con ciclos enteros para que no chasquee.
    motor = pista(1.0)
    for i in range(len(motor)):
        t = i / HZ
        pulso = 0.6 + 0.4 * math.sin(2 * math.pi * 28 * t)
        motor[i] = pulso * sum(math.sin(2 * math.pi * 56 * h * t + h) / h for h in range(1, 9))
    guardar("motor", motor, 0.5)


if __name__ == "__main__":
    main()
