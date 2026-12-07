"""Dinámica de tres coordenadas mecánicas y un circuito RLC en el SI."""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar


@dataclass(frozen=True)
class Modelo:
    """Parámetros en unidades del SI. El orden es palanca, masa superior e inferior."""

    masas = (0.42, 0.24, 0.30)
    riel = 0.11
    longitudes = (0.22, 0.24)
    k = (18.0, 22.0, 24.0, 20.0)
    K = (36.0, 44.0)
    a = 0.0
    Y = 0.250
    L = 0.24
    C = 470e-6
    R = 12.0
    phi0 = 0.18
    d = 0.0
    xc = 0.008
    w = 0.015
    periodo = 1.2
    voltaje = 8.0
    xb = 0.052
    kb = 65.0
    cb = 0.8


def flujo(x, p=Modelo()):
    """Recibe x en metros y el modelo p. Devuelve flujo y derivada en Wb y Wb/m."""
    z = np.tanh((x + p.d - p.xc) / p.w)
    return p.phi0 * (1 + z) / 2, p.phi0 * (1 - z * z) / (2 * p.w)


def tope(x, v, p=Modelo()):
    """Recibe posición x, velocidad v y modelo p. Devuelve fuerza unilateral en N."""
    return -p.kb * (x - p.xb) - p.cb * v if x > p.xb else 0.0


def fuente(t, p=Modelo()):
    """Devuelve la tensión en t segundos para p, continua por la derecha en cada salto."""
    return p.voltaje * np.where(np.remainder(t / (p.periodo / 2), 2) < 1, 1, -1)


def geometria(r, p):
    """Recibe r=(x,x₁,x₂) en m y p. Devuelve alturas, jacobiano y curvaturas en SI."""
    delta = r[1:] - r[0]
    longitud = np.asarray(p.longitudes)
    y = np.sqrt(longitud**2 - delta**2)
    diferencias = np.array([[-1, 1, 0], [-1, 0, 1]])
    return y, (-delta / y)[:, None] * diferencias, -longitud**2 / y**3


def derivada(t, estado, p, tension):
    """Devuelve la derivada SI de (r,v,q,I,W) en t para p y tensión constante por tramo."""
    r, v = estado[:3], estado[3:6]
    q, I = estado[6:8]
    x, vx = r[0], v[0]
    y, J, curvatura = geometria(r, p)
    masas_y = p.riel + np.asarray(p.masas[1:])
    masa = np.diag(p.masas) + J.T @ (masas_y[:, None] * J)
    fuerza = -J.T @ (np.asarray(p.K) * (y - p.Y)
                     + masas_y * curvatura * (v[1:] - vx)**2)
    fuerza[1:] -= np.sum(np.reshape(p.k, (2, 2)), axis=1) * (r[1:] - p.a)
    _, grad = flujo(x, p)
    fuerza[0] += grad * I + tope(x, vx, p)
    di = (tension - p.R * I - q / p.C - grad * vx) / p.L
    potencia = tension * I - p.R * I**2 - p.cb * vx**2 * (x > p.xb)
    return np.r_[v, np.linalg.solve(masa, fuerza), I, di, potencia]


def energias(estado, p=Modelo()):
    """Devuelve K, U_k (incluye el tope), U_K, U_L, U_C y E en J para estado y p."""
    r, v = estado[:3], estado[3:6]
    y, J, _ = geometria(r, p)
    K = (np.dot(p.masas, v**2) + np.dot(p.riel + np.asarray(p.masas[1:]),
                                       (J @ v)**2)) / 2
    uk = (np.sum(np.reshape(p.k, (2, 2)) * (r[1:] - p.a)[:, None]**2)
          + p.kb * max(0, r[0] - p.xb)**2) / 2
    uK = np.dot(p.K, (y - p.Y)**2) / 2
    uL = p.L * estado[7]**2 / 2
    uC = estado[6]**2 / (2 * p.C)
    return np.array([K, uk, uK, uL, uC, K + uk + uK + uL + uC])


def simular(duracion=15.0, p=Modelo()):
    """Integra durante duracion segundos con p y devuelve tramos densos de tensión fija."""
    if duracion <= 0:
        raise ValueError("La duración debe ser positiva.")
    estado = np.array([-0.078, 0.012, -0.009, 0.19, 0, 0, 0, 0, 0])
    bordes = np.r_[np.arange(0, duracion, p.periodo / 2), duracion]
    tramos = []
    for a, b in zip(bordes[:-1], bordes[1:]):
        tension = float(fuente((a + b) / 2, p))
        tramo = solve_ivp(derivada, (a, b), estado, args=(p, tension),
                          method="DOP853", rtol=2e-10, atol=2e-12,
                          max_step=0.003, dense_output=True)
        if not tramo.success:
            raise RuntimeError(tramo.message)
        estado = tramo.y[:, -1]
        tramos.append(tramo)
    return tramos


def medir(tramos, p=Modelo()):
    """Devuelve máximos absolutos, energía final y residuo integral en la malla densa."""
    referencias = energias(tramos[0].y[:, 0], p)[-1]
    maximos = [(0.0, 0.0), (0.0, 0.0)]
    residuo = 0.0
    for tramo in tramos:
        t = np.sort(np.r_[tramo.t, (tramo.t[1:] + tramo.t[:-1]) / 2])
        estados = tramo.sol(t)
        for j, fila in enumerate((0, 7)):
            valores = abs(estados[fila])
            candidatos = [(valores[0], t[0]), (valores[-1], t[-1])]
            centros = np.flatnonzero((valores[1:-1] >= valores[:-2]) &
                                     (valores[1:-1] >= valores[2:])) + 1
            for i in centros:
                # Se acota cada pico con las muestras contiguas del mismo tramo.
                resultado = minimize_scalar(
                    pico_negativo, args=(tramo, fila), method="bounded",
                    bounds=(t[i-1], t[i+1]), options={"xatol": 1e-12})
                candidatos.append((-resultado.fun, resultado.x))
            maximos[j] = max(maximos[j], *candidatos)
        for estado in estados.T:
            residuo = max(residuo, abs(energias(estado, p)[-1] - referencias - estado[8]))
    return *maximos, energias(tramos[-1].y[:, -1], p)[-1], residuo


def pico_negativo(t, tramo, fila):
    """Devuelve el negativo del valor absoluto de la fila del tramo interpolado en t."""
    return -abs(tramo.sol(t)[fila])
