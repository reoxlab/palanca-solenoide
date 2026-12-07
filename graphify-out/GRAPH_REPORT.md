# Graph Report - palanca-solenoide  (2026-12-06)

## Corpus Check
- 7 files · ~5,085 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .ini 1)

## Summary
- 106 nodes · 209 edges · 15 communities (8 shown, 7 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- palanca.py
- modelo.md
- render.py
- test_palanca.py
- rotulo
- mecanismo
- numpy
- renderizar
- SPEC — palanca-solenoide v1.0.0 (Reox Lab)
- fuente
- simular
- test_docstrings
- indicadores
- Modelo
- musica

## God Nodes (most connected - your core abstractions)
1. `renderizar()` - 14 edges
2. `mecanismo()` - 11 edges
3. `Modelo` - 11 edges
4. `indicadores()` - 10 edges
5. `fuente()` - 10 edges
6. `rotulo()` - 9 edges
7. `energias()` - 9 edges
8. `medir()` - 9 edges
9. `simular()` - 9 edges
10. `linea()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `test_balance()` --calls--> `Modelo`  [EXTRACTED]
  tests/test_palanca.py → palanca.py
- `test_circuito()` --calls--> `Modelo`  [EXTRACTED]
  tests/test_palanca.py → palanca.py
- `test_flujo()` --calls--> `Modelo`  [EXTRACTED]
  tests/test_palanca.py → palanca.py
- `test_fuente()` --calls--> `Modelo`  [EXTRACTED]
  tests/test_palanca.py → palanca.py
- `test_tope()` --calls--> `Modelo`  [EXTRACTED]
  tests/test_palanca.py → palanca.py

## Import Cycles
- None detected.

## Communities (15 total, 7 thin omitted)

### Community 0 - "palanca.py"
Cohesion: 0.19
Nodes (4): energias(), geometria(), medir(), pico_negativo()

### Community 1 - "modelo.md"
Cohesion: 0.22
Nodes (7): Balance y mediciones, Modelo de la palanca con solenoide, Parámetros y estado inicial, Palanca y solenoide, Créditos, Palanca y solenoide · Reox Lab, Reproducir

### Community 3 - "test_palanca.py"
Cohesion: 0.25
Nodes (3): tope(), test_tope(), test_video()

### Community 4 - "rotulo"
Cohesion: 0.27
Nodes (5): cabecera(), codigo(), panel(), rotulo(), veredicto()

### Community 5 - "mecanismo"
Cohesion: 0.32
Nodes (4): linea(), mecanismo(), muelle(), punteada()

### Community 6 - "numpy"
Cohesion: 0.31
Nodes (4): derivada(), flujo(), test_circuito(), test_flujo()

### Community 8 - "SPEC — palanca-solenoide v1.0.0 (Reox Lab)"
Cohesion: 0.29
Nodes (6): Entregables, Física, Origen, SPEC — palanca-solenoide v1.0.0 (Reox Lab), Tests (pytest, todos en verde), Vídeo (45 s, 9:16, 1080×1920, 30 fps, h264 + AAC)

### Community 9 - "fuente"
Cohesion: 0.33
Nodes (3): fuente(), test_balance(), test_fuente()

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Modelo` connect `Modelo` to `palanca.py`, `render.py`, `test_palanca.py`, `numpy`, `renderizar`, `fuente`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Why does `renderizar()` connect `renderizar` to `palanca.py`, `render.py`, `rotulo`, `mecanismo`, `numpy`, `simular`, `indicadores`, `Modelo`, `musica`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `simular()` connect `simular` to `palanca.py`, `render.py`, `test_palanca.py`, `numpy`, `renderizar`, `fuente`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._