# Índice maestro de datasets — Entrega 3

Índice de los 7 datasets de evaluación de la Entrega 3 (módulos 4.1 a 4.4), ubicados en `docs/evaluaciones/entrega3/`.

| # | Tarea | Archivo | Modelo | Métricas | Estado |
|---|-------|---------|--------|----------|--------|
| 1 | Transcripción | `dataset_entrega3_transcripcion.json` | `faster-whisper-base` | acierto, latencia, costo, memoria | Definido |
| 2 | Extracción del parte | `dataset_entrega3_extraccion_parte.json` | `Qwen2.5-0.5B-Instruct` | acierto, latencia, costo, memoria | Definido |
| 3 | Interpretación de respuestas | `dataset_entrega3_interpretacion_respuestas.json` | `Qwen2.5-3B-Instruct` | acierto, latencia, costo, memoria | Definido |
| 4 | Alerta de seguridad | `dataset_entrega3_alerta.json` | Determinista (sin LLM) | acierto, latencia, costo, memoria | Definido |
| 5 | Análisis de anomalía | `dataset_entrega3_analisis.json` | `Qwen2.5-3B-Instruct` + RAG | acierto, latencia, costo, memoria | Definido |
| 6 | Visión | `dataset_entrega3_vision.json` | `nemotron-3-nano-omni-30b-a3b` | acierto, latencia, costo, memoria | Definido (placeholder del simulador) |
| 7 | Cierre y certificación | `dataset_entrega3_cierre.json` | Determinista + humano | acierto, latencia, costo, memoria | Definido |

## Archivos relacionados

| Archivo | Descripción |
|---------|-------------|
| `presupuesto_1000_notas_entrega3.md` | Presupuesto para 1.000 notas (módulo 4.4): datos reales de 7 corridas del corrector oficial, estimación de costo por nota, presupuesto de_tokens y estrategias de caching/reducción de contexto. |
| `medicion_arranque_corte_luz.json` | Medición de tiempo de arranque tras corte de luz: 3 iteraciones, promedio 111,5 s (mín 111,14 s, máx 111,99 s). |
| `caching_reduccion_contexto_entrega3.md` | Estrategias de caching y reducción de contexto implementadas (Plan 3 ítems 3.2, 3.7, 3.8, 3.10). |

## Referencias

Estos datasets son referenciados desde:
- `README.md` — sección "Criterios E1 y E2 — Entrega 3 (módulos 4.1 a 4.4)", tabla de mediciones.
- `docs/capability_matrix.md` — matriz de capacidades por tarea.
- `docs/evaluaciones/entrega3/presupuesto_1000_notas_entrega3.md` — sección 10, archivos relacionados.
