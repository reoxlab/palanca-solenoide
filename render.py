"""Genera el vídeo vertical v1.1.0 (esqueleto maestro §2.3) y su audio CC0."""
import argparse
from functools import lru_cache
import io
from itertools import groupby
import keyword
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import tokenize
from types import SimpleNamespace
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from palanca import Modelo, energias, flujo, fuente, geometria, medir, simular

BASE = Path(__file__).resolve().parent
SALIDA = BASE / "video/palanca-solenoide-v110-9x16.mp4"
RUTAS_LOGO = (
    BASE / "assets/logo-v2.png",
    Path("/home/rixuko/logo-v2.png"),
)

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45
CARBON, VINO, ORO = "#131315", "#80001E", "#CCA757"
CARBON_RGB, VINO_RGB, ORO_RGB = (19, 19, 21), (128, 0, 30), (204, 167, 87)
BLANCO, GRIS, MALLA = "#F4F0E7", "#B9B4AF", "#484249"
AZUL, ROJO, NARANJA = "#5795CE", "#E45C69", "#E89C4A"

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_NEGRITA = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
DEJAVU_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FALTA_MONTSERRAT = set("ᵣΦᵦₛₖᴋʟᴄ⁻")

# Fronteras temporales de las 7 fases del esqueleto maestro (45,0 s exactos).
T_GANCHO = 3.0
T_REFERENCIA = 10.0
T_CAMBIO = 20.0
T_NUCLEO = 24.0
T_CONTRASTE = 36.0
T_VEREDICTO = 42.0

# Líneas reales de palanca.py (<= 45 caracteres cada una) para el núcleo técnico.
NUMEROS_NUCLEO = (34, 36, 70, 71)


def numero(valor, decimales):
    """Formatea un número real con coma decimal española.

    Parámetros:
        valor: cantidad numérica a formatear.
        decimales: número fijo de cifras tras la coma decimal.

    Devuelve:
        Cadena formateada con coma decimal en lugar de punto.

    Supuestos y casos límite:
        Asume valores finitos; si ``decimales`` es 0 omite la parte fraccionaria.
    """
    return f"{valor:.{decimales}f}".replace(".", ",")


@lru_cache(maxsize=1)
def _ruta_montserrat():
    """Localiza el archivo tipográfico Montserrat mediante Fontconfig.

    Parámetros:
        Ninguno.

    Devuelve:
        Ruta absoluta al archivo ``.ttf`` de Montserrat.

    Supuestos y casos límite:
        Lanza ``RuntimeError`` si Fontconfig no encuentra la familia Montserrat.
    """
    ruta = subprocess.check_output(
        ["fc-match", "-f", "%{file}", "Montserrat"], text=True
    ).strip()
    if "montserrat" not in Path(ruta).name.lower():
        raise RuntimeError(f"Se esperaba Montserrat y se encontró {ruta}")
    return ruta


@lru_cache(maxsize=64)
def letra(tamano, mono=False, matematica=False, peso=500):
    """Carga y cachea una fuente PIL al tamaño y estilo solicitados.

    Parámetros:
        tamano: tamaño en píxeles.
        mono: si es True, usa DejaVu Sans Mono (Regular o Bold si ``peso >= 700``).
        matematica: si es True, usa DejaVu Sans para glifos Unicode ausentes.
        peso: peso tipográfico para Montserrat variable (500 medio, 700 negrita).

    Devuelve:
        Objeto ``PIL.ImageFont.FreeTypeFont`` listo para dibujar.

    Supuestos y casos límite:
        Si la fuente instalada es estática y no soporta ejes variables, ignora
        ``OSError`` al fijar el eje de peso.
    """
    if mono:
        ruta = MONO_NEGRITA if peso >= 700 else MONO
        return ImageFont.truetype(ruta, tamano)
    if matematica:
        return ImageFont.truetype(DEJAVU_SANS, tamano)
    fuente_tipografica = ImageFont.truetype(_ruta_montserrat(), tamano)
    try:
        fuente_tipografica.set_variation_by_axes([peso])
    except OSError:
        pass
    return fuente_tipografica


def _segmentar_texto(texto, tamano, mono=False, peso=500):
    """Divide ``texto`` en tramos homogéneos entre Montserrat y DejaVu Sans.

    Parámetros:
        texto: cadena Unicode a segmentar.
        tamano: tamaño tipográfico en píxeles.
        mono: si es True, usa fuente monoespaciada sin segmentación mixta.
        peso: peso tipográfico de Montserrat.

    Devuelve:
        Lista de pares ``(fragmento, fuente_pil)``.

    Supuestos y casos límite:
        Los caracteres en ``FALTA_MONTSERRAT`` se derivan a DejaVu Sans para
        evitar glifos faltantes sin romper marcas diacríticas combinantes.
    """
    if mono:
        return [(texto, letra(tamano, mono=True, peso=peso))]
    principal = letra(tamano, peso=peso)
    respaldo = letra(tamano, matematica=True)
    return [
        ("".join(grupo), respaldo if es_mate else principal)
        for es_mate, grupo in groupby(texto, key=lambda c: c in FALTA_MONTSERRAT)
    ]


def ancho_texto(valor, tamano, mono=False, peso=500):
    """Calcula la anchura total en píxeles de una cadena posiblemente mixta.

    Parámetros:
        valor: texto Unicode a medir.
        tamano: tamaño en píxeles.
        mono: si es True, mide en fuente monoespaciada.
        peso: peso tipográfico de Montserrat.

    Devuelve:
        Anchura acumulada en píxeles como ``float``.

    Supuestos y casos límite:
        Devuelve ``0.0`` para cadenas vacías.
    """
    return sum(f.getlength(tramo) for tramo, f in _segmentar_texto(valor, tamano, mono, peso))


def rotulo(d, xy, valor, tamano, color=BLANCO, ancla="lt", mono=False, peso=500):
    """Dibuja texto en ``d`` con respaldo automático para símbolos matemáticos.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        xy: tupla ``(x, y)`` de referencia según ``ancla``.
        valor: texto Unicode a dibujar.
        tamano: tamaño en píxeles.
        color: color hexadecimal o tupla RGB/RGBA.
        ancla: ancla PIL de dos caracteres (ej. ``'lt'``, ``'mt'``, ``'mm'``, ``'rt'``).
        mono: si es True, dibuja con fuente monoespaciada.
        peso: peso tipográfico de Montserrat (500 o 700).

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Alinea todos los tramos sobre la misma línea base (``anchor='ls'``)
        para evitar desplazamientos verticales en subíndices o signos de puntuación.
    """
    tramos = _segmentar_texto(valor, tamano, mono=mono, peso=peso)
    x, y = float(xy[0]), float(xy[1])
    total = sum(f.getlength(t) for t, f in tramos)
    if ancla[0] == "m":
        x -= total / 2.0
    elif ancla[0] == "r":
        x -= total
    f_ref = letra(tamano, mono=mono, peso=peso)
    ascent, descent = f_ref.getmetrics()
    ancla_v = ancla[1] if len(ancla) > 1 else "t"
    if ancla_v in ("t", "a"):
        y += ascent
    elif ancla_v == "m":
        y += (ascent - descent) / 2.0
    elif ancla_v in ("b", "d"):
        y -= descent
    for tramo, f in tramos:
        d.text((x, y), tramo, fill=color, font=f, anchor="ls")
        x += f.getlength(tramo)


def linea(d, puntos, color=GRIS, grosor=3):
    """Dibuja en ``d`` una polilínea suave con el color y grosor indicados.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        puntos: secuencia de tuplas ``(x, y)``.
        color: color de trazo.
        grosor: grosor en píxeles.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        No dibuja si hay menos de dos puntos.
    """
    if len(puntos) >= 2:
        d.line(puntos, fill=color, width=grosor, joint="curve")


def punteada(d, a, b, color=MALLA, grosor=3):
    """Dibuja una línea discontinua entre ``a`` y ``b``.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        a, b: extremos ``(x, y)`` en píxeles.
        color: color de los segmentos.
        grosor: grosor del trazo en píxeles.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Si ``a`` y ``b`` coinciden, no dibuja ningún segmento.
    """
    origen, delta = np.array(a, dtype=float), np.subtract(b, a)
    longitud = float(np.linalg.norm(delta))
    if longitud < 1e-6:
        return
    for s in np.arange(0, longitud, 18):
        linea(d, [tuple(origen + delta * (u / longitud))
                  for u in (s, min(s + 10, longitud))], color, grosor)


def muelle(d, a, b, color=ORO, amplitud=8):
    """Dibuja un muelle de ocho espiras entre ``a`` y ``b``.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        a, b: extremos ``(x, y)`` en píxeles.
        color: color del trazo.
        amplitud: semiamplitud lateral en píxeles.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Si los extremos coinciden, dibuja una línea degenerada sin dividir por cero.
    """
    origen, delta = np.array(a, dtype=float), np.subtract(b, a)
    longitud = float(np.linalg.norm(delta))
    if longitud < 1e-6:
        return
    normal = np.array([-delta[1], delta[0]]) / longitud
    puntos = [a]
    for i, u in enumerate(np.linspace(0.12, 0.88, 16)):
        puntos.append(tuple(origen + u * delta + (-1) ** i * amplitud * normal))
    linea(d, puntos + [b], color, 3)


def panel(d, caja, relleno="#1E1C20", borde=MALLA, grosor=2, radio=22):
    """Dibuja en ``d`` un rectángulo redondeado con relleno y borde opcionales.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        caja: tupla ``(x0, y0, x1, y1)`` en píxeles.
        relleno: color de fondo del panel.
        borde: color del contorno.
        grosor: espesor del contorno en píxeles.
        radio: radio de esquina en píxeles.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Admite colores hexadecimales o tuplas RGBA cuando el lienzo es RGBA.
    """
    d.rounded_rectangle(caja, radius=radio, fill=relleno, outline=borde, width=grosor)


def flecha(d, inicio, fin, color=ORO, grosor=4):
    """Dibuja una flecha recta desde ``inicio`` hasta ``fin``.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        inicio, fin: puntos ``(x, y)`` en píxeles.
        color: color de la línea y punta triangular.
        grosor: grosor del asta en píxeles.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Si ``inicio`` y ``fin`` están a menos de 1e-6 px, no dibuja nada.
    """
    x0, y0 = inicio
    x1, y1 = fin
    dx, dy = x1 - x0, y1 - y0
    norma = float(np.hypot(dx, dy))
    if norma < 1e-6:
        return
    d.line((x0, y0, x1, y1), fill=color, width=grosor)
    ux, uy = dx / norma, dy / norma
    bx, by = x1 - ux * 16.0, y1 - uy * 16.0
    px, py = -uy * 9.0, ux * 9.0
    d.polygon(((x1, y1), (bx + px, by + py), (bx - px, by - py)), fill=color)


@lru_cache(maxsize=4)
def logo_v2(tamano):
    """Carga ``assets/logo-v2.png``, recorta el circuito dorado y quita el fondo.

    Parámetros:
        tamano: lado del emblema cuadrado resultante en píxeles.

    Devuelve:
        Imagen ``PIL.Image.Image`` en modo ``RGBA`` de ``tamano × tamano``.

    Supuestos y casos límite:
        Lanza ``FileNotFoundError`` si ``logo-v2.png`` no existe en ``RUTAS_LOGO``.
        Para tamaños pequeños (``<= 100`` px) refuerza ligeramente los trazos finos.
    """
    ruta = next((p for p in RUTAS_LOGO if p.is_file()), None)
    if ruta is None:
        raise FileNotFoundError(f"No se encontró logo-v2.png en {RUTAS_LOGO}")
    imagen = Image.open(ruta).convert("RGB").crop((270, 260, 1340, 1340))
    if tamano <= 100:
        imagen = imagen.filter(ImageFilter.MaxFilter(3))
        imagen = ImageEnhance.Brightness(imagen).enhance(1.25)
    imagen = imagen.resize((tamano, tamano), Image.Resampling.LANCZOS)
    pixeles = np.array(imagen, dtype=np.float32)
    alfa = np.clip((pixeles[:, :, 1] - 22.0) / 48.0, 0.0, 1.0)
    fondo = np.array([34.0, 12.0, 24.0], dtype=np.float32)
    frente = np.where(
        alfa[:, :, None] > 0.02,
        np.clip(
            (pixeles - fondo * (1.0 - alfa[:, :, None]))
            / np.maximum(alfa[:, :, None], 0.02),
            0.0,
            255.0,
        ),
        0.0,
    )
    rgba = np.dstack((frente.astype(np.uint8), (alfa * 255).astype(np.uint8)))
    return Image.fromarray(rgba, mode="RGBA")


@lru_cache(maxsize=1)
def capa_cabecera():
    """Construye la capa fija RGBA (0–42 s) con logo v2, marca y pastilla.

    Parámetros:
        Ninguno.

    Devuelve:
        Imagen ``PIL.Image.Image`` en modo ``RGBA`` de ``1080 × 1920``.

    Supuestos y casos límite:
        Ubica el emblema del logo v2 (90×90 px) arriba a la izquierda junto a
        «REOX LAB» dorado y sitúa la pastilla «Simulado con Python» bajo la
        cabecera (``y = 124–168``), manteniendo libre la zona segura inferior.
    """
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    d.rectangle((0, 0, ANCHO, 8), fill=VINO_RGB + (255,))
    # Emblema logo v2 de 90×90 px en esquina superior izquierda.
    d.rounded_rectangle(
        (52, 24, 142, 114), radius=20,
        fill=(36, 8, 18, 255), outline=ORO_RGB + (255,), width=2,
    )
    emblema = logo_v2(76)
    capa.paste(emblema, (59, 31), emblema)
    rotulo(d, (160, 46), "REOX LAB", 34, ORO_RGB + (255,), "lt", peso=700)
    x_sub = 160 + ancho_texto("REOX LAB", 34, peso=700) + 18
    rotulo(d, (x_sub, 52), "·  Palanca y solenoide", 24, (185, 180, 175, 255), "lt")

    texto_pill = "Simulado con Python"
    w_pill = ancho_texto(texto_pill, 21)
    x1_pill = int(round(52 + w_pill + 44))
    d.rounded_rectangle(
        (52, 124, x1_pill, 168), radius=22,
        fill=(32, 27, 34, 240), outline=ORO_RGB + (255,), width=2,
    )
    rotulo(d, ((52 + x1_pill) / 2.0, 146), texto_pill, 21, (244, 240, 231, 255), "mm")
    return capa


@lru_cache(maxsize=1)
def lineas_nucleo():
    """Extrae 4 líneas reales clave de ``palanca.py`` (<= 45 caracteres/línea).

    Parámetros:
        Ninguno.

    Devuelve:
        Lista de tuplas ``(número_línea, texto_limpio, [(token, color), ...])``.

    Supuestos y casos límite:
        Lanza ``RuntimeError`` si alguna línea seleccionada está vacía o excede
        los 45 caracteres para evitar recortes a la derecha en pantalla.
    """
    fuente_lineas = (BASE / "palanca.py").read_text(encoding="utf-8").splitlines()
    resultado = []
    for num in NUMEROS_NUCLEO:
        texto = fuente_lineas[num - 1].strip()
        if not texto or len(texto) > 45:
            raise RuntimeError(f"Línea {num} inválida o > 45 caracteres: {texto!r}")
        tokens = []
        ultimo = 0
        for tok in tokenize.generate_tokens(io.StringIO(texto).readline):
            if tok.type in (tokenize.ENDMARKER, tokenize.NL, tokenize.NEWLINE):
                continue
            ini, fin = tok.start[1], tok.end[1]
            if ini > ultimo:
                tokens.append((texto[ultimo:ini], BLANCO))
            if tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
                color = ROJO
            elif tok.type == tokenize.NAME and tok.string in ("np", "tanh", "flujo", "tope", "Modelo"):
                color = ORO
            elif tok.type == tokenize.NUMBER:
                color = AZUL
            elif tok.type == tokenize.OP:
                color = "#E0BE6E"
            else:
                color = BLANCO
            tokens.append((tok.string, color))
            ultimo = fin
        resultado.append((num, texto, tokens))
    return resultado


def _modelo_polaridad_invertida(p):
    """Construye un modelo idéntico a ``p`` con fuente inicial invertida (``-voltaje``).

    Parámetros:
        p: instancia ``palanca.Modelo`` de referencia.

    Devuelve:
        Objeto ``SimpleNamespace`` con los mismos parámetros físicos salvo ``voltaje``.

    Supuestos y casos límite:
        Se usa exclusivamente en la escena de contraste (24–36 s) para comparar
        ``+8 V`` frente a ``-8 V`` con el mismo encuadre y la misma escala.
    """
    atributos = {k: getattr(p, k) for k in dir(p) if not k.startswith("_")}
    atributos["voltaje"] = -p.voltaje
    return SimpleNamespace(**atributos)


def _muestrear_tramos(tramos, tiempos):
    """Evalúa los tramos integrados en una malla uniforme de instantes ``tiempos``.

    Parámetros:
        tramos: lista de soluciones densas devueltas por ``palanca.simular``.
        tiempos: arreglo NumPy unidimensional de instantes SI en ``[0, 15]`` s.

    Devuelve:
        Arreglo 2D de forma ``(9, len(tiempos))`` con las variables de estado.

    Supuestos y casos límite:
        Recorta ``tiempos`` al extremo final del último tramo para evitar índices fuera de rango.
    """
    finales = [tramo.t[-1] for tramo in tramos]
    t_lim = np.clip(tiempos, tramos[0].t[0], finales[-1])
    indices = np.clip(np.searchsorted(finales, t_lim), 0, len(tramos) - 1)
    return np.column_stack([tramos[idx].sol(t) for idx, t in zip(indices, t_lim)])


@lru_cache(maxsize=1)
def preparar_contexto():
    """Integra los casos nominal y de polaridad invertida y calcula mediciones.

    Parámetros:
        Ninguno.

    Devuelve:
        Diccionario con parámetros ``p``, mediciones exactas del caso nominal,
        malla temporal ``tiempos`` (0–15 s) y estados preevaluados de ambos casos.

    Supuestos y casos límite:
        No modifica ninguna constante física de ``palanca.Modelo``; las
        mediciones corresponden únicamente al modelo nominal.
    """
    p = Modelo()
    p_inv = _modelo_polaridad_invertida(p)
    tramos_pos = simular(duracion=15.0, p=p)
    tramos_neg = simular(duracion=15.0, p=p_inv)
    mediciones = medir(tramos_pos, p)
    tiempos = np.linspace(0.0, 15.0, 1501)
    estados_pos = _muestrear_tramos(tramos_pos, tiempos)
    estados_neg = _muestrear_tramos(tramos_neg, tiempos)
    diff_x = np.abs(estados_pos[0] - estados_neg[0])
    i_div_x = int(np.argmax(diff_x))
    return {
        "p": p,
        "p_inv": p_inv,
        "mediciones": mediciones,
        "tiempos": tiempos,
        "estados_pos": estados_pos,
        "estados_neg": estados_neg,
        "t_div_x": float(tiempos[i_div_x]),
        "max_dx_cm": float(diff_x[i_div_x] * 100.0),
    }


def tiempo_simulacion(t_video):
    """Mapea el instante del vídeo ``[0, 42)`` s al tiempo físico ``[0, 15]`` s.

    Parámetros:
        t_video: instante actual del vídeo en segundos.

    Devuelve:
        Tupla ``(t_sim, caso_negativo)`` donde ``t_sim`` está en ``[0, 15]`` s
        y ``caso_negativo`` indica si en Contraste se muestra la fuente invertida.

    Supuestos y casos límite:
        - En Gancho (0–3 s) parte de ``t_sim = 0,15 s`` para mostrar el imán ya
          entrando en el solenoide desde el fotograma 0.
        - En Referencia, Cambio, Núcleo y Veredicto avanza continuamente hasta ``15,0 s``.
        - En Contraste (24–36 s) alterna bloques de 3 s entre ``+8 V`` y ``-8 V``
          sobre el tramo ``[0, 8,4] s`` donde divergen ``I(t)`` y ``x(t)``.
    """
    if t_video < T_GANCHO:
        return 0.15 + t_video * 0.55, False
    if t_video < T_REFERENCIA:
        return 1.80 + (t_video - T_GANCHO) * 0.45, False
    if t_video < T_CAMBIO:
        return 4.95 + (t_video - T_REFERENCIA) * 0.45, False
    if t_video < T_NUCLEO:
        return 9.45 + (t_video - T_CAMBIO) * 0.45, False
    if t_video < T_CONTRASTE:
        bloque = int((t_video - T_NUCLEO) // 3.0)
        frac = (t_video - T_NUCLEO - bloque * 3.0) / 3.0
        caso_neg = (bloque % 2) == 1
        if bloque < 2:
            return 0.05 + frac * 5.0, caso_neg
        return 4.0 + frac * 4.4, caso_neg
    t_sim = 11.25 + (t_video - T_CONTRASTE) * (3.75 / (T_VEREDICTO - T_CONTRASTE))
    return min(15.0, t_sim), False


def _indice_tiempo(tiempos, t_sim):
    """Devuelve el índice más cercano a ``t_sim`` en la malla ``tiempos``.

    Parámetros:
        tiempos: arreglo ordenado de instantes SI.
        t_sim: instante físico buscado en segundos.

    Devuelve:
        Entero en ``[0, len(tiempos) - 1]``.

    Supuestos y casos límite:
        Recorta el índice a los límites del arreglo.
    """
    idx = int(np.searchsorted(tiempos, t_sim))
    return max(0, min(len(tiempos) - 1, idx))


def mecanismo(d, estado, tiempo, p, etiqueta_fuente=None):
    """Dibuja masas, palanca, muelles, imán, solenoide y circuito RLC.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        estado: vector de estado SI en ``tiempo``.
        tiempo: instante físico SI en segundos.
        p: objeto de parámetros (``Modelo`` o equivalente).
        etiqueta_fuente: color opcional para resaltar la fuente ``Vₛ``.

    Devuelve:
        Diccionario con coordenadas clave en píxeles (``centro``, ``punta``,
        ``solenoide``, ``fuente``) para anotar flechas en Referencia.

    Supuestos y casos límite:
        Mantiene el encuadre y la escala fija (``1200 px/m``) dentro de la caja
        ``(38, 304, 1042, 1014)`` para cumplir las zonas seguras 9:16.
    """
    x, x1, x2 = estado[:3]
    alturas, _, _ = geometria(estado[:3], p)
    escala = 1200
    y_eje = 616
    centro = (302 + escala * x, y_eje)
    panel(d, (38, 304, 1042, 1014))

    rotulo(d, (64, 326), "t", 28, ORO)
    rotulo(d, (100, 322), f"{numero(tiempo, 2):>5} s", 33, BLANCO, mono=True)
    rotulo(d, (366, 326), "x", 28, ORO)
    rotulo(d, (406, 322), f"{100 * x:+6.2f} cm".replace(".", ","), 33, BLANCO, mono=True)
    rotulo(d, (724, 326), "I", 28, ORO)
    rotulo(d, (758, 322), f"{1000 * estado[7]:+6.1f} mA".replace(".", ","), 33, BLANCO, mono=True)
    linea(d, [(64, 370), (1016, 370)], MALLA, 2)

    for i, (pos, altura, signo) in enumerate(zip((x1, x2), alturas, (-1, 1)), 1):
        fila = y_eje + signo * escala * altura * 0.62
        nudo = (302 + escala * pos, fila)
        linea(d, [centro, nudo], BLANCO, 14)
        linea(d, [(86, fila), (530, fila)], MALLA, 8)
        muelle(d, (90, fila), (nudo[0] - 40, fila))
        muelle(d, (nudo[0] + 40, fila), (532, fila))
        panel(d, (nudo[0] - 40, fila - 25, nudo[0] + 40, fila + 25), VINO)
        rotulo(d, nudo, f"m{'₁₂'[i - 1]}", 23, BLANCO, "mm")
        rotulo(d, (142, fila - 37), f"k{'₁₃'[i - 1]}", 20, GRIS)
        rotulo(d, (457, fila - 37), f"k{'₂₄'[i - 1]}", 20, GRIS)
        muelle(d, (532, fila), (532, fila + signo * 54))
        linea(d, [(515, fila + signo * 54), (549, fila + signo * 54)], GRIS, 4)
        rotulo(d, (554, fila + signo * 38), f"K{'₁₂'[i - 1]}", 20, GRIS)
        rotulo(d, (68, fila + 18), "mᵣ", 18, GRIS)
        rotulo(d, ((centro[0] + nudo[0]) / 2 + 12, (fila + y_eje) / 2),
               f"ℓ{'₁₂'[i - 1]}", 19, BLANCO)

    punta = 686 + escala * (x - p.xc)
    linea(d, [(centro[0], y_eje), (punta - 94, y_eje)], GRIS, 8)
    panel(d, (centro[0] - 33, y_eje - 29, centro[0] + 33, y_eje + 29), VINO)
    rotulo(d, centro, "M", 26, BLANCO, "mm")

    d.rectangle((686, y_eje - 44, 869, y_eje + 44), fill="#29242B", outline=MALLA, width=3)
    d.rectangle((punta - 97, y_eje - 20, punta - 48, y_eje + 20), fill=AZUL)
    d.rectangle((punta - 48, y_eje - 20, punta, y_eje + 20), fill=ROJO)
    for px in range(692, 864, 18):
        d.arc((px - 8, y_eje - 54, px + 15, y_eje + 54), 82, 277, fill=ORO, width=4)
    rotulo(d, (782, y_eje - 92), "L", 28, ORO, "mt")
    rotulo(d, (punta - 95, y_eje - 62), "Φ", 27, BLANCO)

    punteada(d, (centro[0], y_eje + 33), (centro[0], y_eje + 76))
    punteada(d, (centro[0], y_eje + 76), (475, y_eje + 76))
    contacto = x > p.xb
    muelle(d, (475, y_eje + 76), (550, y_eje + 76), ROJO if contacto else GRIS, 6)
    rotulo(d, (474, y_eje + 96), "kᵦ", 22, ROJO if contacto else GRIS)

    y_circ = y_eje + 54
    linea(d, [(697, y_circ), (614, y_circ), (614, 845)], GRIS)
    linea(d, [(860, y_circ), (963, y_circ), (963, 750)], GRIS)
    muelle(d, (963, 750), (963, 834), GRIS, 9)
    rotulo(d, (988, 776), "R", 22)
    linea(d, [(963, 834), (963, 944), (823, 944)], GRIS)
    linea(d, [(807, 944), (614, 944), (614, 899)], GRIS)
    for cx in (807, 823):
        linea(d, [(cx, 924), (cx, 964)], BLANCO, 4)
    rotulo(d, (816, 970), "C", 23, BLANCO, "mt")

    color_vs = etiqueta_fuente or ORO
    d.ellipse((587, 845, 641, 899), outline=BLANCO, width=3)
    linea(d, [(595, 880), (605, 880), (605, 863),
              (621, 863), (621, 880), (632, 880)], color_vs, 2)
    vs_actual = float(fuente(tiempo, p))
    rotulo(d, (652, 854), f"Vₛ {vs_actual:+.0f} V", 24, color_vs)

    return {
        "centro": centro,
        "imán": (punta - 48, y_eje),
        "solenoide": (780, y_eje - 54),
        "fuente": (614, 872),
    }


def indicadores(d, tiempos, posiciones, estado, p, extra_x=None,
                color_principal=AZUL, marca_div=None):
    """Dibuja la gráfica ``x(t)``, las 6 barras de energía en mJ y las ecuaciones.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        tiempos: arreglo de instantes SI hasta la muestra actual.
        posiciones: arreglo de desplazamientos ``x(t)`` en metros.
        estado: vector de estado actual para calcular energías.
        p: objeto de parámetros del modelo.
        extra_x: tupla opcional ``(tiempos_ref, pos_ref, color, etiqueta)`` para
            superponer la trayectoria de contraste en la misma escala.
        color_principal: color de la curva activa ``x(t)``.
        marca_div: tupla opcional ``(t_div, x_div_m, texto)`` para señalar la divergencia.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Toda la zona de gráficas y ecuaciones queda por encima de ``y = 1595``
        para dejar completamente libres los 320 px inferiores (zona segura).
    """
    panel(d, (38, 1026, 1042, 1284))
    rotulo(d, (64, 1042), "Posición x(t)  ·  cm", 28)

    def pixel_y(metros):
        """Convierte metros a coordenada vertical del gráfico en píxeles."""
        return 1166 - 930 * np.asarray(metros)

    for nivel, etiqueta in [(p.xb, "xᵦ"), (0.0, "0"), (-0.08, "−8")]:
        y = float(pixel_y(nivel))
        punteada(d, (146, y), (1000, y), ORO if nivel == p.xb else MALLA)
        rotulo(d, (84, y), etiqueta, 20, ORO if nivel == p.xb else GRIS, "lm")

    if extra_x is not None:
        t_ref, pos_ref, col_ref = extra_x
        if len(t_ref) > 1:
            pts_ref = list(zip(146 + t_ref * (854 / 15), pixel_y(pos_ref)))
            linea(d, pts_ref, col_ref, 3)

    if len(tiempos) > 1:
        puntos = list(zip(146 + tiempos * (854 / 15), pixel_y(posiciones)))
        linea(d, puntos, color_principal, 4)
        px, py = puntos[-1]
        d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=BLANCO)

    if marca_div is not None:
        t_div, x_div, txt_div = marca_div
        dx_px = float(146 + t_div * (854 / 15))
        dy_px = float(pixel_y(x_div))
        y_lbl = max(1088.0, min(1148.0, dy_px - 36.0))
        flecha(d, (dx_px - 70, y_lbl + 8), (dx_px - 6, dy_px - 4), color=ORO, grosor=3)
        rotulo(d, (dx_px - 78, y_lbl), txt_div, 20, ORO, "rm", peso=700)

    if extra_x is not None:
        rotulo(d, (770, 1044), "— +8 V", 19, AZUL, "lt", peso=700)
        rotulo(d, (890, 1044), "— −8 V", 19, NARANJA, "lt", peso=700)

    for s in (0, 5, 10, 15):
        rotulo(d, (146 + s * 854 / 15, 1252), f"{s} s", 17, GRIS, "mt")

    panel(d, (38, 1296, 1042, 1518))
    rotulo(d, (64, 1310), "Energía  ·  mJ", 28)
    for j, (nombre, valor) in enumerate(zip(
            ("K", "Uₖ", "Uᴋ", "Uʟ", "Uᴄ", "E"), energias(estado, p) * 1000)):
        y = 1346 + j * 24
        rotulo(d, (74, y), nombre, 20, BLANCO)
        d.rectangle((147, y + 3, 851, y + 17), fill=MALLA)
        d.rectangle((147, y + 3, 147 + min(704.0, 704.0 * max(0.0, valor) / 120.0), y + 17),
                    fill=ORO if j == 5 else AZUL)
        rotulo(d, (1014, y), f"{numero(valor, 1):>5}", 20, BLANCO, "rt", True)
    for mj in (0, 60, 120):
        rotulo(d, (147 + mj * 704 / 120, 1492), str(mj), 15, GRIS, "mt")

    # Franja de ecuaciones dentro de la zona segura (y < 1600).
    rotulo(d, (54, 1528), "L İ + R I + q/C + Φ′(x) ẋ = Vₛ(t)", 25, BLANCO)
    rotulo(d, (54, 1560), "Φ(x) = ½ Φ₀ [1 + tanh((x + d − x_c)/w)]", 24, GRIS)


def _encabezado_escena(d, titulo, subtitulo, tam_titulo=54, color_titulo=BLANCO,
                       color_sub=ORO, tam_sub=26):
    """Dibuja el titular de escena y su subtítulo entre ``y = 186`` y ``y = 294``.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        titulo: titular principal de la escena (una línea).
        subtitulo: línea explicativa o dato destacado debajo del título.
        tam_titulo: tamaño en píxeles del titular.
        color_titulo: color del titular.
        color_sub: color del subtítulo.
        tam_sub: tamaño en píxeles del subtítulo.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Respeta los 180 px superiores de cabecera fija.
    """
    rotulo(d, (ANCHO / 2.0, 188), titulo, tam_titulo, color_titulo, "mt", peso=700)
    rotulo(d, (ANCHO / 2.0, 254), subtitulo, tam_sub, color_sub, "mt", peso=700 if tam_sub >= 40 else 500)


def _escena_gancho(d, t_video, ctx):
    """Dibuja la escena 1 (0–3 s, Gancho): pregunta en grande sobre la simulación viva.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        t_video: instante del vídeo en ``[0, 3)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Sin panel de código ni portada estática; la pregunta va en una sola
        línea con la simulación ya en movimiento desde el fotograma 0.
    """
    pregunta = "¿Puede una palanca empujar una corriente eléctrica?"
    rotulo(d, (ANCHO / 2.0, 198), pregunta, 35, ORO, "mt", peso=700)
    rotulo(d, (ANCHO / 2.0, 254), "Acoplamiento por flujo magnético Φ(x)", 24, GRIS, "mt")

    t_sim, _ = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    estado = ctx["estados_pos"][:, idx]
    mecanismo(d, estado, t_sim, ctx["p"])
    indicadores(d, ctx["tiempos"][:idx + 1], ctx["estados_pos"][0, :idx + 1], estado, ctx["p"])


def _escena_referencia(d, t_video, ctx):
    """Dibuja la escena 2 (3–10 s, Referencia): señala piezas y una cifra por plano.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        t_video: instante del vídeo en ``[3, 10)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Muestra una única cifra principal por plano: ``Vₛ = ±8 V`` en 3–6,5 s
        y ``Tᵦ = 1,2 s`` en 6,5–10 s, con flechas hacia palanca, imán, solenoide y fuente.
    """
    t_sim, _ = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    estado = ctx["estados_pos"][:, idx]
    if t_video < 6.5:
        _encabezado_escena(d, "Palanca, imán y circuito", "Vₛ = ±8 V",
                           tam_titulo=52, color_sub=ORO, tam_sub=48)
    else:
        _encabezado_escena(d, "Fuente cuadrada periódica", "Tᵦ = 1,2 s",
                           tam_titulo=52, color_sub=ORO, tam_sub=48)

    pts = mecanismo(d, estado, t_sim, ctx["p"], etiqueta_fuente=ORO)
    indicadores(d, ctx["tiempos"][:idx + 1], ctx["estados_pos"][0, :idx + 1], estado, ctx["p"])

    if t_video < 6.5:
        cx, cy = pts["centro"]
        flecha(d, (165, 515), (cx - 28, cy - 20), color=ORO, grosor=4)
        rotulo(d, (158, 496), "Palanca M", 22, ORO, "rm", peso=700)
        sx, sy = pts["solenoide"]
        flecha(d, (920, 495), (sx + 25, sy - 6), color=ORO, grosor=4)
        rotulo(d, (925, 470), "Solenoide L", 22, ORO, "rm", peso=700)
        ix, iy = pts["imán"]
        flecha(d, (775, 730), (ix, iy + 26), color=AZUL, grosor=4)
        rotulo(d, (780, 736), "Imán Φ", 22, AZUL, "lt", peso=700)
    else:
        fx, fy = pts["fuente"]
        flecha(d, (430, 872), (fx - 34, fy), color=ORO, grosor=4)
        rotulo(d, (420, 872), "Onda cuadrada ±8 V", 22, ORO, "rm", peso=700)


def _escena_cambio(d, t_video, ctx):
    """Dibuja la escena 3 (10–20 s, Cambio): inversión de signo y respuesta en I(t).

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        t_video: instante del vídeo en ``[10, 20)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Conserva exactamente el mismo encuadre y muestra una medición clara
        (la polaridad actual y la corriente inducida ``I``).
    """
    t_sim, _ = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    estado = ctx["estados_pos"][:, idx]
    vs = float(fuente(t_sim, ctx["p"]))
    transicion = "+8 V → −8 V" if vs < 0 else "−8 V → +8 V"
    _encabezado_escena(
        d,
        f"Fuente: {transicion}",
        f"I = {numero(estado[7] * 1000, 1)} mA",
        tam_titulo=52,
        color_titulo=BLANCO,
        color_sub=ROJO if vs < 0 else ORO,
        tam_sub=48,
    )
    mecanismo(d, estado, t_sim, ctx["p"], etiqueta_fuente=ROJO if vs < 0 else ORO)
    indicadores(d, ctx["tiempos"][:idx + 1], ctx["estados_pos"][0, :idx + 1], estado, ctx["p"])


def _escena_nucleo(imagen, d, t_video, ctx):
    """Dibuja la escena 4 (20–24 s, Núcleo técnico): 4 líneas reales sobre el vídeo.

    Parámetros:
        imagen: lienzo ``PIL.Image.Image`` RGBA sobre el que componer la tarjeta.
        d: instancia ``PIL.ImageDraw.ImageDraw`` asociada a ``imagen``.
        t_video: instante del vídeo en ``[20, 24)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Muestra 4 líneas reales de ``palanca.py`` (<= 45 caracteres/línea) en
        letra grande sobre una tarjeta flotante semitransparente sin recortes.
    """
    _encabezado_escena(
        d,
        "Núcleo del modelo",
        "4 líneas reales de palanca.py",
        tam_titulo=54,
        color_sub=ORO,
        tam_sub=28,
    )
    t_sim, _ = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    estado = ctx["estados_pos"][:, idx]
    mecanismo(d, estado, t_sim, ctx["p"])
    indicadores(d, ctx["tiempos"][:idx + 1], ctx["estados_pos"][0, :idx + 1], estado, ctx["p"])

    capa = Image.new("RGBA", imagen.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    dc.rounded_rectangle(
        (54, 494, 1026, 984), radius=26,
        fill=(18, 18, 24, 244), outline=ORO_RGB + (245,), width=3,
    )
    dc.rounded_rectangle((54, 494, 1026, 566), radius=26, fill=(72, 16, 30, 248))
    dc.rectangle((54, 536, 1026, 566), fill=(72, 16, 30, 248))
    imagen.alpha_composite(capa)

    d_top = ImageDraw.Draw(imagen, "RGBA")
    rotulo(d_top, (86, 516), "palanca.py  ·  Flujo y fuerza de acoplamiento", 24, ORO, "lt", True, 700)
    for k, (num_linea, _, tokens) in enumerate(lineas_nucleo()):
        y = 602 + k * 76
        rotulo(d_top, (84, y + 3), f"{num_linea:03d}", 23, GRIS, "lt", mono=True)
        x = 158.0
        for texto_tok, color_tok in tokens:
            rotulo(d_top, (x, y), texto_tok, 27, color_tok, "lt", mono=True, peso=700)
            x += ancho_texto(texto_tok, 27, mono=True, peso=700)
    d_top.line((86, 916, 994, 916), fill="#4A3C42", width=2)
    rotulo(d_top, (86, 936), "Código completo en el repo (enlace en la descripción)",
           22, GRIS, "lt")


def _escena_contraste(d, t_video, ctx):
    """Dibuja la escena 5 (24–36 s, Contraste): alterna +8 V frente a −8 V.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        t_video: instante del vídeo en ``[24, 36)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Usa exactamente el mismo encuadre y escala para ambos casos y señala
        en la gráfica dónde divergen ``x(t)`` y la diferencia en ``I(t)``.
    """
    t_sim, caso_neg = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    p_activo = ctx["p_inv"] if caso_neg else ctx["p"]
    est_activo = ctx["estados_neg"][:, idx] if caso_neg else ctx["estados_pos"][:, idx]
    est_otro = ctx["estados_pos"][:, idx] if caso_neg else ctx["estados_neg"][:, idx]

    bloque = int((t_video - T_NUCLEO) // 3.0)
    titulo = "Contraste: inicio −8 V" if caso_neg else "Contraste: inicio +8 V"
    if bloque < 2:
        delta_i = abs(float(est_activo[7] - est_otro[7])) * 1000.0
        subtitulo = f"ΔI = {numero(delta_i, 1)} mA"
    else:
        delta_x = abs(float(est_activo[0] - est_otro[0])) * 100.0
        subtitulo = f"Δx = {numero(delta_x, 2)} cm"
    _encabezado_escena(
        d, titulo, subtitulo,
        tam_titulo=52,
        color_titulo=NARANJA if caso_neg else AZUL,
        color_sub=ORO,
        tam_sub=48,
    )
    mecanismo(d, est_activo, t_sim, p_activo,
              etiqueta_fuente=NARANJA if caso_neg else ORO)

    pos_activa = (ctx["estados_neg"] if caso_neg else ctx["estados_pos"])[0, :idx + 1]
    pos_otra = (ctx["estados_pos"] if caso_neg else ctx["estados_neg"])[0, :idx + 1]
    marca = None
    if t_sim >= 4.5:
        t_d = min(t_sim, ctx["t_div_x"])
        idx_d = _indice_tiempo(ctx["tiempos"], t_d)
        marca = (t_d, float(ctx["estados_pos"][0, idx_d]), "Divergen x(t) e I(t)")
    indicadores(
        d,
        ctx["tiempos"][:idx + 1],
        pos_activa,
        est_activo,
        p_activo,
        extra_x=(ctx["tiempos"][:idx + 1], pos_otra, "#477099" if caso_neg else "#A66E33"),
        color_principal=NARANJA if caso_neg else AZUL,
        marca_div=marca,
    )


def _escena_veredicto(imagen, d, t_video, ctx):
    """Dibuja la escena 6 (36–42 s, Veredicto) sobre la simulación visible.

    Parámetros:
        imagen: lienzo ``PIL.Image.Image`` RGBA donde se compone la tarjeta.
        d: instancia ``PIL.ImageDraw.ImageDraw`` asociada.
        t_video: instante del vídeo en ``[36, 42)`` s.
        ctx: contexto precalculado por ``preparar_contexto``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Responde la pregunta inicial y presenta una cifra principal medida por
        plano (1,5 s cada una) con la simulación aún viva detrás, nunca sobre
        fondo negro.
    """
    _encabezado_escena(
        d,
        "Sí: Φ(x) acopla palanca y corriente",
        "Veredicto medido en 15,0 s",
        tam_titulo=46,
        color_titulo=ORO,
        color_sub=BLANCO,
        tam_sub=26,
    )
    t_sim, _ = tiempo_simulacion(t_video)
    idx = _indice_tiempo(ctx["tiempos"], t_sim)
    estado = ctx["estados_pos"][:, idx]
    mecanismo(d, estado, t_sim, ctx["p"])
    indicadores(d, ctx["tiempos"][:idx + 1], ctx["estados_pos"][0, :idx + 1], estado, ctx["p"])

    (x_max, tx), (i_max, ti), e_fin, residuo = ctx["mediciones"]
    tarjetas = (
        ("Máximo de |x|", f"{numero(x_max * 100, 3)} cm", f"Ocurre a los {numero(tx, 3)} s"),
        ("Máximo de |I|", f"{numero(i_max * 1000, 2)} mA", f"Ocurre a los {numero(ti, 3)} s"),
        ("Energía final", f"{numero(e_fin * 1000, 3)} mJ", "Al cierre de t = 15,000 s"),
        ("Residuo máximo del balance", f"{numero(residuo * 1e12, 2)} × 10⁻¹² J",
         "E(t) − E(0) − trabajo neto"),
    )
    etapa = min(3, int((t_video - T_VEREDICTO + 6.0) // 1.5))
    etiqueta, cifra, detalle = tarjetas[etapa]

    capa = Image.new("RGBA", imagen.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa, "RGBA")
    dc.rounded_rectangle(
        (68, 696, 1012, 956), radius=26,
        fill=(20, 17, 23, 244), outline=ORO_RGB + (245,), width=3,
    )
    imagen.alpha_composite(capa)

    d_top = ImageDraw.Draw(imagen, "RGBA")
    rotulo(d_top, (108, 724), etiqueta, 30, ORO, "lt", peso=700)
    rotulo(d_top, (108, 778), cifra, 56, BLANCO, "lt", peso=700)
    rotulo(d_top, (108, 886), detalle, 26, GRIS, "lt")


def dibujar_onda_v6(d, x0, x1, y_centro, amplitud=34, ciclos=3):
    """Dibuja por código la onda sinusoidal dorada v6 sobre la tarjeta final.

    Parámetros:
        d: instancia ``PIL.ImageDraw.ImageDraw``.
        x0, x1: límites horizontales en píxeles.
        y_centro: ordenada central de la onda en píxeles.
        amplitud: amplitud vertical en píxeles.
        ciclos: número de periodos completos entre ``x0`` y ``x1``.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Traza una envolvente suave en los extremos como en la identidad v6 sin
        recurrir a imágenes externas ni círculos adicionales.
    """
    u = np.linspace(-1.0, 1.0, 280)
    xs = (x0 + x1) / 2.0 + ((x1 - x0) / 2.0) * u
    ys = y_centro - amplitud * np.sin(ciclos * np.pi * u) * (1.0 - 0.45 * u * u)
    puntos = list(zip(xs.tolist(), ys.tolist()))
    for ancho_trazo, color in ((16, "#9A743D"), (7, ORO)):
        linea(d, puntos, color, ancho_trazo)


@lru_cache(maxsize=1)
def frame_tarjeta():
    """Genera la tarjeta final única (42–45 s) sobre fondo vino ``#80001E``.

    Parámetros:
        Ninguno.

    Devuelve:
        Imagen ``PIL.Image.Image`` en modo ``RGB`` de ``1080 × 1920``.

    Supuestos y casos límite:
        Incluye únicamente el diseño de cierre: fondo vino ``#80001E``, onda
        dorada v6 dibujada por código, «¡Suscríbete!» en dorado, lema «Ciencia
        y tecnología sin humo» en blanco y «@reoxlab» en dorado.
    """
    imagen = Image.new("RGB", (ANCHO, ALTO), VINO_RGB)
    d = ImageDraw.Draw(imagen)
    d.rounded_rectangle(
        (52, 240, ANCHO - 52, 1520), radius=44,
        fill=VINO_RGB, outline=ORO_RGB, width=3,
    )
    dibujar_onda_v6(d, 260, 820, 470, amplitud=46, ciclos=2)
    rotulo(d, (540, 665), "¡Suscríbete!", 74, ORO, "mm", peso=700)
    rotulo(d, (540, 865), "Ciencia y tecnología", 62, "#FFFFFF", "mm", peso=700)
    rotulo(d, (540, 952), "sin humo", 62, "#FFFFFF", "mm", peso=700)
    rotulo(d, (540, 1158), "@reoxlab", 52, ORO, "mm", peso=700)
    return imagen


def fotograma(indice, ctx):
    """Genera el fotograma RGB completo para el índice ``0..1349`` a 30 fps.

    Parámetros:
        indice: índice entero del cuadro (0 a 1349).
        ctx: diccionario devuelto por ``preparar_contexto``.

    Devuelve:
        Imagen ``PIL.Image.Image`` en modo ``RGB`` de ``1080 × 1920``.

    Supuestos y casos límite:
        Para ``t_video >= 42,0 s`` devuelve la tarjeta final vino única; entre
        ``0`` y ``42 s`` compone la cabecera fija con logo v2 y pastilla.
    """
    t_video = indice / FPS
    if t_video >= T_VEREDICTO:
        return frame_tarjeta().copy()

    imagen = Image.new("RGBA", (ANCHO, ALTO), CARBON_RGB + (255,))
    imagen.alpha_composite(capa_cabecera())
    d = ImageDraw.Draw(imagen, "RGBA")

    if t_video < T_GANCHO:
        _escena_gancho(d, t_video, ctx)
    elif t_video < T_REFERENCIA:
        _escena_referencia(d, t_video, ctx)
    elif t_video < T_CAMBIO:
        _escena_cambio(d, t_video, ctx)
    elif t_video < T_NUCLEO:
        _escena_nucleo(imagen, d, t_video, ctx)
    elif t_video < T_CONTRASTE:
        _escena_contraste(d, t_video, ctx)
    else:
        _escena_veredicto(imagen, d, t_video, ctx)

    return imagen.convert("RGB")


def musica(ruta):
    """Sintetiza 45 s de pista estéreo CC0 1.0 a 48 kHz con osciladores.

    Parámetros:
        ruta: objeto ``Path`` o cadena destino del archivo WAV.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Aplica fundidos de entrada (0,7 s) y salida (2,0 s) para evitar clics
        al inicio o al final del vídeo de 45,0 s exactos.
    """
    tasa = 48000
    t = np.arange(DURACION * tasa) / tasa
    audio = np.zeros((len(t), 2))
    acorde = ((110, 164.81, 220), (130.81, 164.81, 196),
              (98, 146.83, 196), (110, 146.83, 220))
    for n in range(80):
        inicio = n * 0.56
        i, j = int(inicio * tasa), min(len(t), int((inicio + 1.2) * tasa))
        s = t[i:j] - inicio
        notas = acorde[(n // 8) % len(acorde)]
        f = notas[n % 3] * (2 if n % 4 else 1)
        pulso = np.sin(2 * np.pi * f * s) + 0.24 * np.sin(4 * np.pi * f * s)
        pulso *= 0.13 * np.sin(np.pi * np.clip(s / 0.08, 0, 1) / 2) * np.exp(-4 * s)
        audio[i:j] += pulso[:, None] * np.array([0.75, 1] if n % 2 else [1, 0.75])
    audio *= (np.minimum(1, t / 0.7) * np.clip((DURACION - t) / 2, 0, 1))[:, None]
    with wave.open(str(ruta), "wb") as wav:
        wav.setparams((2, 2, tasa, 0, "NONE", "not compressed"))
        wav.writeframes((32767 * audio).astype("<i2").tobytes())


def renderizar(destino=SALIDA):
    """Renderiza los 1350 fotogramas y codifica el MP4 H.264 + AAC en ``destino``.

    Parámetros:
        destino: ruta ``Path`` de salida para el archivo MP4.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Escribe primero en un archivo temporal dentro de la carpeta destino y
        lo mueve atómicamente al finalizar FFmpeg con código de salida 0.
    """
    ctx = preparar_contexto()
    destino.parent.mkdir(parents=True, exist_ok=True)
    tarjeta_bytes = frame_tarjeta().tobytes()
    with TemporaryDirectory(dir=destino.parent) as carpeta:
        audio = Path(carpeta) / "musica.wav"
        temporal = Path(carpeta) / "video.mp4"
        musica(audio)
        argumentos = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-filter_threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-",
            "-i", str(audio), "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-threads", "2",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(temporal),
        ]
        with subprocess.Popen(argumentos, stdin=subprocess.PIPE) as ffmpeg:
            for i in range(DURACION * FPS):
                if i >= int(round(T_VEREDICTO * FPS)):
                    ffmpeg.stdin.write(tarjeta_bytes)
                else:
                    ffmpeg.stdin.write(fotograma(i, ctx).tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait():
                raise RuntimeError("FFmpeg no pudo codificar el vídeo.")
        temporal.replace(destino)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA,
                        help="Ruta del archivo MP4 o PNG de salida.")
    parser.add_argument("--frame", type=float, default=None,
                        help="Instante opcional [s] para guardar solo un PNG.")
    opciones = parser.parse_args()
    if opciones.frame is not None:
        contexto = preparar_contexto()
        idx_frame = min(DURACION * FPS - 1, max(0, round(opciones.frame * FPS)))
        fotograma(idx_frame, contexto).save(opciones.salida)
    else:
        renderizar(opciones.salida)
