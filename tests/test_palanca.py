"""Pruebas físicas, visuales y de integración del vídeo entregado v1.1.0."""
import ast
import json
from pathlib import Path
import subprocess
import wave

import numpy as np
import pytest

from palanca import Modelo, energias, flujo, fuente, medir, simular, tope
import render

BASE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def trayectoria():
    """Integra el modelo nominal una vez y devuelve los tramos para las pruebas.

    Parámetros:
        Ninguno.

    Devuelve:
        Lista de objetos ``OdeSolution`` por tramo de polaridad fija.

    Supuestos y casos límite:
        Comparte la integración nominal de 15 s entre todas las pruebas físicas.
    """
    return simular()


@pytest.fixture(scope="module")
def contexto_render():
    """Precalcula el contexto de renderizado v1.1.0 para las pruebas visuales.

    Parámetros:
        Ninguno.

    Devuelve:
        Diccionario con parámetros, estados muestreados y mediciones nominales.

    Supuestos y casos límite:
        Se evalúa una sola vez por módulo de pruebas.
    """
    return render.preparar_contexto()


def test_flujo():
    """Comprueba límites, simetría complementaria y el máximo de la derivada.

    Parámetros:
        Ninguno.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Evalúa en una malla simétrica de ±40 veces el ancho ``w`` alrededor de ``xc``.
    """
    p = Modelo()
    x = p.xc + p.w * np.linspace(-40, 40, 401)
    valores, derivadas = flujo(x, p)
    assert valores[0] == pytest.approx(0)
    assert valores[-1] == pytest.approx(p.phi0)
    assert np.allclose(valores + valores[::-1], p.phi0)
    assert np.allclose(derivadas, derivadas[::-1])
    assert x[np.argmax(derivadas)] == pytest.approx(p.xc)
    assert max(derivadas) == pytest.approx(p.phi0 / (2 * p.w))


def test_tope():
    """Comprueba el umbral inclusivo libre y las dos contribuciones en contacto.

    Parámetros:
        Ninguno.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Verifica que para ``x <= xb`` la fuerza es cero independientemente de ``v``.
    """
    p = Modelo()
    for v in (-1.0, 0.0, 1.0):
        assert tope(p.xb - 0.01, v, p) == 0
        assert tope(p.xb, v, p) == 0
        assert tope(p.xb + 0.01, v, p) == pytest.approx(-p.kb * 0.01 - p.cb * v)


def test_fuente():
    """Comprueba ambas polaridades y su repetición cada periodo completo.

    Parámetros:
        Ninguno.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Evalúa en puntos interiores de los semiperiodos evitando los flancos.
    """
    p = Modelo()
    t = np.linspace(0.02, 0.58, 26)
    assert np.all(fuente(t, p) == p.voltaje)
    assert np.all(fuente(t + p.periodo / 2, p) == -p.voltaje)
    assert np.array_equal(fuente(t, p), fuente(t + p.periodo, p))


def test_circuito(trayectoria):
    """Estima İ por diferencias centradas dentro de cada tramo y acota el residuo en V.

    Parámetros:
        trayectoria: fixture con la solución integrada por tramos.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Evita los extremos de cada tramo en ``2*h`` para mantener la diferencia centrada interior.
    """
    p = Modelo()
    h = 2e-6
    for tramo in trayectoria:
        t = np.linspace(tramo.t[0] + 2 * h, tramo.t[-1] - 2 * h, 241)
        x, _, _, v, _, _, q, I, _ = tramo.sol(t)
        di = (tramo.sol(t + h)[7] - tramo.sol(t - h)[7]) / (2 * h)
        r = p.L * di + p.R * I + q / p.C + flujo(x, p)[1] * v - fuente(t, p)
        assert np.max(abs(r)) < 3e-5


def test_balance(trayectoria):
    """Acota el residuo integral y contrasta Ė con potencia en puntos interiores.

    Parámetros:
        trayectoria: fixture con la solución integrada por tramos.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Verifica tanto el balance acumulado ``E(t) - E(0) - W(t)`` como su derivada.
    """
    p = Modelo()
    _, _, _, residuo = medir(trayectoria, p)
    referencia = energias(trayectoria[0].y[:, 0], p)[-1]
    assert residuo / referencia < 1e-7
    h = 2e-6
    for tramo in trayectoria:
        t = np.linspace(tramo.t[0] + 2 * h, tramo.t[-1] - 2 * h, 65)
        x, _, _, v, _, _, _, I, _ = tramo.sol(t)
        e_mas = np.array([energias(z, p)[-1] for z in tramo.sol(t + h).T])
        e_menos = np.array([energias(z, p)[-1] for z in tramo.sol(t - h).T])
        potencia = fuente(t, p) * I - p.R * I**2 - p.cb * v**2 * (x > p.xb)
        assert np.max(abs((e_mas - e_menos) / (2 * h) - potencia)) < 3e-5


def test_recorrido_y_mediciones(trayectoria):
    """Comprueba cruces, contacto con el tope y exactitud de los números medidos.

    Parámetros:
        trayectoria: fixture con la solución integrada por tramos.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Los números medidos deben coincidir exactamente con la especificación v1.1.0.
    """
    p = Modelo()
    x = np.concatenate([tramo.y[0] for tramo in trayectoria])
    assert min(x) < p.xc - 3 * p.w
    assert max(x) > p.xc + 3 * p.w
    assert max(x) > p.xb
    assert np.count_nonzero(np.diff(np.sign(x))) >= 4

    (x_max, tx), (i_max, ti), e_fin, residuo = medir(trayectoria, p)
    assert x_max * 100 == pytest.approx(8.094, abs=0.002)
    assert tx == pytest.approx(1.101, abs=0.002)
    assert i_max * 1000 == pytest.approx(495.44, abs=0.05)
    assert ti == pytest.approx(4.814, abs=0.002)
    assert e_fin * 1000 == pytest.approx(55.771, abs=0.005)
    assert residuo == pytest.approx(5.75e-12, rel=0.02)


def test_gancho_sin_codigo_movimiento_y_zona_segura(contexto_render):
    """Verifica t=0 en movimiento (sin panel de código), cabecera y zona segura.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Comprueba que el fotograma 0 y el 15 difieren en la zona del mecanismo,
        que no hay tarjeta vino al inicio y que los 320 px inferiores están libres.
    """
    f0 = np.asarray(render.fotograma(0, contexto_render))
    f15 = np.asarray(render.fotograma(15, contexto_render))

    assert tuple(f0[20, 20]) != render.VINO_RGB
    assert np.any(f0[380:980, 120:950] != f15[380:980, 120:950])
    # Sin panel de código a pantalla completa al inicio: la pregunta única va en y=198..240.
    assert np.any(f0[380:480, 200:400] != f15[380:480, 200:400])
    # Zona segura inferior (320 px finales) libre de texto, pastillas o paneles.
    assert float(np.mean(f0[1600:1900, :])) < 25.0


def test_logo_v2_y_pastilla_bajo_cabecera(contexto_render):
    """Verifica el logo v2 en cabecera y la pastilla fija bajo ella en varios instantes.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Comprueba presencia del emblema dorado en ``(52..142, 24..114)`` y de la
        pastilla «Simulado con Python» en ``y = 124..168``, nunca en el pie.
    """
    for t in (0.0, 5.0, 15.0, 22.0, 30.0, 39.0):
        frame = np.asarray(render.fotograma(round(t * render.FPS), contexto_render))
        insignia = frame[24:114, 52:142]
        assert int(np.max(insignia)) > 160
        pastilla = frame[124:168, 52:380]
        assert int(np.max(pastilla)) > 180
        assert float(np.mean(frame[1600:1900, :])) < 25.0


def test_nucleo_tecnico_codigo_real(contexto_render):
    """Valida 1–6 líneas reales de ``palanca.py`` (<= 45 car.) y tarjeta fija en 20–24 s.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        El código permanece fijo entre t=21 y t=23 s mientras la simulación sigue viva.
    """
    codigo_fuente = (BASE / "palanca.py").read_text(encoding="utf-8")
    filas = render.lineas_nucleo()
    assert 1 <= len(filas) <= 6
    for _, texto, _ in filas:
        assert len(texto) <= 45
        assert texto in codigo_fuente

    f21 = np.asarray(render.fotograma(21 * render.FPS, contexto_render))
    f23 = np.asarray(render.fotograma(23 * render.FPS, contexto_render))
    caja21 = np.max(f21[580:900, 80:980], axis=2) > 180
    caja23 = np.max(f23[580:900, 80:980], axis=2) > 180
    assert np.any(caja21)
    assert float(np.mean(caja21 == caja23)) > 0.99
    assert np.any(f21[380:490, 150:550] != f23[380:490, 150:550])


def test_contraste_y_veredicto_simulacion_visible(contexto_render):
    """Verifica el contraste (24–36 s) y que el veredicto (36–42 s) conserva la simulación.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        El fondo del veredicto es carbón con el mecanismo en movimiento detrás, no negro puro.
    """
    f25 = np.asarray(render.fotograma(25 * render.FPS, contexto_render))
    f28 = np.asarray(render.fotograma(28 * render.FPS, contexto_render))
    assert np.any(f25[188:245, 200:880] != f28[188:245, 200:880])

    f37 = np.asarray(render.fotograma(37 * render.FPS, contexto_render))
    f40 = np.asarray(render.fotograma(40 * render.FPS, contexto_render))
    assert tuple(f37[20, 20]) != render.VINO_RGB
    assert int(np.max(f37[380:660, 150:920])) > 180
    assert np.any(f37[380:660, 150:920] != f40[380:660, 150:920])


def test_tarjeta_final_solo_ultimos_3s(contexto_render):
    """Verifica que la tarjeta final vino ``#80001E`` aparece solo entre 42 y 45 s.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Comprueba que antes de t=42 s no hay tarjeta vino y después sí cubre el lienzo.
    """
    for t in (0.0, 2.0, 5.0, 15.0, 22.0, 30.0, 39.0, 41.9):
        img = np.asarray(render.fotograma(round(t * render.FPS), contexto_render))
        assert tuple(img[20, 20]) != render.VINO_RGB

    for idx in (42 * render.FPS, round(43.5 * render.FPS), 45 * render.FPS - 1):
        img = np.asarray(render.fotograma(idx, contexto_render))
        assert tuple(img[20, 20]) == render.VINO_RGB
        assert tuple(img[1880, 1050]) == render.VINO_RGB

    tarjeta = np.asarray(render.frame_tarjeta())
    assert tarjeta.shape == (render.ALTO, render.ANCHO, 3)
    assert int(np.max(tarjeta[415:525, 250:830])) > 180
    assert int(np.max(tarjeta[620:710, 250:830])) > 180
    assert int(np.max(tarjeta[820:1000, 180:900])) > 220


def test_musica_cc0_45s(tmp_path):
    """Valida que la pista CC0 1.0 dura 45,0 s estéreo a 48 kHz con fundidos suaves.

    Parámetros:
        tmp_path: directorio temporal provisto por pytest.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Verifica que no hay recorte y que los extremos inicial y final parten de cero.
    """
    ruta = tmp_path / "musica.wav"
    render.musica(ruta)
    with wave.open(str(ruta), "rb") as archivo:
        assert archivo.getnchannels() == 2
        assert archivo.getframerate() == 48000
        assert archivo.getnframes() == render.DURACION * 48000
        datos = np.frombuffer(archivo.readframes(archivo.getnframes()), dtype="<i2") / 32767.0
    assert float(np.sqrt(np.mean(datos**2))) > 0.01
    assert float(np.max(np.abs(datos))) <= 0.95
    assert abs(float(datos[0])) < 1e-3
    assert abs(float(datos[-1])) < 1e-3


def test_video(contexto_render):
    """Verifica duración, cuadro vertical, códecs, audio audible y cuadros reales del MP4.

    Parámetros:
        contexto_render: fixture con la simulación preevaluada.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Exige que ``video/palanca-solenoide-v110-9x16.mp4`` exista y coincida con
        el renderizador actual en los instantes clave ``0, 22, 39 y 43,5 s``.
    """
    ruta = render.SALIDA
    assert ruta.is_file()
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(ruta)]))
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
    assert (video["width"], video["height"], video["r_frame_rate"]) == (1080, 1920, "30/1")
    assert video["codec_name"] == "h264"
    assert int(video["nb_frames"]) == 1350
    assert audio["codec_name"] == "aac"
    assert float(info["format"]["duration"]) == pytest.approx(45.0, abs=0.02)
    assert float(audio["duration"]) == pytest.approx(45.0, abs=0.05)

    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(ruta), "-map", "0:a:0", "-f", "s16le", "-"])
    muestras = np.frombuffer(pcm, dtype="<i2").astype(float)
    assert np.sqrt(np.mean(muestras**2)) > 300

    for t in (0.0, 22.0, 39.0, 43.5):
        indice = round(t * render.FPS)
        esperado = np.asarray(render.fotograma(indice, contexto_render), dtype=float)
        salida = subprocess.check_output([
            "ffmpeg", "-v", "error", "-threads", "1", "-i", str(ruta),
            "-filter_threads", "1", "-vf", f"select=eq(n\\,{indice})",
            "-frames:v", "1", "-threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ])
        observado = np.frombuffer(salida, np.uint8).reshape(render.ALTO, render.ANCHO, 3).astype(float)
        corr = float(np.corrcoef(esperado.ravel(), observado.ravel())[0, 1])
        assert corr > 0.95


def test_docstrings():
    """Exige cadenas de documentación en todas las funciones fuente y de prueba.

    Parámetros:
        Ninguno.

    Devuelve:
        ``None``.

    Supuestos y casos límite:
        Recorre el AST completo de ``palanca.py``, ``render.py`` y ``test_palanca.py``.
    """
    for ruta in [BASE / "palanca.py", BASE / "render.py", Path(__file__)]:
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
                assert ast.get_docstring(nodo), (ruta.name, nodo.name)
