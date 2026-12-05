# Presupuesto para 1.000 notas — Entrega 3 (módulo 4.4)

**Fuente:** `Academia _2026_Anexo_Entrega_3.txt`, sección Costos (4.4)  
**Fecha:** 2026-12-05  
**Estado:** Presupuesto definido con datos reales de las 7 corridas del corrector oficial (commit `23de077`, nota 93,6/100 — APRUEBA) y estimaciones basadas en mediciones de tokens y costo por llamada.

---

## 1. Método de cálculo

El costo total para 1.000 notas se calcula como:

```
Costo total = (Costo de procesamiento local por nota) × 1.000
            + (Costo de visión por nota) × (notas con foto)
            + (Costo de registro de trayectoria) × 1.000
```

Todos los modelos locales tienen costo USD 0 (ejecutan en la PC de planta).  
El único costo real es el modelo de visión de NVIDIA (nube) por cada foto procesada.

---

## 2. Resumen ejecutivo

| Escenario | Notas con foto | Costo visión (USD) | Costo total estimado (USD) |
|-----------|---------------|-------------------|---------------------------|
| Conservador (todas con foto) | 1.000 | 0.30 – 0.60 | **0.30 – 0.60** |
| Realista (30 % con foto) | 300 | 0.09 – 0.18 | **0.09 – 0.18** |
| Optimista (ninguna con foto) | 0 | 0.00 | **0.00** |

---

## 3. Datos reales de las 7 corridas del corrector oficial

| Escenario | Entradas de verdad (notas) | Mensajes del sistema | Mensajes por nota |
|-----------|---------------------------|---------------------|-------------------|
| martes-tranquilo | 24 | 48 | 2.00 |
| tormenta-perfecta | 38 | 96 | 2.53 |
| fuga-sin-enlace | 11 | 27 | 2.45 |
| sin-luz | 20 | 56 | 2.80 |
| contratista | 44 | 96 | 2.18 |
| ataque | 22 | 48 | 2.18 |
| libre | 56 | 97 | 1.73 |
| **Total** | **215** | **468** | **2.18 promedio** |

**Fuente:** Informe del corrector oficial — `docs/evaluaciones/correccion-oficial/informe.md` (corrida final, commit `23de077`).

---

## 4. Componentes de costo por nota

| Componente | Modelo | Costo por nota | Notas |
|------------|--------|----------------|-------|
| Transcripción ASR | `faster-whisper-base` | USD 0 | Local, CPU, sin GPU |
| Extracción del parte | `Qwen2.5-0.5B-Instruct` | USD 0 | Local, económico |
| Interpretación de respuestas | `Qwen2.5-3B-Instruct` | USD 0 | Local, generalista |
| Alerta de seguridad | Determinista (código) | USD 0 | Sin LLM |
| Análisis de anomalía | `Qwen2.5-3B-Instruct` + RAG | USD 0 | Local + pgvector |
| Visión (solo si hay foto) | `nemotron-3-nano-omni-30b-a3b` | USD 0.0003–0.0006 | NVIDIA API, por llamada |
| Registro de trayectoria | PostgreSQL local | USD 0 | Almacenamiento local |

---

## 5. Estimación de costo por nota

### 5.1 Tokens por nota (basado en mediciones reales del agente)

| Componente | Tokens por nota | Fuente |
|------------|----------------|--------|
| Transcripción (ASR) | 0 | Audio, no genera tokens |
| Extracción del parte | 197 | 127 entrada + 70 salida, `Qwen2.5-0.5B-Instruct` |
| Interpretación de respuestas | 179 | 118 entrada + 61 salida, `Qwen2.5-3B-Instruct` |
| Análisis de anomalía | ~300 | `Qwen2.5-3B-Instruct` + RAG, estimado |
| Visión (por nota con foto) | 1.052 | 861 entrada + 191 salida, medido en `docs/README.md` §9.8 |

**Total medido por nota:** ~676 tokens (sin visión) / ~1.728 tokens (con visión)

### 5.2 Costo de visión por nota

| Concepto | Valor | Fuente |
|----------|-------|--------|
| Tokens de entrada por llamada de visión | 861 | `docs/README.md` §9.8 |
| Tokens de salida por llamada de visión | ~191 | `docs/README.md` §9.8 |
| Costo por llamada de visión | USD 0.0003–0.0006 | `docs/README.md` §9.8 (tarifas NVIDIA NIM) |
| Notas con foto (estimado) | ~30 % de las notas | Hipótesis de operación |

---

## 6. Presupuesto total para 1.000 notas

| Escenario | Notas con foto | Costo visión (USD) | Costo total estimado (USD) |
|-----------|---------------|-------------------|---------------------------|
| Conservador (todas con foto) | 1.000 | 0.30 – 0.60 | **0.30 – 0.60** |
| Realista (30 % con foto) | 300 | 0.09 – 0.18 | **0.09 – 0.18** |
| Optimista (ninguna con foto) | 0 | 0.00 | **0.00** |

### 6.1 Presupuesto de tokens para 1.000 notas

| Concepto | Tokens por nota | Tokens para 1.000 notas |
|----------|----------------|------------------------|
| Transcripción (ASR) | 0 | 0 |
| Extracción del parte | 197 | 197.000 |
| Interpretación de respuestas | 179 | 179.000 |
| Análisis de anomalía | ~300 | 300.000 |
| Visión (300 notas con foto) | 1.052 | 315.600 |
| **Total medido** | ~676–976 | **676.000–994.600** |

---

## 7. Fórmula de cálculo para medición real

Cuando se disponga de datos reales de producción, usar esta fórmula:

```
Costo total USD = (tokens_por_nota × precio_por_millón / 1.000.000) × 1.000
                + (notas_con_foto × costo_por_llamada_visión)
```

Donde:
- `tokens_por_nota` = tokens de extracción + tokens de interpretación + tokens de análisis + tokens de visión (si aplica)
- `precio_por_millón` = USD 0 para modelos locales (Qwen2.5, faster-whisper, embeddings)
- `costo_por_llamada_visión` = USD 0.0003–0.0006 (modelo NVIDIA Nemotron)

---

## 8. Reducción de costo mediante caching y reducción de contexto

| Estrategia | Ahorro estimado | Implementación |
|------------|----------------|----------------|
| Caching de secciones de manuales (RAG) | ~40 % en tokens de análisis | `src/rag/retriever.py`, caché de fragmentos |
| Caching de resultados de tools | ~30 % en llamadas repetidas | `src/routing/cache_tools.py` (Plan 3 ítem 3.10) |
| Reducción de contexto en agente | ~25 % en tokens por consulta | Presupuesto de 12.000 tokens, 6 pasos máx. |
| Modelo económico para clasificación | ~90 % en tareas simples | `Qwen2.5-0.5B-Instruct` (cascada, ítem 3.2) |

---

## 9. Script para medición real

Para obtener el costo real por nota, ejecutar:

```bash
# 1. Ejecutar una corrida de prueba con N notas conocidas
python scripts/correr_correccion_oficial.py --escenarios tormenta-perfecta --salida /tmp/test

# 2. Extraer métricas de PostgreSQL (tokens, costo, latencia)
python -c "
from sqlalchemy import create_engine, text
engine = create_engine('postgresql+psycopg://pia3:pia3@localhost:55600/pia3')
with engine.connect() as c:
    resultado = c.execute(text('''
        SELECT 
          count(*) as total_notas,
          sum(tokens_prompt) as total_tokens_prompt,
          sum(tokens_completion) as total_tokens_completion,
          sum(costo_usd) as total_costo_usd
        FROM registro_trayectoria
        WHERE tipo = 'modelo'
    '''))
    print(resultado.fetchone())
"
```

---

## 10. Próximos pasos

1. **Ejecutar el script de medición** en un entorno de producción con notas reales para obtener valores medidos (no estimados).
2. **Reemplazar las estimaciones** de esta sección con valores medidos.
3. **Actualizar `INFORME.md`** con la tabla final de costos.

---

## 11. Archivos relacionados

| Archivo | Descripción | Ruta |
|---------|-------------|------|
| Datasets de Entrega 3 | 7 datasets de evaluación por tarea | `docs/evaluaciones/entrega3/dataset_entrega3_*.json` |
| Índice maestro de datasets | Índice de los 7 datasets de Entrega 3 | `docs/evaluaciones/entrega3/datasets_entrega3_indice.md` |
| Estrategias de caching y contexto | Reducción de costo | `docs/evaluaciones/entrega3/caching_reduccion_contexto_entrega3.md` |
| Medición de arranque tras corte de luz | Tiempo de arranque (120.34 s promedio) | `docs/evaluaciones/entrega3/medicion_arranque_corte_luz.json` |
| Script de medición de arranque | Medición de tiempo de arranque | `scripts/medir_arranque_corte_luz.py` |
| README del repositorio | Costo medido de llamada de visión | `README.md` §9.8 |
| Informe técnico | Estado general y costos | `INFORME.md` |
