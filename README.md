# Palanca y solenoide · Reox Lab

Simulación de Euler–Lagrange acoplada a un circuito RLC con una fuente cuadrada. El movimiento modifica el flujo enlazado y la corriente ejerce una fuerza sobre la palanca. El cortometraje vertical dura 45 s a 1080 × 1920 píxeles y 30 cuadros por segundo.

## Reproducir

Se requiere Python 3.11 o posterior, FFmpeg con libx264 y AAC, Fontconfig, Montserrat y DejaVu Sans Mono. El vídeo incluye 12 s de código, 25 s de mecanismo animado, 5 s de resultados y 3 s de cierre.

```sh
python3 -m pip install -r requirements.txt
python3 render.py
python3 -m pytest -q
```

- [Vídeo vertical](video/palanca-solenoide-9x16.mp4)
- [Parámetros, ecuaciones y mediciones](docs/modelo.md)
- [Nota para Obsidian](docs/nota-obsidian.md)
- [Grafo del código](graphify-out/graph.json)

## Créditos

Simulado con Python para Reox Lab. Se tomó como referencia conceptual el reel de Piston In Motion (@pistoninmotion), identificado como DfORmvZP4AZ. El dibujo, la animación y la composición sonora se generaron por código. La pista se sintetiza con osciladores senoidales y se dedica al dominio público bajo [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).

Se asignaron parámetros propios a la simulación. La energía elástica del tope forma parte de la barra $U_k$, mientras que su amortiguador contribuye a la pérdida de potencia. Los 15 s de tiempo físico se reproducen en 25 s de vídeo y las barras comparten una escala de 0 a 120 mJ. La onda dorada del cierre se trazó mediante una curva paramétrica a partir de la descripción del símbolo v6.
