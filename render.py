"""Genera el vídeo vertical y su banda sonora a partir de la simulación."""
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from palanca import Modelo, energias, fuente, geometria, medir, simular

BASE = Path(__file__).resolve().parent
SALIDA = BASE / "video/palanca-solenoide-9x16.mp4"
ANCHO, ALTO, FPS = 1080, 1920, 30
CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
BLANCO, GRIS, MALLA = "#F4F0E7", "#B9B4AF", "#484249"
AZUL, ROJO = "#5795CE", "#E45C69"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


@lru_cache
def letra(tamano, mono=False, matematica=False):
    """Devuelve la fuente al tamaño dado en píxeles y en modo monoespaciado opcional."""
    if mono:
        return ImageFont.truetype(MONO, tamano)
    if matematica:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", tamano)
    archivo = subprocess.check_output(
        ["fc-match", "-f", "%{file}", "Montserrat"], text=True)
    fuente_tipografica = ImageFont.truetype(archivo, tamano)
    try:
        fuente_tipografica.set_variation_by_axes([500])
    except OSError:
        # Una instalación con fuentes estáticas ya trae el peso configurado.
        pass
    return fuente_tipografica


def rotulo(d, xy, valor, tamano, color=BLANCO, ancla="lt", mono=False):
    """Dibuja valor con tamaño en píxeles, color, ancla y familia elegida en d."""
    matematica = bool(set(valor) & set("ᵣ₁₂₃₄Φᵦₛₖᴋʟᴄ̇′₀⁻ℓ"))
    d.text(xy, valor, fill=color, font=letra(tamano, mono, matematica), anchor=ancla)


def linea(d, puntos, color=GRIS, grosor=3):
    """Dibuja en d una polilínea de puntos en píxeles con color y grosor dados."""
    d.line(puntos, fill=color, width=grosor, joint="curve")


def punteada(d, a, b, color=MALLA):
    """Dibuja en d segmentos de 10 píxeles entre a y b con el color dado."""
    origen, delta = np.array(a), np.subtract(b, a)
    longitud = np.linalg.norm(delta)
    for s in np.arange(0, longitud, 18):
        linea(d, [tuple(origen + delta * (u / longitud))
                  for u in (s, min(s + 10, longitud))], color)


def muelle(d, a, b, color=ORO, amplitud=8):
    """Dibuja un muelle de ocho vueltas entre a y b, con amplitud en píxeles."""
    origen, delta = np.array(a), np.subtract(b, a)
    normal = np.array([-delta[1], delta[0]]) / np.linalg.norm(delta)
    puntos = [a]
    for i, u in enumerate(np.linspace(0.12, 0.88, 16)):
        puntos.append(tuple(origen + u * delta + (-1)**i * amplitud * normal))
    linea(d, puntos + [b], color, 3)


def panel(d, caja, relleno="#1E1C20"):
    """Dibuja en d un panel redondeado en la caja dada, en píxeles."""
    d.rounded_rectangle(caja, radius=22, fill=relleno, outline=MALLA, width=2)


def cabecera(d, titulo, subtitulo):
    """Dibuja el nombre de marca, el título y el subtítulo en el encabezado de d."""
    d.rectangle((0, 0, ANCHO, 12), fill=VINO)
    rotulo(d, (58, 64), "REOX LAB", 29, ORO)
    rotulo(d, (58, 118), titulo, 67)
    rotulo(d, (60, 210), subtitulo, 29, GRIS)


def codigo(d, tiempo, filas):
    """Desplaza todas las filas fuente de arriba abajo durante 12 segundos de vídeo."""
    cabecera(d, "Palanca y solenoide", "Código de la simulación")
    panel(d, (38, 294, 1042, 1718))
    paso, visibles = 27, 48
    avance = np.clip((tiempo - 0.65) / 10.70, 0, 1) * (len(filas) - visibles)
    for i in range(int(avance), min(len(filas), int(avance) + visibles + 1)):
        py = 364 + (i - avance) * paso
        if 345 <= py <= 1668:
            rotulo(d, (60, py), f"{i+1:03d}", 15, GRIS, mono=True)
            texto = filas[i]
            color = ORO if texto.lstrip().startswith(('"""', "#")) else BLANCO
            rotulo(d, (108, py), texto, 17, color, mono=True)
    rotulo(d, (60, 313), "palanca.py", 21, ORO, mono=True)
    d.rectangle((58, 1765, 1022, 1771), fill=MALLA)
    d.rectangle((58, 1765, 58 + 964 * tiempo / 12, 1771), fill=ORO)
    rotulo(d, (58, 1820), "Simulado con Python", 27, GRIS)


def mecanismo(d, estado, tiempo, p):
    """Dibuja masas, palanca, muelles, imán y circuito para estado, tiempo SI y p."""
    x, x1, x2 = estado[:3]
    alturas, _, _ = geometria(estado[:3], p)
    escala = 1200
    centro = (302 + escala * x, 645)
    panel(d, (38, 278, 1042, 1100))
    rotulo(d, (64, 308), "t", 29, ORO)
    rotulo(d, (104, 304), f"{numero(tiempo, 2):>5} s", 35, mono=True)
    rotulo(d, (370, 308), "x", 29, ORO)
    rotulo(d, (412, 304), f"{100*x:+6.2f} cm".replace(".", ","), 35, mono=True)
    rotulo(d, (728, 308), "I", 29, ORO)
    rotulo(d, (762, 304), f"{1000*estado[7]:+6.1f} mA".replace(".", ","), 35, mono=True)
    linea(d, [(64, 355), (1016, 355)], MALLA, 2)
    for i, (pos, altura, signo) in enumerate(zip((x1, x2), alturas, (-1, 1)), 1):
        fila = centro[1] + signo * escala * altura * 0.69
        nudo = 302 + escala * pos, fila
        linea(d, [centro, nudo], BLANCO, 14)
        linea(d, [(86, fila), (530, fila)], MALLA, 8)
        muelle(d, (90, fila), (nudo[0] - 40, fila))
        muelle(d, (nudo[0] + 40, fila), (532, fila))
        panel(d, (nudo[0]-40, fila-27, nudo[0]+40, fila+27), VINO)
        rotulo(d, nudo, f"m{'₁₂'[i-1]}", 24, BLANCO, "mm")
        rotulo(d, (142, fila-39), f"k{'₁₃'[i-1]}", 21, GRIS)
        rotulo(d, (457, fila-39), f"k{'₂₄'[i-1]}", 21, GRIS)
        muelle(d, (532, fila), (532, fila + signo*64))
        linea(d, [(515, fila+signo*64), (549, fila+signo*64)], GRIS, 4)
        rotulo(d, (552, fila+signo*46), f"K{'₁₂'[i-1]}", 21, GRIS)
        rotulo(d, (68, fila+19), "mᵣ", 19, GRIS)
        rotulo(d, ((centro[0]+nudo[0])/2+12, (fila+645)/2),
               f"ℓ{'₁₂'[i-1]}", 20, BLANCO)
    punta = 686 + escala * (x - p.xc)
    linea(d, [(centro[0], 645), (punta-94, 645)], GRIS, 8)
    panel(d, (centro[0]-33, 615, centro[0]+33, 675), VINO)
    rotulo(d, centro, "M", 27, BLANCO, "mm")
    d.rectangle((686, 599, 869, 691), fill="#29242B", outline=MALLA, width=3)
    d.rectangle((punta-97, 624, punta-48, 666), fill=AZUL)
    d.rectangle((punta-48, 624, punta, 666), fill=ROJO)
    for px in range(692, 864, 18):
        d.arc((px-8, 589, px+15, 702), 82, 277, fill=ORO, width=4)
    rotulo(d, (782, 546), "L", 29, ORO, "mt")
    rotulo(d, (punta-95, 580), "Φ", 28, BLANCO)
    punteada(d, (centro[0], 680), (centro[0], 728))
    punteada(d, (centro[0], 728), (475, 728))
    contacto = x > p.xb
    muelle(d, (475, 728), (550, 728), ROJO if contacto else GRIS, 6)
    rotulo(d, (474, 750), "kᵦ", 23, ROJO if contacto else GRIS)
    linea(d, [(697, 701), (614, 701), (614, 906)], GRIS)
    linea(d, [(860, 701), (963, 701), (963, 796)], GRIS)
    muelle(d, (963, 796), (963, 884), GRIS, 9)
    rotulo(d, (988, 823), "R", 23)
    linea(d, [(963, 884), (963, 1000), (823, 1000)], GRIS)
    linea(d, [(807, 1000), (614, 1000), (614, 960)], GRIS)
    for cx in (807, 823):
        linea(d, [(cx, 978), (cx, 1022)], BLANCO, 4)
    rotulo(d, (816, 1030), "C", 24, BLANCO, "mt")
    d.ellipse((587, 906, 641, 960), outline=BLANCO, width=3)
    linea(d, [(595, 941), (605, 941), (605, 924),
              (621, 924), (621, 941), (632, 941)], ORO, 2)
    rotulo(d, (651, 914), f"Vₛ {fuente(tiempo, p):+.0f} V", 24, ORO)


def indicadores(d, tiempos, posiciones, estado, p):
    """Dibuja x(t) hasta la muestra actual y seis barras en escala común de mJ."""
    panel(d, (38, 1120, 1042, 1455))
    rotulo(d, (64, 1150), "Posición x(t)  ·  cm", 30)
    def pixel_y(metros):
        """Convierte metros a la coordenada vertical del gráfico, en píxeles."""
        return 1314 - 1180 * metros

    for nivel, etiqueta in [(p.xb, "xᵦ"), (0, "0"), (-0.08, "−8")]:
        y = pixel_y(nivel)
        punteada(d, (146, y), (1000, y), ORO if nivel == p.xb else MALLA)
        rotulo(d, (82, y), etiqueta, 22, ORO if nivel == p.xb else GRIS, "lm")
    if len(tiempos) > 1:
        puntos = list(zip(146 + tiempos * (854 / 15), pixel_y(posiciones)))
        linea(d, puntos, AZUL, 4)
        px, py = puntos[-1]
        d.ellipse((px-5, py-5, px+5, py+5), fill=BLANCO)
    for s in (0, 5, 10, 15):
        rotulo(d, (146+s*854/15, 1423), f"{s} s", 18, GRIS, "mt")
    panel(d, (38, 1475, 1042, 1740))
    rotulo(d, (64, 1504), "Energía  ·  mJ", 30)
    for j, (nombre, valor) in enumerate(zip(
            ("K", "Uₖ", "Uᴋ", "Uʟ", "Uᴄ", "E"), energias(estado, p) * 1000)):
        y = 1552 + j*28
        rotulo(d, (74, y), nombre, 22, BLANCO)
        d.rectangle((147, y+3, 851, y+20), fill=MALLA)
        d.rectangle((147, y+3, 147 + 704 * valor / 120, y+20),
                    fill=ORO if j == 5 else AZUL)
        rotulo(d, (1014, y), f"{numero(valor, 1):>5}", 22, BLANCO, "rt", True)
    for mj in (0, 60, 120):
        rotulo(d, (147 + mj * 704 / 120, 1718), str(mj), 16, GRIS, "mt")
    rotulo(d, (58, 1770), "L İ + R I + q/C + Φ′(x) ẋ = Vₛ(t)", 29)
    rotulo(d, (58, 1810), "Φ(x) = ½ Φ₀ [1 + tanh((x + d − x_c)/w)]", 28)
    rotulo(d, (58, 1870), "Simulado con Python", 22, ORO)


def numero(valor, decimales):
    """Formatea valor con los decimales solicitados y coma decimal."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def veredicto(d, mediciones):
    """Dibuja la tarjeta con picos, tiempos, energía final y residuo integral."""
    (x, tx), (I, ti), E, residuo = mediciones
    cabecera(d, "Resultados", "Trayectoria simulada  ·  15 s")
    datos = [
        ("Máximo de |x|", f"{numero(x*100, 3)} cm", f"t = {numero(tx, 3)} s"),
        ("Máximo de |I|", f"{numero(I*1000, 2)} mA", f"t = {numero(ti, 3)} s"),
        ("Energía final", f"{numero(E*1000, 3)} mJ", "t = 15,000 s"),
        ("Residuo máximo del balance", f"{numero(residuo*1e12, 2)} × 10⁻¹² J",
         "E(t) − E(0) − trabajo neto"),
    ]
    for i, (nombre, valor, detalle) in enumerate(datos):
        y = 335 + 333*i
        panel(d, (58, y, 1022, y+280))
        rotulo(d, (105, y+34), nombre, 35, ORO)
        rotulo(d, (102, y+99), valor, 66)
        rotulo(d, (105, y+204), detalle, 31, GRIS)
    rotulo(d, (58, 1808), "Simulado con Python", 30, GRIS)


def suscripcion(d):
    """Dibuja la onda dorada por coordenadas y la invitación final en d."""
    d.ellipse((322, 470, 758, 906), fill=VINO)
    u = np.linspace(-1, 1, 240)
    onda = [(540 + 178*z, 688 - 96*np.sin(2*np.pi*z)*(1-0.64*z*z)) for z in u]
    linea(d, onda, ORO, 15)
    rotulo(d, (540, 1018), "Ciencia y tecnología", 69, BLANCO, "mt")
    rotulo(d, (540, 1106), "sin humo", 69, BLANCO, "mt")
    rotulo(d, (540, 1325), "@reoxlab", 49, ORO, "mt")
    rotulo(d, (540, 1430), "Suscríbete", 33, GRIS, "mt")


def musica(ruta):
    """Escribe en ruta 45 s de audio estéreo a 48 kHz mediante osciladores senoidales."""
    tasa = 48000
    t = np.arange(45*tasa) / tasa
    audio = np.zeros((len(t), 2))
    acorde = ((110, 164.81, 220), (130.81, 164.81, 196),
              (98, 146.83, 196), (110, 146.83, 220))
    for n in range(80):
        inicio = n * 0.56
        i, j = int(inicio*tasa), min(len(t), int((inicio+1.2)*tasa))
        s = t[i:j] - inicio
        notas = acorde[(n//8) % len(acorde)]
        f = notas[n % 3] * (2 if n % 4 else 1)
        pulso = (np.sin(2*np.pi*f*s) + 0.24*np.sin(4*np.pi*f*s))
        pulso *= 0.13 * np.sin(np.pi*np.clip(s/0.08, 0, 1)/2) * np.exp(-4*s)
        audio[i:j] += pulso[:, None] * np.array([0.75, 1] if n % 2 else [1, 0.75])
    audio *= (np.minimum(1, t/0.7) * np.clip((45-t)/2, 0, 1))[:, None]
    with wave.open(str(ruta), "wb") as wav:
        wav.setparams((2, 2, tasa, 0, "NONE", "not compressed"))
        wav.writeframes((32767 * audio).astype("<i2").tobytes())


def renderizar():
    """Calcula la trayectoria y escribe la película en SALIDA mediante FFmpeg."""
    p = Modelo()
    tramos = simular(p=p)
    mediciones = medir(tramos, p)
    filas = (BASE / "palanca.py").read_text().splitlines()
    tiempos = np.linspace(0, 15, 25*FPS)
    finales = [tramo.t[-1] for tramo in tramos]
    estados = np.column_stack([tramos[np.searchsorted(finales, t)].sol(t)
                               for t in tiempos])
    SALIDA.parent.mkdir(exist_ok=True)
    with TemporaryDirectory() as carpeta:
        audio = Path(carpeta) / "musica.wav"
        musica(audio)
        argumentos = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
            "-r", str(FPS), "-i", "-", "-i", str(audio), "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-threads", "4",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(SALIDA),
        ]
        with subprocess.Popen(argumentos, stdin=subprocess.PIPE) as ffmpeg:
            for i in range(45*FPS):
                imagen = Image.new("RGB", (ANCHO, ALTO), CARBON)
                d = ImageDraw.Draw(imagen)
                if i < 12*FPS:
                    codigo(d, i/FPS, filas)
                elif i < 37*FPS:
                    j = i - 12*FPS
                    cabecera(d, "Palanca y solenoide", "Oscilador mecánico acoplado a un circuito RLC")
                    mecanismo(d, estados[:, j], tiempos[j], p)
                    indicadores(d, tiempos[:j+1], estados[0, :j+1], estados[:, j], p)
                elif i < 42*FPS:
                    veredicto(d, mediciones)
                else:
                    suscripcion(d)
                ffmpeg.stdin.write(imagen.tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait():
                raise RuntimeError("FFmpeg no pudo codificar el vídeo.")


if __name__ == "__main__":
    renderizar()
