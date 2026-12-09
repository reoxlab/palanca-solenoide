# Verificación · palanca-solenoide v1.1.0

Simulado con Python. Esta nota documenta las comprobaciones físicas, estructurales y audiovisuales aplicadas al re-render **v1.1.0** (`video/palanca-solenoide-v110-9x16.mp4`).

## 1. Magnitudes físicas medidas (sin cambios respecto a v1.0.0)

El núcleo de integración en [`palanca.py`](../palanca.py) (`DOP853`, `rtol=2e-10`, `atol=2e-12`, `max_step=0.003`) produce exactamente las mismas magnitudes nominales sobre la trayectoria de 15,0 s:

| Magnitud | Valor medido | Instante / referencia |
| --- | ---: | ---: |
| Máximo de $\|x\|$ | **8,094 cm** | $t = 1{,}101\text{ s}$ |
| Máximo de $\|I\|$ | **495,44 mA** | $t = 4{,}814\text{ s}$ |
| Energía total final | **55,771 mJ** | $t = 15{,}000\text{ s}$ |
| Residuo máximo del balance | **5,75 × 10⁻¹² J** | $E(t) - E(0) - W(t)$ |

## 2. Verificación audiovisual y de marca (§2.3)

Las pruebas automatizadas en [`tests/test_palanca.py`](../tests/test_palanca.py) comprueban:

- **Formato del MP4:** `1080 × 1920`, `30/1` fps, `1350` fotogramas, duración exacta `45,0 s` (`ffprobe`), flujo de vídeo `h264` y pista de audio `aac` audible (48 kHz estéreo, música propia CC0 1.0).
- **Inicio en movimiento (0–3 s):** sin panel de código al inicio; el mecanismo, la gráfica $x(t)$ y los valores $t, x, I$ cambian desde el fotograma 0 bajo la pregunta en una línea «¿Puede una palanca empujar una corriente eléctrica?».
- **Cabecera y pastilla fija (0–42 s):** emblema gráfico `assets/logo-v2.png` (90×90 px) arriba a la izquierda junto a «REOX LAB» dorado y pastilla «Simulado con Python» bajo la cabecera (`y = 124–168 px`), dejando libre la zona segura inferior (`y >= 1600`).
- **Núcleo técnico (20–24 s):** 4 líneas literales de `palanca.py` ($\le 45$ caracteres/línea) en tarjeta fija legible sobre la simulación activa.
- **Contraste (24–36 s) y veredicto (36–42 s):** alternancia de polaridad inicial ($+8\text{ V}$ frente a $-8\text{ V}$) en la misma escala y tarjeta de veredicto sobre la simulación visible detrás (nunca fondo negro).
- **Tarjeta final (42–45 s):** fondo vino `#80001E` únicamente en los últimos 3 s, con onda dorada v6 trazada por código, «¡Suscríbete!», «Ciencia y tecnología sin humo» y `@reoxlab`.
- **Coincidencia real de fotogramas:** extracción directa con `ffmpeg` en $t \in \{0{,}0;\; 22{,}0;\; 39{,}0;\; 43{,}5\}\text{ s}$ y correlación $> 0{,}95$ frente al renderizador.
