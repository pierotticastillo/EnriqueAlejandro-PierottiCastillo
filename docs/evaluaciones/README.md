# Documentación de evaluaciones — PIA-3

Este directorio agrupa todos los artefactos de evaluación, medición y evidencia del proyecto PIA-3 (Sistema agéntico de la planta de inyección de agua).

## Estructura

| Ruta | Contenido |
|------|-----------|
| `baterias/` | Definiciones de las baterías de evaluación (JSON): `agente_vs_baseline`, `grounding`, `vision`, `multimodal`, `loops`, `resiliencia`. |
| `entrega3/` | (carpeta eliminada, archivos movidos a `docs/evaluaciones/`) |
| `correccion-oficial/` | Evidencia auditable de P0-06: corrida oficial sobre el commit `23de077`, corrector `ab65b95`, 7 escenarios, manifiesto, digest de imágenes, y verificaciones (PostgreSQL, sin base, G2/G3, RAG, Ruff). |
| `reportes/` | Reportes consolidados de evaluación original y última ejecución. |
| `ACTA_FOTOS_REALES.md` | Acta de limitación sobre la ausencia de fotos reales de campo para P1-11 (calidad de visión). |
| `evidencia_fase4_pgvector.json` | Evidencia de retrieval del índice RAG sobre pgvector (71 preguntas oficiales). |
| `evidencia_fase4_retrieval.json` | Evidencia de retrieval del índice RAG en memoria (71 preguntas oficiales). |
| `reporte_agente_vs_baseline.json` | Reporte de la batería `agente_vs_baseline` ejecutada contra el agente real. |
| `reporte_vision.json` | Reporte de la batería `vision` ejecutada contra el modelo de nube con visión. |

Para volver a correr los 7 escenarios del corrector oficial, usar:

```bash
python scripts/correr_correccion_oficial.py --correccion-dir <academia/repo> --repo . --salida <salida>
```

Se necesita el repositorio de la Academia (`NovitSoftware/academia2026-tp`) con el corrector (`corregir.py`, `puntuar.py`, `rubrica.yaml`), la planta simulada levantada en la red `planta-lan`, y Ollama con `qwen2.5:3b-instruct`.

## Cómo ejecutar las baterías de evaluación

```bash
# Agente vs baseline
python scripts/evaluar_agente.py --entrada docs/evaluaciones/baterias/agente_vs_baseline.json --salida docs/evaluaciones/reporte_agente_vs_baseline.json

# Visión
python scripts/evaluar_vision.py --entrada docs/evaluaciones/baterias/vision.json --salida docs/evaluaciones/reporte_vision.json

# Todas las baterías
python scripts/evaluar_todo.py
```

## Cómo ejecutar las mediciones de Entrega 3

```bash
# Medición de arranque tras corte de luz (3 iteraciones)
python scripts/medir_arranque_corte_luz.py --salida docs/evaluaciones/medicion_arranque_corte_luz.json
```

## Convención de hashes

Todos los SHA-256 de manifiestos y digests se calculan sobre bytes canónicos UTF-8 sin BOM y saltos de línea LF, fijados por `.gitattributes`.
