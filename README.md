# Palanca y solenoide · Reox Lab v1.1.0

Simulación de Euler–Lagrange de tres coordenadas mecánicas acopladas a un circuito RLC mediante el flujo magnético enlazado $\Phi(x)$ y una fuente cuadrada bipolar $V_s(t)$. El movimiento de la palanca induce fuerza electromotriz y la corriente ejerce fuerza sobre el imán.

El [vídeo vertical v1.1.0](video/palanca-solenoide-v110-9x16.mp4) dura **45,0 s** exactos a **1080 × 1920** píxeles y **30 fps** (H.264 + AAC) siguiendo el esqueleto maestro Reox Lab (§2.3):

- **Capas fijas (0–42 s):** logotipo v2 (`assets/logo-v2.png`) en la cabecera junto a «REOX LAB» y pastilla «Simulado con Python» bajo la cabecera, respetando las zonas seguras 9:16.
- **0–3 s (Gancho):** simulación en movimiento desde el fotograma 0 bajo la pregunta «¿Puede una palanca empujar una corriente eléctrica?».
- **3–10 s (Referencia):** señalización de la palanca $M$, el imán $\Phi$, el solenoide $L$ y la fuente cuadrada ($V_s = \pm 8\text{ V}$, $T_b = 1{,}2\text{ s}$).
- **10–20 s (Cambio):** inversiones de polaridad ($+8\text{ V} \to -8\text{ V}$) con el mismo encuadre y respuesta visible en la corriente $I(t)$.
- **20–24 s (Núcleo técnico):** fragmento fijo de 4 líneas reales de [`palanca.py`](palanca.py) ($\le 45$ caracteres/línea) sobre la simulación viva.
- **24–36 s (Contraste):** alternancia entre inicio $+8\text{ V}$ e inicio $-8\text{ V}$ con la misma escala y encuadre, señalando dónde divergen $x(t)$ e $I(t)$.
- **36–42 s (Veredicto):** respuesta a la pregunta inicial sobre la simulación visible detrás, mostrando las cuatro magnitudes medidas (una cifra principal por plano).
- **42–45 s (Tarjeta final):** cierre único sobre fondo vino `#80001E` con onda dorada v6 dibujada por código, «¡Suscríbete!», «Ciencia y tecnología sin humo» y `@reoxlab`.

## Reproducir

Se requiere Python 3.11 o posterior, FFmpeg y FFprobe con libx264 y AAC, Fontconfig, Montserrat y DejaVu Sans / DejaVu Sans Mono. Desde la raíz del repositorio:

```sh
python3 -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python3 render.py
OPENBLAS_NUM_THREADS=1 python3 -m pytest tests/ -q
```

- [Vídeo vertical v1.1.0](video/palanca-solenoide-v110-9x16.mp4)
- [Parámetros, ecuaciones y mediciones](docs/modelo.md)
- [Verificación v1.1.0](docs/verificacion.md)
- [Nota para Obsidian](docs/nota-obsidian.md)
- [Grafo del código](graphify-out/graph.json)

## Créditos y música

Simulado con Python para Reox Lab. Se tomó como referencia conceptual el reel de Piston In Motion (@pistoninmotion), identificado como DfORmvZP4AZ.

La música de fondo de 45,0 s (estéreo a 48 kHz con fundidos de entrada y salida) se sintetiza íntegramente en [`render.py`](render.py) mediante osciladores senoidales propios sin material de terceros y se dedica al dominio público bajo [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).

Se asignaron y documentaron parámetros propios porque la referencia original no publica valores. Los 15,0 s de tiempo físico simulado conservan exactamente los números medidos de la versión inicial (máximo de $|x|$ de 8,094 cm a los 1,101 s, máximo de $|I|$ de 495,44 mA a los 4,814 s, energía final de 55,771 mJ y residuo máximo de $5{,}75 \times 10^{-12}\text{ J}$).
