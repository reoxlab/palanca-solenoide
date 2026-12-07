"""Pruebas del modelo, la trayectoria integrada y el archivo audiovisual."""
import ast
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from palanca import Modelo, energias, flujo, fuente, medir, simular, tope

BASE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def trayectoria():
    """Integra el modelo nominal una vez y devuelve los tramos para las pruebas."""
    return simular()


def test_flujo():
    """Comprueba límites, simetría complementaria y el máximo de la derivada."""
    p = Modelo()
    x = p.xc + p.w * np.linspace(-40, 40, 401)
    valores, derivadas = flujo(x, p)
    assert valores[0] == pytest.approx(0)
    assert valores[-1] == pytest.approx(p.phi0)
    assert np.allclose(valores + valores[::-1], p.phi0)
    assert np.allclose(derivadas, derivadas[::-1])
    assert x[np.argmax(derivadas)] == pytest.approx(p.xc)
    assert max(derivadas) == pytest.approx(p.phi0 / (2*p.w))


def test_tope():
    """Comprueba el umbral inclusivo libre y las dos contribuciones en contacto."""
    p = Modelo()
    for v in (-1.0, 0.0, 1.0):
        assert tope(p.xb - 0.01, v, p) == 0
        assert tope(p.xb, v, p) == 0
        assert tope(p.xb + 0.01, v, p) == pytest.approx(-p.kb*0.01 - p.cb*v)


def test_fuente():
    """Comprueba ambas polaridades y su repetición cada periodo completo."""
    p = Modelo()
    t = np.linspace(0.02, 0.58, 26)
    assert np.all(fuente(t, p) == p.voltaje)
    assert np.all(fuente(t + p.periodo/2, p) == -p.voltaje)
    assert np.array_equal(fuente(t, p), fuente(t + p.periodo, p))


def test_circuito(trayectoria):
    """Estima İ por diferencias centradas dentro de cada tramo y acota el residuo en V."""
    p = Modelo()
    h = 2e-6
    for tramo in trayectoria:
        t = np.linspace(tramo.t[0]+2*h, tramo.t[-1]-2*h, 241)
        x, _, _, v, _, _, q, I, _ = tramo.sol(t)
        di = (tramo.sol(t+h)[7] - tramo.sol(t-h)[7]) / (2*h)
        r = p.L*di + p.R*I + q/p.C + flujo(x, p)[1]*v - fuente(t, p)
        assert np.max(abs(r)) < 3e-5


def test_balance(trayectoria):
    """Acota el residuo integral y contrasta Ė con potencia en puntos interiores."""
    p = Modelo()
    _, _, _, residuo = medir(trayectoria, p)
    referencia = energias(trayectoria[0].y[:, 0], p)[-1]
    assert residuo / referencia < 1e-7
    h = 2e-6
    for tramo in trayectoria:
        t = np.linspace(tramo.t[0]+2*h, tramo.t[-1]-2*h, 65)
        x, _, _, v, _, _, _, I, _ = tramo.sol(t)
        e_mas = np.array([energias(z, p)[-1] for z in tramo.sol(t+h).T])
        e_menos = np.array([energias(z, p)[-1] for z in tramo.sol(t-h).T])
        potencia = fuente(t, p)*I - p.R*I**2 - p.cb*v**2*(x > p.xb)
        assert np.max(abs((e_mas-e_menos)/(2*h) - potencia)) < 3e-5


def test_recorrido(trayectoria):
    """Comprueba cruces del centro de la bobina y contacto efectivo con el tope."""
    p = Modelo()
    x = np.concatenate([tramo.y[0] for tramo in trayectoria])
    assert min(x) < p.xc - 3*p.w
    assert max(x) > p.xc + 3*p.w
    assert max(x) > p.xb
    assert np.count_nonzero(np.diff(np.sign(x))) >= 4


def test_video():
    """Verifica duración, cuadro vertical, códecs y muestras de audio audibles."""
    ruta = BASE / "video/palanca-solenoide-9x16.mp4"
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", ruta]))
    video, audio = info["streams"]
    assert (video["width"], video["height"], video["r_frame_rate"]) == (1080, 1920, "30/1")
    assert video["codec_name"] == "h264"
    assert int(video["nb_frames"]) == 1350
    assert audio["codec_name"] == "aac"
    assert float(info["format"]["duration"]) == pytest.approx(45, abs=0.001)
    assert float(audio["duration"]) == pytest.approx(45, abs=0.01)
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", ruta, "-map", "0:a:0", "-f", "s16le", "-"])
    muestras = np.frombuffer(pcm, dtype="<i2").astype(float)
    assert np.sqrt(np.mean(muestras**2)) > 300


def test_docstrings():
    """Exige cadenas de documentación en todas las funciones fuente y de prueba."""
    for ruta in [BASE/"palanca.py", BASE/"render.py", Path(__file__)]:
        for nodo in ast.walk(ast.parse(ruta.read_text())):
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
                assert ast.get_docstring(nodo), (ruta.name, nodo.name)
