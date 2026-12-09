# Graph Report - palanca-solenoide  (2026-12-09)

## Corpus Check
- 8 files · ~11,357 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 1, .log 1, .out 1)

## Summary
- 167 nodes · 362 edges · 10 communities (9 shown, 1 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 9 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a3ca3636`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- palanca.py
- verificacion.md
- render.py
- test_palanca.py
- linea
- fotograma
- SPEC — palanca-solenoide v1.1.0 (RE-RENDER)
- preparar_contexto
- indicadores
- musica

## God Nodes (most connected - your core abstractions)
1. `fotograma()` - 17 edges
2. `mecanismo()` - 16 edges
3. `indicadores()` - 16 edges
4. `rotulo()` - 13 edges
5. `fuente()` - 12 edges
6. `Modelo` - 11 edges
7. `medir()` - 11 edges
8. `_escena_nucleo()` - 11 edges
9. `simular()` - 10 edges
10. `preparar_contexto()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `Física y números medidos (NO cambian, NO re-medir)` --references--> `fuente()`  [INFERRED]
  SPEC.md → palanca.py
- `Física y números medidos (NO cambian, NO re-medir)` --references--> `medir()`  [INFERRED]
  SPEC.md → palanca.py
- `Física y números medidos (NO cambian, NO re-medir)` --references--> `flujo()`  [INFERRED]
  SPEC.md → palanca.py
- `test_circuito()` --calls--> `flujo()`  [EXTRACTED]
  tests/test_palanca.py → palanca.py
- `test_flujo()` --calls--> `flujo()`  [EXTRACTED]
  tests/test_palanca.py → palanca.py

## Import Cycles
- None detected.

## Communities (10 total, 1 thin omitted)

### Community 0 - "palanca.py"
Cohesion: 0.16
Nodes (7): derivada(), flujo(), geometria(), pico_negativo(), simular(), tope(), Física y números medidos (NO cambian, NO re-medir)

### Community 1 - "verificacion.md"
Cohesion: 0.18
Nodes (10): Balance y mediciones, Modelo de la palanca con solenoide, Parámetros y estado inicial, Palanca y solenoide (v1.1.0), 1. Magnitudes físicas medidas (sin cambios respecto a v1.0.0), 2. Verificación audiovisual y de marca (§2.3), Verificación · palanca-solenoide v1.1.0, Créditos y música (+2 more)

### Community 2 - "render.py"
Cohesion: 0.10
Nodes (7): ancho_texto(), capa_cabecera(), letra(), lineas_nucleo(), logo_v2(), _ruta_montserrat(), _segmentar_texto()

### Community 3 - "test_palanca.py"
Cohesion: 0.10
Nodes (15): energias(), fuente(), medir(), Modelo, test_balance(), test_circuito(), test_contraste_y_veredicto_simulacion_visible(), test_docstrings() (+7 more)

### Community 5 - "linea"
Cohesion: 0.25
Nodes (4): dibujar_onda_v6(), linea(), muelle(), punteada()

### Community 7 - "fotograma"
Cohesion: 0.24
Nodes (5): fotograma(), frame_tarjeta(), renderizar(), test_nucleo_tecnico_codigo_real(), test_tarjeta_final_solo_ultimos_3s()

### Community 8 - "SPEC — palanca-solenoide v1.1.0 (RE-RENDER)"
Cohesion: 0.29
Nodes (6): Decisión sobre la frase del texto de publicación (revisión pedida), Entrega, Esqueleto maestro (45,0 s exactos, 1080×1920, 30 fps, audio AAC), Música, Por qué se re-renderiza (triaje de la v1.0.0, fotogramas leídos 2026-12-09), SPEC — palanca-solenoide v1.1.0 (RE-RENDER)

### Community 10 - "preparar_contexto"
Cohesion: 0.18
Nodes (5): _modelo_polaridad_invertida(), _muestrear_tramos(), preparar_contexto(), contexto_render(), trayectoria()

### Community 12 - "indicadores"
Cohesion: 0.13
Nodes (15): _encabezado_escena(), _escena_cambio(), _escena_contraste(), _escena_gancho(), _escena_nucleo(), _escena_referencia(), _escena_veredicto(), flecha() (+7 more)

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Física y números medidos (NO cambian, NO re-medir)` connect `palanca.py` to `SPEC — palanca-solenoide v1.1.0 (RE-RENDER)`, `test_palanca.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Should `render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09971509971509972 - nodes in this community are weakly interconnected._
- **Why does `SPEC — palanca-solenoide v1.1.0 (RE-RENDER)` connect `SPEC — palanca-solenoide v1.1.0 (RE-RENDER)` to `palanca.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Should `test_palanca.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10476190476190476 - nodes in this community are weakly interconnected._
- **Why does `fotograma()` connect `fotograma` to `render.py`, `test_palanca.py`, `indicadores`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Should `indicadores` be split into smaller, more focused modules?**
  _Cohesion score 0.13118279569892474 - nodes in this community are weakly interconnected._