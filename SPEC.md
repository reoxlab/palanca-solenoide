# SPEC — palanca-solenoide v1.1.0 (RE-RENDER)

**Proyecto:** Reox Lab, palanca-solenoide (oscilador mecánico acoplado
a un circuito RLC por el flujo magnético Φ(x)).
**Repo:** `/home/rixuko/palanca-solenoide`, rama `dev`, remoto `origin`
(Gitea `fpena/palanca-solenoide`). Trabajo como usuario `rixuko`.
**Versión anterior:** v1.0.0
(`palanca-solenoide-v100-9x16.mp4`, 1080×1920, 30 fps, 45,000000 s,
h264 + AAC, md5 `0c697518cb580c08da18cbfaf9012c88`).
**Nueva versión: v1.1.0**, archivo `video/palanca-solenoide-v110-9x16.mp4`
(o la ruta de salida que ya use el repo, con el nombre de versión
v110).
**Fecha de publicación:** jue 28 ene 2027, 19:00 CST. Crons:
IG/Threads `publish-palanca-solenoide-ig-threads` (28 ene 19:00);
FB/YT `schedule-palanca-solenoide-fb-yt-jan1` y X
`schedule-palanca-solenoide-x-jan1` disparan jue 31 dic 19:00 y
programarán la v1.0.0 si la v1.1.0 no termina antes — avisar al
coordinador en cuanto la v1.1.0 esté verificada para actualizarlos
antes de que disparen.

## Por qué se re-renderiza (triaje de la v1.0.0, fotogramas leídos 2026-12-09)

La v1.0.0 está verificada técnicamente (1080×1920, 30 fps, 45,0 s,
audio AAC) y su simulación es buena: mecanismo grande que llena el
cuadro, palanca/masas/muelles, solenoide con el imán entrando y
saliendo, circuito RLC, gráfica x(t) en vivo con signo variable y
barras de energía con escala numérica, valores t, x, I en vivo y
veredicto con los números correctos (t=40). Pero NO cumple el
esqueleto maestro de la guía de marca §2.3:

1. **0–12 s: panel de código a pantalla completa** (`palanca.py`
   desplazándose, líneas 012–126 en t=2 y t=10), sin simulación,
   sin pregunta, sin fenómeno en movimiento. La regla 2026-12-07
   prohíbe abrir con código: el vídeo debe abrir con la
   simulación en movimiento.
2. **Sin gráfico del logo v2 en cabecera en ningún fotograma**
   (t=2, t=10, t=20, t=30, t=40): solo el texto «REOX LAB» en
   dorado. Falta el circuito dorado v2 junto al texto.
3. **Pastilla de herramienta en el pie** («Simulado con Python»,
   y≈1870, bajo la UI de las apps) en todos los fotogramas; debe
   ir bajo la cabecera (y ≈ 130–200).
4. **Veredicto 36–42 s sobre fondo negro**, sin la simulación
   detrás.
5. **Tarjeta final (t=44) NO conforme:** fondo carbón/negro, no
   vino `#80001E`; símbolo v6 (onda dorada) en círculo vino en
   lugar del diseño único; «Suscríbete» sin ¡!. El lema
   «Ciencia y tecnología sin humo» y `@reoxlab` en dorado sí
   están.
6. **Sin leyenda de crédito** en vídeo ni en texto (verificado,
   ver abajo): la frase del texto sobre los parámetros es
   contenido, no leyenda; se conserva tal cual.

## Física y números medidos (NO cambian, NO re-medir)

Palanca M entre dos masas m₁ (arriba) y m₂ (abajo), unidas por
muelles horizontales k₁–k₄ y verticales K₁, K₂, con masas de riel
m_r y longitudes ℓ₁, ℓ₂. A la derecha, un solenoide L por el que
entra un imán rojo-azul (Φ), conectado a un circuito con fuente
de tensión V_s de onda cuadrada, condensador C y resistencia R,
con tope k_b en la rama inferior. El flujo Φ(x) acopla la
mecánica con la corriente: la palanca empuja la corriente y la
corriente empuja la palanca.

Parámetros elegidos en la v1.0.0 (visibles en el panel de código
y en `docs/modelo.md` del repo; documentados porque el original
no da valores): masas = (0,42, 0,24, 0,30) kg, riel = 0,11 kg,
longitudes = (0,22, 0,24) m, k = (18,0, 22,0, 24,0, 20,0) N/m,
K = (36,0, 44,0) N/m, a = 0,0, Y = 0,250 m, L = 0,24 H,
C = 470 µF, R = 12 Ω, Φ₀ = 0,18 Wb, d = 0,0, x_c = 0,008 m,
w = 0,015 m, periodo T_b = 1,2 s, voltaje V_s = 8,0 V (cuadrada),
x_b = 0,052 m, k_b = 65,0 N/m, c_b = 0,8 N·s/m. Trayectoria
simulada 15 s.

Ecuaciones (en pantalla, como en la v1.0.0):
L İ + R I + q/C + Φ′(x) ẋ = V_s(t);
Φ(x) = ½ Φ₀ [1 + tanh((x + d − x_c)/w)].

Números medidos (veredicto en pantalla, NO cambian):
- Máximo de |x|: **8,094 cm a los 1,101 s**.
- Máximo de |I|: **495,44 mA a los 4,814 s**.
- Energía final: **55,771 mJ** (t = 15,000 s).
- Residuo máximo del balance de energía: **5,75 × 10⁻¹² J**
  (E(t) − E(0) − trabajo neto).
- Reutilizar el núcleo de simulación (`palanca.py`: `flujo`,
  `tope`, `fuente`, `geometria`, `derivada`, `simular`, `medir`)
  y el procedimiento de construcción de la v1.0.0 que esté en el
  repo (git log / README): solo cambian estructura, marca y
  tarjeta final, no la física.
- Herramienta: Python. Crédito visible en pantalla y en
  README/docs: «Simulado con Python».

## Decisión sobre la frase del texto de publicación (revisión pedida)

La frase «Los parámetros (masas, muelles, L = 0,24 H, C = 470 µF,
R = 12 Ω) se eligieron y documentaron porque el original no da
valores» **NO es leyenda de crédito y se conserva tal cual**.
Criterio (el mismo que en agujero-negro y pickups-tailgate):
leyenda es nombrar al autor con @handle, decir «Inspirado en…»
o «de [autor]», o enlazar el reel original; comparar cifras o
explicar una decisión de modelado frente al original —aquí, que
el original no da valores y por eso se eligieron y documentaron
los parámetros— es contenido del vídeo, no atribución. La frase
no nombra a nadie, no lleva @handle ni enlace. La fuente
(@pistoninmotion, Instagram DfORmvZP4AZ) queda solo en
SPEC/README/docs internos, como ordena la regla vigente.
El texto de publicación NO lleva #cfd (no es vídeo de fluidos)
y NO se le añade.

## Música

Sintetizada propia, CC0 1.0 (la que ya lleva la v1.0.0).
Reutilizar la pista del repo si existe y es la CC0 propia;
verificarlo en el repo. Si no está en el repo, sintetizar una
pista propia CC0 1.0 con NumPy (45 s, fundidos de entrada y
salida). NO usar música con licencia.

## Esqueleto maestro (45,0 s exactos, 1080×1920, 30 fps, audio AAC)

Capas fijas en todo el vídeo: logo v2 en cabecera desde el
fotograma 0 (archivo `assets/logo-v2.png`, copiarlo de
`/home/rixuko/logo-v2.png`, 739.078 bytes, verificado en Skynet;
dibujarlo de unos 90×90 px arriba a la izquierda junto a
«REOX LAB» dorado, como hace la v1.1.0 de doble-rendija);
simulación a cuadro completo 9:16, paneles grandes sin aire
vacío; música sintetizada propia CC0 1.0; español; unidades SI
(coma decimal); una cifra por plano; sin narración genérica; sin
leyenda de crédito al autor original; crédito de herramienta
fijo en pastilla bajo la cabecera: «Simulado con Python»
(y ≈ 130–200 en 1080×1920, nunca en la franja inferior).

1. **0–3 s — Gancho:** la simulación ya en movimiento desde el
   fotograma 0 (palanca oscilando, imán entrando en el solenoide,
   gráfica x(t) dibujándose, valores t, x, I en vivo), con la
   pregunta en grande encima, una línea:
   «¿Puede una palanca empujar una corriente eléctrica?».
   Cero código. Nada de portada estática ni de panel de código.
2. **3–10 s — Referencia:** se señalan la palanca, el imán y el
   solenoide y la fuente cuadrada de 8 V; una cifra por plano
   (V_s = ±8 V, T_b = 1,2 s).
3. **10–20 s — Cambio:** la fuente cuadrada cambia de signo
   (+8 V → −8 V) con el mismo encuadre; el imán entra y sale de
   la bobina y la corriente responde visiblemente; una medición
   si ayuda a seguir el efecto.
4. **20–24 s — Núcleo técnico:** sobre la simulación, fragmento
   fijo de 1–6 líneas clave reales del propio `palanca.py`,
   ampliado, letra grande, máximo 45 caracteres por línea, sin
   recortes a la derecha. Líneas sugeridas (las del propio modelo):
   z = np.tanh((x + p.d - p.xc) / p.w)
   return p.phi0 * (1 + z) / 2, ...
   El archivo completo queda en el repo y enlazado en la
   descripción.
5. **24–36 s — Contraste:** se alternan los dos casos con el
   mismo encuadre y la misma escala: fuente +8 V frente a −8 V
   (o imán dentro frente a fuera del solenoide), señalando dónde
   divergen x(t) e I(t).
6. **36–42 s — Veredicto:** se responde la pregunta inicial
   sobre el resultado visible, con la simulación detrás (no
   fondo negro): el flujo acopla la mecánica con la corriente;
   máx |x| 8,094 cm a 1,101 s, máx |I| 495,44 mA a 4,814 s,
   energía final 55,771 mJ, residuo 5,75 × 10⁻¹² J. Una cifra
   principal por plano.
7. **42–45 s — Tarjeta final (3 s, diseño único):** fondo vino
   `#80001E`, «¡Suscríbete!» en dorado, lema «Ciencia y
   tecnología sin humo» en blanco, `@reoxlab` en dorado. Solo
   al final.

Paleta: carbón `#131315`, vino `#80001E`, dorado `#CCA757`,
Montserrat. Conservar la identidad visual de la v1.0.0
(mecanismo, gráfica x(t), barras de energía con escala numérica,
ecuaciones del circuito y del flujo). Zonas seguras 9:16: libres
los 180 px superiores, los 320 px inferiores y 130 px del borde
derecho inferior. Título 60–72 px, dato principal 48–56 px.

## Entrega

- `python -m pytest tests/ -q` (o el layout de tests del repo)
  en verde; ampliar los tests: duración 45,0 s, 1080×1920,
  30 fps, pista de audio presente, sin panel de código al
  inicio, logo v2 presente en fotogramas, pastilla de
  herramienta bajo cabecera, tarjeta final solo al final y con
  fondo vino. Toda función nueva o tocada lleva docstring en
  español (qué hace, parámetros, qué devuelve, supuestos y
  casos límite).
- Actualizar README.md (versión v1.1.0, estructura nueva,
  música CC0) y `docs/modelo.md` / `docs/verificacion.md`
  (números iguales, verificación nueva).
- Actualizar Graphify si el grafo del repo existe (sin
  etiquetar: la llave Gemini está vacía, no intentarlo).
- Commit en `dev` y push a `origin/dev`. El vídeo final es
  `video/palanca-solenoide-v110-9x16.mp4` (o la ruta de salida
  del repo con nombre v110).
- Al terminar, escribir un informe con HEAD, tests, md5 del
  vídeo, duración medida con ffprobe y los números medidos.
- Si aparece un aviso de control de riesgo de ejecución:
  DETENERSE, no reintentarlo, y dejar constancia en el informe.
