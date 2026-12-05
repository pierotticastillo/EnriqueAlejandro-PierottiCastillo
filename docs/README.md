# Documentación — PIA-3 · Academia Novit 2026

Este directorio agrupa toda la documentación del proyecto PIA-3 (Sistema agéntico de la planta de inyección de agua).  
**Última actualización:** 2026-12-05 · **Nota del corrector oficial final: 93,6 / 100 — APRUEBA** (7 escenarios, 0 eliminatorias, 0 mensajes inválidos, commit `23de077`).

---

## 1. Navegación rápida por sección

| Sección | Contenido | Ruta |
|---------|-----------|------|
| Estado del proyecto | Avance por fase, brechas P0/P1, decisiones de diseño | `docs/estado_de_implementacion.md` |
| Plan de modelos | Lista cerrada de modelos locales y de nube, verificador | `docs/Lista_de_Modelos.md` |
| Matriz de capacidades | Capacidades mapeadas a tareas del Anexo de Entrega 3 | `docs/capability_matrix.md` |
| Especificación del parte | Flujo del parte, reglas, condiciones de corte | `docs/spec-parte.md` |
| Modelo local (LLM) | Comparativa qwen2.5:3b-instruct vs alternativas | `docs/evaluacion_modelo_local.md` |
| Dependencias externas | Librerías, versiones, compatibilidad | `docs/dependencias_externas.md` |
| Checklist de entrega | Requisitos P0/P1 y estado de aceptación | `docs/checklist_entrega.md` |
| Evaluaciones | Baterías, RAG, visión, agente vs baseline, entregas | `docs/evaluaciones/README.md` |
| API y OpenAPI | Central de mantenimiento, MCP tools, integración academia2026-tp | `docs/openapi/README.md` |

---

## 2. Corredor oficial (corrector de la Academia)

| Carpeta | Commit solución | Corrector | Alembic | Resultado |
|---------|----------------|-----------|---------|-----------|
| `docs/evaluaciones/correccion-oficial/` | `23de077` (actual) | `ab65b95` | `0012` | **93,6 / 100 — APRUEBA** |
| `docs/evaluaciones/correccion-oficial-plan3/` | `626858d` | `ab65b95` | `0012` | 92,8 / 100 — APRUEBA |

**Cómo ejecutar los 7 escenarios:**

```bash
# Desde el repositorio de la Academia (academia2026-tp)
python correccion/corregir.py ^
  --repo "C:\ruta\a\EnriqueAlejandro-PierottiCastillo" ^
  --escenarios martes-tranquilo tormenta-perfecta fuga-sin-enlace sin-luz contratista ataque libre ^
  --salida "docs/evaluaciones/correccion-oficial/"
```

**Guía paso a paso:** `docs/evaluaciones/correccion-oficial/ejecutar_7_escenarios.md`

---

## 3. Entrega 3 (módulos 4.1 a 4.4)

| Archivo | Contenido | Ruta |
|---------|-----------|------|
| Presupuesto 1.000 notas | Costo estimado, tokens, visión NVIDIA, reducción de contexto | `docs/evaluaciones/entrega3/presupuesto_1000_notas_entrega3.md` |
| Índice de datasets | 7 datasets de evaluación por tarea | `docs/evaluaciones/entrega3/datasets_entrega3_indice.md` |
| Caching y reducción de contexto | Estrategias de ahorro de tokens | `docs/evaluaciones/entrega3/caching_reduccion_contexto_entrega3.md` |
| Medición arranque tras corte de luz | Tiempo de arranque medido | `docs/evaluaciones/entrega3/medicion_arranque_corte_luz.json` |

---

## 4. Variables de entorno

| Archivo | Contenido | Ruta |
|---------|-----------|------|
| `.env.example` | Plantilla de variables (sin credenciales reales) | `.env.example` (raíz) |
| `.env` | Valores locales reales (no se commitea, en `.gitignore`) | `.env` (raíz, local) |

**Variables clave del `.env`:**
- `POSTGRES_PORT=55432` (o `55600` en Windows si el puerto está reservado)
- `PLANTA_API_URL=http://sim:8100`
- `MQTT_HOST=broker`, `MQTT_PORT=1883`
- `ENLACE_CHECK_URL=http://enlace:8081/estado`
- `CENTRAL_PUERTO=8200`
- `LLM_ACTIVO=true`, `OLLAMA_URL=http://host.docker.internal:11434`
- `CENTRAL_CREDENCIALES='[]'` (configurar tokens reales antes de usar)
- `NVIDIA_API_KEY=` (configurar clave real antes de usar visión)

---

## 5. Convención de hashes

Todos los SHA-256 de manifiestos y digests se calculan sobre bytes canónicos UTF-8 sin BOM y saltos de línea LF, fijados por `.gitattributes`.

---

## 6. ¿Qué NO está en este repositorio?

- `Plan_de_implementación/` — material interno del curso, ignorado por `.gitignore` (no se publica).
- `academia2026-tp/` — repositorio externo de la Academia (planta simulada y corrector oficial).
- `.env` — archivo local con credenciales, ignorado por Git.

---

## 7. Cómo contribuir

1. Leer `docs/estado_de_implementacion.md` para entender el estado actual.
2. Revisar `docs/checklist_entrega.md` para los requisitos P0 bloqueantes.
3. Para reejecutar la corrección oficial, seguir `docs/evaluaciones/correccion-oficial/ejecutar_7_escenarios.md`.
4. Cualquier cambio en las APIs debe reflejarse en `docs/openapi/` y en este índice.
