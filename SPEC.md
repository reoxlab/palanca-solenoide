# SPEC — palanca-solenoide v1.0.0 (Reox Lab)

Tu trabajo — CONSTRUIR, no verificar. Construye la simulación y el vídeo
vertical de 45 segundos descritos aquí, con tests que pasen, y deja el
código commiteado en la rama `dev` del repo `fpena/palanca-solenoide`
(clonado en `/home/rixuko/palanca-solenoide`). La PUBLICACIÓN (fechas,
redes, textos) la hace el agente principal, no este equipo.

## Origen

Reel de Piston In Motion (@pistoninmotion, Instagram DfORmvZP4AZ,
1 nov 2026, ~20 s, 54,5 mil me gusta, 502 comentarios). Pie: solo
«#physics #physicssimulation #simulation». Sin narración; música «Trim»
de BOAT con licencia — NO usarla. El original es un segundo reel del
mismo creador del dwerk.

## Física

Sistema mecánico-eléctrico acoplado, sin personas. Una palanca M entre
dos masas m₁ (arriba) y m₂ (abajo), unidas por muelles horizontales
k₁, k₂, k₃, k₄ y verticales K₁, K₂, con masas de riel m_r y longitudes
ℓ₁, ℓ₂. A la derecha, un solenoide/bobina L por el que entra un imán
rojo-azul (Φ), conectado a un circuito con fuente de tensión V_s de
onda cuadrada, condensador C y resistencia R, con k_b en la rama
inferior punteada. Gráfica x(t) con una línea horizontal punteada x_b;
barras de energía K, U_k, U_K, U_L, U_C, E. Valores instantáneos en
pantalla: t, x, I.

Ecuaciones del original (en pantalla, simbólicas, sin valores):

- ℒ = ½ (m₁ẋ₁² + Mẋ² + m₂ẋ₂²) + ½ Σᵢ (m_r + m_i) ẏᵢ² + ½ L q̇² + Φ(x) q̇ − V − q²/2C
- V = ½ (k₁+k₂)(x₁−a)² + ½ (k₃+k₄)(x₂−a)² + ½ Σᵢ Kᵢ (yᵢ − Y)², yᵢ = √(ℓᵢ² − (xᵢ − x)²)
- Φ(x) = ½ Φ₀ [1 + tanh((x + d − x_c)/w)], V_s(t+T_b) = V_s(t)
- L q̈ + R q̇ + q/C + Φ′(x) ẋ = V_s(t)
- d/dt ∂_ẋ ℒ − ∂_x ℒ = −k_b (x − x_b)₊ − c_b ẋ [x > x_b]
- E = K + U_k + U_K + U_L + U_C, Ė = V_s q̇ − R q̇² − P_b

El original NO da ningún valor numérico de m, k, K, L, C, R, Φ₀, a, d,
x_c, w, T_b ni x_b, y las barras de energía no llevan escala. Elige
valores sensatos y DOCUMENTA cada uno en `docs/modelo.md` con su
justificación (órdenes de magnitud físicos reales: masas de 0,1 a 1 kg,
muelles de 10 a 100 N/m, L de 0,05 a 0,5 H, C de 10 a 500 µF, R de 1 a
50 Ω, V_s cuadrada de 1 a 12 V, T_b de 0,5 a 2 s). La versión Reox Lab
SÍ pone escala numérica en las barras de energía y valores en vivo de
t, x e I, como el original.

Simulación: integra las ecuaciones de Euler-Lagrange acopladas con el
circuito (el flujo Φ(x) acopla la mecánica con la corriente: la fuerza
sobre la palanca lleva Φ′(x)·q̇ y la ecuación del circuito lleva
Φ′(x)·ẋ). Integrador con tolerancias ajustadas; verifica el balance de
energía Ė = V_s q̇ − R q̇² − P_b con residuo pequeño frente a la energía
total. El tope k_b solo actúa cuando x > x_b (fuera de ahí, fuerza
cero). La fuente V_s es cuadrada y periódica de periodo T_b.

Números que el vídeo debe medir y mostrar (veredicto en pantalla):
máximo de |x| y en qué t ocurre, máximo de |I| y en qué t ocurre,
energía total al final, y el residuo máximo del balance de energía.
La gráfica x(t) debe mostrar oscilaciones con signo variable como en
el original, y el imán debe entrar y salir de la bobina visiblemente.

## Vídeo (45 s, 9:16, 1080×1920, 30 fps, h264 + AAC)

- 0–12 s: panel de código con desplazamiento por TODO el archivo
  fuente real (`palanca.py`, completo, no solo unas líneas), legible.
- Mecanismo GRANDE que llena el cuadro: palanca, masas, muelles,
  solenoide con el imán, circuito RLC, gráfica x(t) en vivo y barras
  de energía con escala numérica en vivo. Valores t, x, I en vivo.
- Franja de ecuaciones con la del circuito y la del flujo.
- Tarjeta de veredicto con los máximos medidos de |x| e |I|.
- Crédito en pantalla: «Simulado con Python».
- Tarjeta de suscripción SOLO al final: lema «Ciencia y tecnología
  sin humo» + @reoxlab. Símbolo v6 (onda dorada) DIBUJADO por código,
  no pegado como imagen.
- Música de fondo sintetizada por osciladores, dedicada a CC0 1.0,
  documentada en el README (composición propia, sin material con
  licencia).
- Todo en español y sistema métrico. Marca Reox Lab: vino #80001E,
  dorado #CCA757, carbón #131315, Montserrat.

## Tests (pytest, todos en verde)

- Flujo Φ(x): tiende a 0 lejos a un lado y a Φ₀ al otro; Φ′(x) con
  máximo en x_c; simetría de la tanh.
- Tope k_b: fuerza cero cuando x ≤ x_b; fuerza −k_b(x−x_b) − c_bẋ
  cuando x > x_b.
- Circuito: residuo de L q̈ + R q̇ + q/C + Φ′(x)ẋ − V_s(t) pequeño
  en la trayectoria integrada.
- Balance de energía: residuo de Ė − (V_s q̇ − R q̇² − P_b) pequeño
  frente a la energía total.
- Vídeo: 45,0 s, 1080×1920, 30 fps, con pista de audio real.
- El código fuente tiene docstring en español en cada función (qué
  hace, parámetros, qué devuelve, lo no obvio).

## Entregables

- `palanca.py`, `render.py`, `requirements.txt`, `tests/`,
  `video/palanca-solenoide-9x16.mp4` (45,0 s), `docs/modelo.md`
  (parámetros elegidos con justificación + números medidos),
  `docs/nota-obsidian.md`, `README.md` (música CC0, crédito,
  desviaciones honestas si las hay).
- Graphify local en `graphify-out/` (nunca en la nube, nunca en
  esta VM como relevo) y nota Obsidian.
- Commit en `dev` con mensaje claro y push a `origin/dev`.
  Si el push falla por el sandbox de Codex (git remoto), déjalo
  anotado en el log: el agente principal lo pushea a mano.
