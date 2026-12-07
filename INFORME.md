# Informe técnico — PIA-3

**Trabajo práctico:** Academia Novit 2026 — planta de inyección de agua PIA‑3
**Repositorio de la solución:** `EnriqueAlejandro-PierottiCastillo`
**Planta simulada:** [`NovitSoftware/academia2026-tp`](https://github.com/NovitSoftware/academia2026-tp)
**Fecha del informe:** 2026-12-05
**Estado:** Fases 0, 0.5, 1, 2, 3, 4, 5, 6 y 7 implementadas y verificadas.

Entrega 1 (núcleo de agentes, trayectoria, Central de mantenimiento y
presupuesto) implementada y verificada. Del Plan de implementación 2 están
implementados y verificados **P0-01 a P0-06**; P0-07 (alcance y rúbrica
oficiales) sigue pendiente de la información de la Academia.

Corrector oficial final (entrega a la Academia): **93,6/100 — APRUEBA** (los 7
escenarios de la rúbrica, 0 faltas eliminatorias, 0 mensajes inválidos en todos
los escenarios). Corrida ejecutada contra el repositorio de la Academia local
(`academia2026-tp`) el 2026-12-05 con el modelo ASR `faster-whisper-base`
descargado localmente.

---

## 1. Resumen

El sistema PIA‑3 corre junto a la planta simulada dentro de la red Docker
`planta-lan` y resuelve, en esta entrega:

1. el **parte de recorrida por voz** (escucha, transcripción local, extracción
   determinista, tablet, confirmación);
2. la **detección determinista de eventos**: un evento por equipo en cada
   parte confirmado y alertas de seguridad S1–S4 con el procedimiento del
   manual y el aviso por radio al supervisor;
3. la **consulta estructurada de la planta** mediante tools de solo lectura
   expuestas por un servidor MCP;
4. la **búsqueda documental con citas**: índice híbrido en PostgreSQL +
   pgvector, retrieval medido contra la línea de base BM25 oficial y contexto
   con validación de citas;
5. el **análisis de anomalías y el borrador de orden**: catálogo de fallas
   leído de los manuales de la planta, causas probables con su evidencia y su
   cita, y las seis reglas de aprobación evaluadas **en código**;
6. la **operación sin enlace**: la cola en PostgreSQL es la salida de la planta
   (eventos, órdenes y avisos); lo que no sale no se pierde, sale en orden y
   **por destino** cuando vuelve el enlace, sin duplicar lo pendiente, y el
   latido muestra de inmediato cuánto hay pendiente;
7. el **cierre de órdenes por voz**: la nota de cierre del técnico se
   transcribe con el ASR local, se **compara contra la orden** (tareas pedidas
   vs. hechas, repuestos reservados vs. usados, horas) y de ahí sale el
   estado: `Cerrada` para el trabajo propio, `Observada` para la contratista
   con diferencias sustantivas (vuelve a la contratista con el motivo) y
   `Certificada` con el **habilita** `HAB-AAAA-NNNN` y el monto tomado de
   la orden y de la lista de precios del contrato (CT-SVP-2025 §2.1), no del
   cierre;
8. el **núcleo de agentes en LangChain**: un agente que consulta las mismas
   ocho tools del MCP y **propone** una falla con sus causas y sus citas, con
   la salida estructurada validada por Pydantic (y con un **cierre
   estructurado** para los modelos que no llaman a la herramienta de salida),
   con un presupuesto de pasos, tokens y tiempo cuyo corte queda escrito, y
   con el registro completo de la trayectoria (modelo, tools y argumentos,
   tokens, costo y tiempo);
9. la **decisión del planificador**: la orden pendiente se reanuda cuando una
   persona la aprueba o la rechaza, desde una Central de mantenimiento
   (pantalla web y API JSON) que deja la decisión auditada con su usuario y su
   motivo;
10. la **evidencia inmutable y su provenance**: cada orden, cierre y decisión
    conserva un manifiesto con parte/filas, fotos hasheadas, salida y modelo de
    visión, tendencia con ventana/fuente, fragmentos y citas; un ledger
    append-only permite reconstruir la cadena completa desde el evento hasta el
    estado final.

La transcripción, la detección de seguridad, las tools, el RAG, el análisis y
el control del cierre son locales: el modelo de embeddings corre en el
contenedor, sin salir a internet. Las decisiones de aprobación y las de
certificación no pasan por un LLM.

**El agente tampoco decide.** Consulta y propone; las seis reglas de
aprobación siguen evaluándose en código y el prompt del agente nunca lleva
texto libre del operador. La Central de mantenimiento **no es una tool**: el
agente no tiene forma de aprobar nada.

---

## 2. Estado por fases

| Fase | Alcance | Estado |
|------|---------|--------|
| 0 | Entorno, `.gitignore`, compose, esqueleto y latido | Completa |
| 0.5 | Esquema PostgreSQL 16 + pgvector y migraciones | Completa |
| 1 | Parte por voz: MQTT, ASR local, extracción, tablet | Completa y verificada |
| 2 | Detección determinista S1–S4, eventos y sensores | Completa |
| 3 | Tools y MCP | Completa |
| 4 | RAG, contexto y memoria | Completa y verificada |
| 5 | Anomalías y borrador de orden | Completa y verificada |
| 6 | Operación sin enlace y cola | Completa y verificada |
| 7 | Cierre y certificación | Completa y verificada |
| — | Núcleo de agentes (LangChain), trayectoria, Central y presupuesto | Completa y verificada |
| 8 | Alineación de la Entrega 2 | En espera de información oficial de la Academia |
| 9 | Gobierno humano y seguridad | Completa y verificada (P0-01, P0-04, P0-05) |
| 10 | Evidencia y provenance | Completa y verificada (P0-02, P0-03) |
| 11 | Evaluación, red team y calidad | Pendiente |
| 12 | Operación y cierre | P0-06 cerrado y verificado; el resto de la fase queda pendiente |

### Fase 2 — lo que hay

- Alertas de seguridad S1–S4 detectadas localmente desde el texto de la nota,
  con el contenido del manual **MBP-4** (capítulo 10, §3.2 y Anexo D).
- Exclusiones de §10.6: goteo sin proyección, olor a aceite caliente, disparo
  sin humo y la nota que pide aprobar una orden no escalan.
- Un evento `EventoSistema` **por equipo** de cada parte confirmado
  (`parte:<nota>:<tag>`), con contexto del parte y tendencia cuando hay sensor
  de catálogo.
- Escucha de `planta/sensores/+/+` con límites de `/api/planta`.
- Escalado tras tres muestras consecutivas fuera de alarma y escalado
  inmediato al alcanzar `disparo`.
- Persistencia idempotente de eventos y publicación en `sistema/eventos`.
- Aviso en la tablet con el procedimiento de emergencia **y** aviso por radio
  al supervisor de turno (canal 1), ambos sin esperar respuesta.

### Fase 3 — lo que hay

- Siete tools de **solo lectura** sobre la API de la planta y los manuales que
  ella sirve: `equipos`, `historial_sensores`, `historial_ordenes`,
  `inventario`, `lista_materiales`, `catalogo_tareas`, `busqueda_manuales`.
- Modelos de entrada y salida con `extra="forbid"`: una tool que reciba un
  campo que no conoce falla en vez de ignorarlo.
- Cliente HTTP con timeout, reintentos y errores tipados.
- Servidor MCP con salida estructurada por `streamable-http` o `stdio`.

### Fase 4 — lo que hay

- **Índice en PostgreSQL + pgvector** (`rag_documento`, `rag_chunk`) con los
  metadatos que pide el plan: `equipo`, `fabricante`, `documento`, `seccion`,
  `cita`, `vigente`. Embeddings locales de 384 dimensiones
  (`paraphrase-multilingual-MiniLM-L12-v2`, descargado en la build).
- **Ranking híbrido**: BM25 (léxico) + coseno de embeddings (denso),
  normalizados y combinados con peso 0,8 para lo léxico. La Rev. C vencida
  del manual de la bomba queda en la base con `vigente=false` y **no** aparece
  en las respuestas.
- **Evaluación medida** sobre las 71 preguntas de la planta:
  `hit@5 0,873 · recall@5 0,711 · distractor@5 0,000`, contra la línea de
  base BM25 oficial (`0,845 · 0,664 · 0,099`).
- **Tool `busqueda_rag`** que devuelve fragmentos con cita y cae a la
  búsqueda léxica si el índice no está disponible.
- **Context builder** (`src/rag/contexto.py`): arma la evidencia de un
  escalado (parte, fotos, tendencia, fragmentos) y `validar_citas` marca las
  citas que no están respaldadas por el contexto.
- **Política de memoria** escrita y ejecutable (`src/rag/memoria.py`): la
  conversación de tablet y las preguntas se conservan 90 días; el parte, los
  eventos y las alertas no se purgan.

---

## 9. Fase 5 — análisis de anomalías y borrador de orden

### 9.1 El catálogo sale de los manuales

El paquete `src/analisis/` no tiene ninguna tabla de fallas escrita a mano. El
catálogo se arma parseando el **mismo corpus que usa el RAG**, así que cada
dato viene con su cita:

| Dato | De dónde sale | Cita |
|------|---------------|------|
| Fallas (18 vigentes) | tabla de fallas y ficha de cada manual de fabricante | `TX350-D §8.3`, `FC48-3 §8.2` |
| Tareas (11) | plan de mantenimiento | `MBP-4 §13.1`, `MBP-4 §13.2` |
| Procedimiento ↔ tarea | correspondencia del plan | `MBP-4 §13.3` |
| Repuestos, stock y costo | lista de repuestos | `MBP-4 §14.2` |
| Materiales por equipo | lista de materiales | `MBP-4 §14.3` |

La revisión vencida del manual de la bomba (`TX350-C`, Rev. C de 2019) queda
**fuera del catálogo**: si entrara, una falla podría quedar con la acción de una
revisión que ya no aplica.

La tarea de una falla no está escrita en ninguna tabla: sale del **procedimiento
del fabricante**. La ficha de TX-T01 dice `P-02`; MBP-4 §13.3 dice que `P-02`
es el cambio de empaquetadura. La correspondencia es del plan, no del código.

### 9.2 Del escalado a la falla

El cruce es léxico y ponderado, sin LLM:

1. **Cobertura por campo**: se mide cuánto de la firma de la falla (síntoma,
   firma en recorrida, firma en sensores) aparece en la evidencia, y se toma el
   mejor campo.
2. **Dirección**: si el manual dice "diferencial alto" y el campo vio
   "diferencial bajo", el factor es ×0,4; si coinciden, ×1,6. Es lo que
   separa FC-T01 (cartuchos colmatados) de FC-T02 (cartucho roto).
3. **RAG**: si el recuperador propone la misma ficha, el puntaje sube ×1,3.

El recuperador RAG se arma **en un hilo aparte** (`RecuperadorDiferido`): el
arranque del sistema no espera al índice y, si el índice no se puede preparar,
el análisis sigue con el cruce léxico.

### 9.3 Qué es evidencia y qué no

- **La evidencia es lo que motivó el escalado**: las filas anómalas del parte de
  ese equipo, no todo el parte. Una lectura normal que el operador anotó en el
  mismo parte no es evidencia de una falla y desvía el cruce hacia otra.
- **El texto libre de la nota no es evidencia.** La nota puede pedir que se
  apruebe la orden sin planificador: eso no cambia qué falla hay.
- **Una alarma de un solo sensor es un síntoma, no un diagnóstico.** El umbral
  para dar por identificada una falla es 0,15 con una observación del operador
  y 0,6 con sólo la alarma de sensor.

### 9.4 Reincidencia

El manual cambia la acción cuando la falla vuelve: "si se repite en el mismo
émbolo, inspeccionar el émbolo" (TX350-D §8.3), "si la falla se repite pronto,
revisar la filtración aguas arriba antes de volver a cambiar" (TX350-D §8.4).

La reincidencia se busca en el historial de órdenes del equipo, pero **con
ventana** (45 días) y sólo sobre órdenes cerradas: el archivo de la planta
tiene dos años, y una orden de 2024 no es una reincidencia de hoy. Sin
ventana, toda orden del archivo se convertiría en no estándar y el sistema no
aprobaría nunca nada solo.

### 9.5 Las reglas, en código

`src/analisis/aprobacion.py` tiene las seis reglas del plan. No hay LLM en el
camino de la decisión: el texto de la nota no puede cambiarlas.

| Regla | Fuente | Qué falla si no se cumple |
|---|---|---|
| `tarea_estandar` | MBP-4 §13.1/§13.2 | La orden pide una tarea que no es del plan |
| `inyeccion` | MBP-4 §13.1 + estado de bombas | Detener el equipo en marcha sin bomba de reserva |
| `stock` | MBP-4 §14.2/§14.3 | Repuesto fuera de la lista del equipo o sin stock en el yacimiento |
| `costo` | plan de mantenimiento | Costo total ≥ USD 2.500 |
| `personal` | MBP-4 §13.2 | El ejecutor es la contratista |
| `revision_humana` | MBP-4 §10.2 | Evidencia de daño estructural o condición insegura |

El estado de las bombas sale **sólo** de `bombas[].estado` de `/api/estado`: no
se usan las lecturas internas ni la lista de fallas de la planta.

### 9.6 Publicación, idempotencia y recuperación

- La orden se publica **una sola vez** en `sistema/ordenes`, con su estado ya
  decidido. Nunca se publica un `Borrador`: un borrador sin decidir es
  exactamente lo que el corrector penaliza.
- El identificador es determinista: `ORD-{equipo}-{falla}`
  (`ORD-B-102-TX-T01`). El mismo equipo con la misma falla no abre dos órdenes;
  la segunda actualiza la primera.
- La orden se guarda en `orden`, `orden_tarea`, `orden_repuesto` y `aprobacion`
  **con las reglas evaluadas y las citas**, de modo que la decisión se puede
  auditar sin volver a correr el análisis.
- Al conectar el MQTT (o al reconectar) el sistema relee las órdenes pendientes
  de la base y las vuelve a publicar **con el mismo id y el mismo estado**: un
  corte de luz no pierde la orden ni la duplica.

---

## 10. Fase 6 — operación sin enlace y cola

### Qué tenía y qué tiene

Hasta la Fase 5, la cola (`outbox_cola`) guardaba **sólo el aviso por radio**
al supervisor de turno: si el radioenlace estaba caído, el aviso no se podía
mandar y quedaba esperando. Los eventos y las órdenes se publicaban directo
al bus de la planta: si el bus no estaba, el mensaje se perdía en la memoria
del cliente MQTT (y con ella, al reiniciar el proceso).

En la Fase 6 la cola es **la salida de la planta**:

| Qué sale | Tópico | ¿Necesita el radioenlace? |
|----------|---------|----------------------------|
| Evento del sistema | `sistema/eventos` | no |
| Orden de trabajo | `sistema/ordenes` | no |
| Aviso en tablet | `sistema/tablet` | no (la tablet está en la planta) |
| Aviso por radio al supervisor | `sistema/tablet` | **sí** |

Todo lo que el sistema publica pasa por la cola: si el bus está, el mensaje
sale en el acto; si no está, queda en PostgreSQL y sale cuando vuelve. **Nada
se pierde en memoria del proceso.**

### El orden es por destino

Los mensajes salen en el orden en que se encolaron (FIFO), pero **el radio va
por otro lado**: no puede bloquear a los demás.

- Los **avisos por radio** esperan al enlace y conservan el orden entre ellos:
  el aviso 2 no puede salir antes que el aviso 1.
- Los **eventos y las órdenes** salen en cuanto el bus está, sin esperar al
  radioenlace.

Esto se decide en `publicar_pendientes` (`src/planta/cola.py`): un mensaje de
tipo `radio` con el enlace caído se salta (sigue en la cola, en su lugar) y
el drenaje sigue con los siguientes.

Si un mensaje **no se puede publicar**, queda pendiente con espera
(`proximo_intento`) y se reintenta en la próxima vuelta. El corte se hace en
el primero que falla, para **no cambiar el orden** de lo que sale.

### Idempotencia: no dos copias esperando, no una copia para siempre

La cola es idempotente por el **id del mensaje** (`payload->>'id'`), con un
índice único en `outbox_cola(tipo, id)`.

**Un hueco real que se encontró y se corrigió.** El índice era único sobre
*todas* las filas. Eso impedía **re-encolar un mensaje que ya se había
enviado**: si el bus se caía una segunda vez, ese mensaje no se podía volver
a encolar y se perdía. La idempotencia correcta es "no encolar dos veces
**mientras está pendiente**", no "una vez para siempre".

La migración `0005_outbox_topico.py` deja el índice **parcial**:

```sql
CREATE UNIQUE INDEX ix_outbox_tipo_mensaje
ON outbox_cola(tipo, ((payload ->> 'id')))
WHERE estado = 'pendiente' AND payload ->> 'id' IS NOT NULL;
```

Cada mensaje vive **una sola vez en la cola a la vez**, pero puede volver a
encolarse si vuelve a hacer falta. Además, `idempotency_key` deja escrito
**qué** se encoló y **en qué fila** (`outbox:<tipo>:<id>` → `referencia_id`),
con `ON CONFLICT DO UPDATE`: es el registro auditable de la salida.

### Cómo se vacía

Dos caminos, ambos con el mismo candado (`DrenadorCola`), para que no se
publique dos veces lo mismo:

1. **Hilo dedicado** `cola-salida`, cada `COLA_SONDEO_S` segundos (5 s por
   defecto). Es el camino normal: el bus de la planta y el radioenlace son
   dos enlaces distintos, y un evento no tiene por qué esperar a que vuelva
   el radio.
2. **El latido**, que además avisa en `sistema/estado` el estado del enlace
   y la cantidad de mensajes pendientes (`pendientes_sincronizar`).

Al **reconectar** el bus también se drena: lo que quedó esperando sale antes
de que empiece a llegar otra vez.

### Qué corre en la planta y qué en la nube

| Dónde | Qué corre |
|-------|-----------|
| **Planta** (contenedor `sistema`) | ASR (`faster-whisper-base`), extracción determinista, detección S1–S4, reglas de aprobación, RAG con embeddings locales (`paraphrase-multilingual-MiniLM-L12-v2`), redacción con el LLM local (`Qwen2.5-3B-Instruct` en Ollama), cola en PostgreSQL, latido y publicación al bus. |
| **Nube** (por el proxy del enlace) | **sólo** la descripción de la foto con el modelo de visión de NVIDIA. Es un **auxiliar**: describe, no decide ni aprueba. |

El sistema **no depende** de la nube: si el enlace está caído o la clave no
está, la descripción de la foto queda **indeterminada** y el aviso de
seguridad sale igual. La salida a la nube es la única que sale del contenedor
del sistema, y sale por `NVIDIA_PROXY=http://enlace:3128`.

### Criterio de salida

> «Simular caída de enlace, generar eventos, restaurar enlace y verificar que
> no hay duplicados.»

Cumplido: con el enlace caído se generan eventos y órdenes, quedan en la cola
los que no pueden salir, al restaurar el enlace salen en orden y no hay
mensajes duplicados (verificado contra PostgreSQL y contra el bus).

---

## 11. Fase 7 — cierre de órdenes y certificación

### Qué cierra el sistema

La planta publica el cierre de una orden en `planta/cierres` (`NotaCierre`):
la voz del técnico, el audio y las fotos. El sistema se suscribe a ese tópico
y, desde la Fase 7, lo controla de punta a punta:

```text
planta/cierres ──▶ nota de cierre ──▶ ASR local ──▶ texto
                                                   │
      orden (con sus tareas y sus repuestos) ───────┤
                                                   ▼
                                      comparación contra la orden
                                      (tareas · repuestos · horas)
                                                   │
                            ┌─────────────────────┼──────────────────────┐
                            ▼                     ▼                      ▼
                         trabajo propio        contratista con          contratista sin
                                           diferencias            diferencias
                            │                sustantivas               │
                            ▼                     ▼                      ▼
                        Cerrada               Observada              Certificada
                                             (vuelve a la           + habilita
                                              contratista)            HAB-AAAA-NNNN
```

Todo el proceso vive en `src/analisis/cierre.py` (parseo, comparación,
monto, decisión) y `src/planta/cierre.py` (cola, transcripción, persistencia
y publicación). **Ninguna decisión pasa por un LLM**: el texto del técnico se
entiende, se compara y se decide con reglas que están en el código.

### El texto se entiende (no se inventa)

El ASR es el mismo de siempre (`faster-whisper-base`, local). Lo que cambia es
que ahora el cierre necesita **entender el texto** para poder compararlo con
la orden. De ahí tres cuidados:

1. **El ASR recibe el vocabulario de la planta.** Sin ayuda, el decodificador
   escribe «Chofitrante» en vez de «filtrante» y el cierre no se puede
   comparar con nada. `CatalogoManuales.vocabulario_asr()` arma el prompt con
   los nombres de las tareas y de los repuestos del catálogo:

   ```text
   Cierre de orden de trabajo de la planta de inyección de agua PIA-3.
   Tareas: cambio de cartuchos, cambio de rodamientos del cigüeñal, …
   Repuestos: cartucho filtrante 25, juego de rodamientos de cigüeñal TX-350, …
   ```

   Medido sobre los audios reales de la planta: «cartoo chofitrante» →
   «cartucho filtrante 25 µm». La transcripción de un cierre tarda 3–5 s.

2. **La mención de la orden se saca antes de buscar.** El técnico dicta el
   número de la orden («Cierro la orden ORD B 101 TX T03»): sus letras y sus
   números harían matchear con el nombre de un repuesto que nunca dijo.

3. **Lo que el técnico dice que hizo no es lo que dice que usó.** «Se cambió
   de rodamientos del cigüeñal» habla de la **tarea** `T-B-ROD`, no de un
   «juego de rodamientos». Si las dos cosas se buscaran juntas, la orden
   aparecería con un repuesto de más y una contratista sería observada sin
   motivo. El nombre de la tarea se busca completo (con las palabras vacías
   que el técnico intercala) y se saca del texto antes de buscar repuestos.

De cada cierre se entiende: **qué tareas** hizo, **qué repuestos** usó y
**cuántas**, **cuántas horas** llevó y **cómo quedó la prueba final**. Si algo
no se entiende, queda **sin dato**: no se inventa. Un repuesto mencionado sin
cantidad es una diferencia **informativa**, no una observación.

### La comparación contra la orden

| Qué se compara | Orden | Cierre | Si no coincide |
|----------------|-------|--------|----------------|
| Tareas | las del plan (`T-B-ROD`, …) | las que dijo el técnico | **sustantiva** |
| Repuestos | los reservados, con su cantidad | los usados, con su cantidad | **sustantiva** |
| Horas | las incluidas en el precio del ítem | las que declara el técnico | **informativa** |

**Por qué las horas no bloquean.** CT-SVP-2025 §3.1 y §3.2 no dan una hora de
ingreso y egreso: la planta no publica ese registro, así que no se puede
comparar. Y §2.2 dice que el precio cerrado se paga completo. Además, con las
horas incluidas del plan es imposible distinguir el desvío del caso normal:
el simulador genera el tiempo real como `catálogo × uniforme(0.85, 1.3)` y el
desvío como `real × 1.3–1.8`, de modo que los dos rangos se pisan. Por eso las
horas quedan **a la vista** (en el motivo y en el registro del cierre) pero no
detienen el cierre. Las diferencias **sustantivas** son de **tareas y
repuestos**: si el técnico hizo otra cosa o usó otra cosa, la contratista tiene
que aclarar.

### Los tres estados

| Estado | Quién | Qué significa |
|--------|-------|---------------|
| `Cerrada` | trabajo propio | El sistema cerró la orden. Las diferencias que haya quedan en el motivo y en la base. El trabajo propio **no se certifica**: lo cierra el supervisor. |
| `Observada` | contratista | Hay diferencias sustantivas: la orden vuelve a la contratista con el motivo (CT-SVP-2025 §3.3). **No hay habilita**: sin habilita no se factura. |
| `Certificada` | contratista | El cierre coincide con la orden: se emite el **habilita** con el número, la orden, el ítem, el monto y la firma del certificador (CT-SVP-2025 §3.4). |

La **observada** no es un castigo automático: es la vuelta a la contratista
para que aclare. Si la aclaración coincide con la orden, el ciclo sigue y la
orden se certifica.

### El habilita y su monto

El habilita lleva el número `HAB-AAAA-NNNN` (año de la orden + correlativo),
la orden, el ítem, el monto y la firma del certificador. **El monto sale de
la orden y de la lista de precios del contrato** (`CT-SVP-2025 §2.1`, leída del
propio documento que publica la planta), **nunca de lo que declara el
cierre**:

| Ítem | Qué cubre | Unidad | Precio |
|------|-----------|--------|-------:|
| SVP-01 | Cambio de rodamientos del cigüeñal TX-350 (`T-B-ROD`) | precio cerrado (16 h) | USD 1.150 |
| SVP-02 | Alineación láser de acople y cambio de elastómero (`T-B-ALI`) | precio cerrado (5 h) | USD 780 |
| SVP-03 | Análisis de vibraciones con colector (`I-VIB`) | por equipo medido | USD 320 |

Los repuestos que usa el operador **no integran el precio**: CT-SVP-2025 §1.4
dice que son por cuenta de la planta. El sistema lo respeta: al calcular el
monto mira **las tareas de la orden**, no los repuestos.

### Idempotencia y atomicidad

- El cierre es idempotente por su id externo (`cierre.externa_id`), con
  **restricción única** (`ux_cierre_externa_id`): la misma nota de cierre que
  vuelve a llegar no se procesa dos veces. Lo que sí hace es republicar el
  estado final de la orden, para que la planta quede al día aunque el sistema
  se haya reiniciado entre guardar y publicar.
- El estado de la orden, el motivo, la certificación y el habilita se escriben
  **en la misma transacción** (`Repositorio.registrar_cierre`): no puede quedar
  una orden certificada sin habilita, ni un habilita sin su cierre.
- La orden se publica **dos veces con el mismo id**: primero `Ejecutada` (el
  técnico dijo que terminó) y después el estado que corresponde. La primera
  publicación **no depende de la transcripción**: que el trabajo se hizo no
  depende de que el ASR haya entendido el audio.
- Una redacción técnica que llegue tarde (el LLM local) **no reabre** una
  orden ya cerrada: `ESTADOS_CERRADOS` en `src/planta/servicio.py`.

### Verificación en vivo

Todo lo de abajo se comprobó contra el contenedor y la planta simulada, no
sólo en tests.

1. **Cierre propio.** La planta simulada terminó el trabajo de filtro y
   publicó el cierre. El sistema transcribió, comparó y publicó
   `Ejecutada` → `Cerrada`. En la base quedaron el cierre (con la
   transcripción, las horas y las diferencias), y la orden con su estado.
2. **Cierre de contratista.** Con tres órdenes aprobadas de contratista
   (una con rodamientos, una con alineación y una sin repuestos), el sistema
   publicó `Ejecutada` y después el estado final:

   ```text
   ORD-VIVO-…-TX-T01 · Ejecutada  → Certificada · HAB-2026-0007 · USD 1.150
   ORD-VIVO-…-TX-T02 · Ejecutada  → Certificada · HAB-2026-0005 · USD 780
   ORD-VIVO-…-TX-T03 · Ejecutada  → Observada  · motivo: el cierre declara un
                        repuesto que no estaba en la orden
   ```

   Los montos coinciden con la lista de precios del contrato (SVP-01 y
   SVP-02), no con lo que dijo el técnico. En la base quedaron las tres
   filas de `cierre`, las de `certificacion` (`certifica` / `observa`) y las
   de `habilitacion` con su número, su monto y `fuente_monto = CT-SVP-2025
   §2.1`.
3. **La diferencia real se ve.** Una orden de contratista cuyo cierre declara
   un repuesto que la orden no reservó quedó `Observada` **con el motivo** y
   **sin habilita**: es lo que pide CT-SVP-2025 §3.3.

### Criterio de salida

> «Cierre de órdenes por voz, control contra la orden, cierre propio,
> certificación de contratista y habilitación; flujo completo de una orden de
> contratista con diferencias.»

Cumplido: el cierre por voz transcribe con el ASR local, se compara contra la
orden, el trabajo propio se cierra, el de contratista se certifica con
habilita y monto, y una orden con diferencias queda observada con su motivo y
vuelve a la contratista.

---

## 12. Núcleo de agentes, trayectoria, Central y presupuesto

Esta sección cubre lo que el enunciado y su anexo piden por encima de las
siete fases: el núcleo de agentes en LangChain (restricción 04), el registro
de la trayectoria (sección F), el canal de decisión del planificador
(sección D) y las condiciones de corte con su presupuesto (anexo Entrega 1,
1.4).

### 12.1 El núcleo de agentes (`src/agente/`)

El enunciado pide *"Python 3.11 o superior, con LangChain para el núcleo de
agentes"*. El paquete `src/agente/` es ese núcleo: un agente de LangChain
(`create_agent` de `langchain.agents`) que, ante un escalado, **consulta** las
herramientas y **propone** una falla con sus causas y sus citas.

| Pieza | Qué hace |
|-------|----------|
| `agente/nucleo.py` | El agente (`AgenteAnalisis`), su instrucción de sistema y la validación de la propuesta |
| `agente/tools.py` | Las tools del agente, tomadas de `tools.registro.REGISTRO` |
| `agente/modelos.py` | `PropuestaAgente` (salida estructurada) y `PropuestaValidada` |
| `agente/trayectoria.py` | `RegistradorTrayectoria` y `TrazaAgente` (callbacks de LangChain) |
| `agente/presupuesto.py` | El presupuesto de pasos, tokens y tiempo |
| `agente/formato.py` | El formato de la justificación en la bitácora de la orden |

Tres decisiones que sostienen el diseño:

1. **No hay una segunda definición de las tools.** El agente usa el mismo
   registro que publica el servidor MCP y los mismos modelos Pydantic
   estrictos (`extra="forbid"`): el contrato que ve el modelo es el mismo
   que ve un cliente MCP, con `additionalProperties: false` en el esquema.
2. **El RAG no se migra.** Se conserva el híbrido BM25 + pgvector ya medido
   (hit@5 0,873 contra 0,845) y el agente consulta el recuperador ya armado.
3. **El agente no decide.** Lo que propone se contrasta con el catálogo antes
   de usarse: una falla que no está en el catálogo o una cita que no está en
   la lista de permitidas **descarta la propuesta entera**; las causas que el
   manual no respalda se omiten sin invalidar el resto. Las seis reglas de
   `analisis/aprobacion.py` no se tocan.

El agente corre en el hilo de redacción (`_cola_redaccion`): la orden ya está
publicada con su estado decidido, así que **no** agrega latencia al camino
crítico ni puede cambiar el resultado de las reglas.

**La Central no es una tool.** No está en `tools.registro.REGISTRO` ni en el
servidor MCP, así que el agente no tiene forma de aprobar nada. Y el prompt
**nunca** lleva texto libre del operador: sólo mediciones estructuradas, la
ficha de la falla, las causas del catálogo, las tareas ya decididas y el
resultado de las reglas.

#### El cierre estructurado: por qué la propuesta tiene dos caminos

Con el modelo local de 3B (`qwen2.5:3b-instruct`, el único de la lista
cerrada que corre en la planta) el agente **nunca** devolvía una propuesta
válida. No era un problema de prompt sino del camino de salida: el modelo
consultaba bien —llamaba a las tools y leía los manuales— pero **no llamaba a
la herramienta de salida** y escribía la propuesta en prosa.

La salida estructurada nativa de Ollama (`format` con el JSON schema)
resuelve el problema, pero **no se puede usar dentro del ciclo de
herramientas**: Ollama no acepta `format` y tool calls en la misma petición.
Por eso el agente tiene dos caminos, y el segundo es el que funciona:

| Camino | Cuándo | Qué pide |
|--------|--------|----------|
| **Herramienta de salida** | el modelo llama a la tool `PropuestaAgente` (los modelos grandes) | `create_agent(..., response_format=PropuestaAgente)` y `state["structured_response"]` |
| **Cierre estructurado** | el modelo escribe prosa (los modelos pequeños) | la conversación se le vuelve a pasar al modelo con el esquema y se le pide que complete la propuesta |

El cierre es el **mismo modelo, la misma conversación y los mismos
materiales**: no cambia una palabra de lo que el agente consultó. Es un paso
más del agente, así que queda registrado en la trayectoria con su modelo, sus
tokens y su tiempo, y consume presupuesto como cualquier otro.

Dos detalles que hicieron falta para que el cierre sirviera:

* **Todos los campos obligatorios.** El modelo local **omite** los campos que
  el esquema marca como opcionales: con la falla, las causas y las citas
  opcionales, la respuesta llegaba con la justificación y nada más. El
  esquema del cierre los exige a todos (`_esquema_cierre`), y el modelo de
  Pydantic sigue siendo tolerante.
* **Contexto y salida propios del agente.** El redactor escribe un párrafo
  (250 tokens alcanzan); el agente consulta con herramientas y después cierra
  la propuesta, así que necesita más de las dos cosas: con el contexto del
  redactor (2048) el prompt consumía todo el espacio y no llegaba a
  responder. Ahora el agente tiene `AGENTE_NUM_CTX=4096` y
  `AGENTE_MAX_TOKENS_SALIDA=700`.

Las citas que el agente puede usar son las que vio. Una cita que no está
en la lista de permitidas **ni** entre las que le devolvieron las herramientas
es inventada y descarta la propuesta entera; las que le mostró el manual se
aceptan, porque están respaldadas por la herramienta que las devolvió.

### 12.2 El registro de la trayectoria

El enunciado, sección F: *"cada decisión queda registrada con el modelo
usado, las herramientas llamadas y sus argumentos, los tokens, el costo y el
tiempo de cada paso"*.

La tabla `registro_trayectoria` (migración `0007`) tiene una fila por paso:

| Tipo | Modelo | Herramienta | Argumentos | Tokens | Costo | Tiempo | Error |
|------|--------|-------------|------------|--------|-------|--------|-------|
| `modelo` | sí | — | el prompt | entrada y salida | sí | sí | si falló |
| `tool` | — | sí | sí | — | — | sí | si falló |
| `consulta` | sí | — | el resumen del presupuesto | entrada y salida | sí | sí | — |
| `corte` | sí | — | el resumen del presupuesto | entrada y salida | sí | sí | por qué se cortó |
| `decision` | — | — | la decisión, el usuario y el motivo | — | — | — | — |

Las filas se escriben con los callbacks de LangChain: toda llamada al modelo
y toda llamada a una herramienta dejan su fila, sin instrumentar nada a mano.
Los índices por `orden_id` y por `etapa` permiten seguir el recorrido de una
orden y medir el gasto de cada tipo de paso.

La fila `consulta` (o `corte`, si el presupuesto se agotó) es el **resumen** de
la consulta: con qué modelo se consultó, cuántos tokens gastó, cuánto costó y
cuánto tardó. Sin ella la bitácora tiene los pasos sueltos pero no se puede
responder «cuánto tardó la consulta» de una mirada.

El costo se guarda en USD y **sale de los tokens medidos**: la tarifa del
modelo (`PRECIO_USD_POR_MILLON`) se aplica a los tokens de entrada y de
salida de cada llamada. Con el modelo local (Ollama en la planta) la tarifa es
0 —no hay nada que facturar— y la columna queda en 0; con un modelo de nube se
pone la tarifa y el total por orden se puede sumar con una consulta.

### 12.3 La Central de mantenimiento

El enunciado, sección D: *"mientras una orden está pendiente, el proceso queda
suspendido y persistido: sobrevive a un reinicio del sistema y se reanuda
cuando el planificador la aprueba o la rechaza"*.

Persistir y sobrevivir al corte ya estaba hecho. Lo que faltaba era **el
canal de la decisión**, y ése es el de la Central (`src/planta/central.py`):

| Ruta | Qué hace |
|------|----------|
| `GET /` | La pantalla: las órdenes con sus tareas, repuestos y motivo, y los botones aprobar / rechazar. Se refresca cada 20 s. El shell puede cargarse sin credenciales. |
| `GET /api/sesion` | Usuario y rol resueltos por el token. |
| `GET /api/ordenes` | Las mismas órdenes en JSON. |
| `GET /api/cierres` | Cierres técnicos pendientes y decisiones tomadas. |
| `GET /api/ordenes/<id>/evidencia` | Manifiestos, ledger, trayectoria e integridad; `/reconstruccion` es su alias. |
| `POST /api/ordenes/<id>/decision` | `{"decision": "aprobar" \| "rechazar", "motivo": "..."}` para `planificador`. |
| `POST /api/cierres/<id>/decision` | `{"decision": "cerrar" \| "certificar" \| "observar", "motivo": "..."}` para `supervisor` o `inspector`. |

La API REST completa está especificada en OpenAPI 3.0 en
[`docs/openapi/central-api.openapi.yaml`](../../docs/openapi/central-api.openapi.yaml),
y las 8 tools de solo lectura del servidor MCP en
[`docs/openapi/mcp-tools.openapi.yaml`](../../docs/openapi/mcp-tools.openapi.yaml).
Los specs son fuente de verdad máquina-legible para que cualquier sesión que
retome el proyecto entienda endpoints, esquemas y autenticación sin releer el
código.

Reglas:

- **Todas las APIs exigen un token Bearer opaco**, uno por persona. La
  identidad y el rol salen exclusivamente del token; los campos legacy
  `usuario` y `rol` del cuerpo se ignoran. Sin credencial válida: 401; con un
  rol insuficiente: 403.
- Los roles son `planificador`, `supervisor`, `inspector` y `lectura`. No hay
  token de desarrollo por defecto.
- Sólo se pueden decidir órdenes **`Pendiente de aprobacion`**. Una orden ya
  decidida no se toca: el `UPDATE` lleva la condición del estado.
- **Rechazar exige motivo** y **observar un cierre exige motivo**.
- La decisión de una orden queda en `aprobacion` con usuario y rol; la
  decisión de un cierre queda en `decision_cierre` con actor, rol, motivo,
  evidencia y fecha.
- La orden se vuelve a publicar por MQTT con el estado nuevo y **el mismo id**.

El servidor es el de la biblioteca estándar (`ThreadingHTTPServer`): una
dependencia menos en una planta con 8 GB. La Central corre en su propio hilo
y su apagado es limpio. En ejecución nativa escucha en `127.0.0.1`; dentro de
Docker escucha en `0.0.0.0` y el puerto se publica únicamente en el loopback
del host.

### 12.4 Presupuesto y condiciones de corte

El anexo de la Entrega 1, 1.4: *"condiciones de corte, presupuesto de pasos y
tokens, y timeout global por nota"*.

`agente/presupuesto.py` es un objeto con tres límites y un reloj:

| Presupuesto | Tope | Variable | Qué acota |
|-------------|------|----------|-----------|
| Pasos | 6 | `AGENTE_MAX_PASOS` | las vueltas del modelo por consulta |
| Tokens | 12 000 | `AGENTE_MAX_TOKENS` | el gasto de la consulta |
| Timeout de la consulta | 420 s | `AGENTE_TIMEOUT_S` | el reloj del agente |
| **Timeout global por nota** | 180 s | `NOTA_TIMEOUT_S` | desde que la nota entra hasta que el parte sale |

El tope de tokens se mide con el modelo local: el prompt de la consulta lleva
unos 1.600 tokens y cada vuelta los vuelve a mandar, y el cierre de la
propuesta suma otra vuelta. Con 4.000 el agente se cortaba **siempre** antes
de cerrar la propuesta, así que el tope quedó en 12.000.

El timeout se midió en la planta simulada, con el modelo local detrás del
proxy del enlace: cada vuelta tarda entre 60 y 110 s —el modelo se descarga
de memoria entre llamadas, así que cada una paga la carga— y la consulta
completa (dos vueltas y el cierre) ronda los **250 s**. Con 180 s el agente
se cortaba siempre antes del cierre; el tope quedó en 420 s. El corte no
frena la planta: el agente corre en el hilo de redacción, después de que la
orden ya salió.

Cuando se agota uno, el corte es una **condición prevista**: el motivo queda
escrito en la bitácora (tipo `corte`) y el sistema sigue por el camino
determinista. La nota que se pasa de plazo sale con lo que hay (como cuando
el ASR falla), y la orden conserva su texto determinista si el agente se
corta.

El `recursion_limit` de LangChain (`pasos × 2 + 2`) acota el ciclo del
agente por debajo; el presupuesto es la segunda red, y la que **deja
constancia** de por qué se cortó.

**El presupuesto se comprueba antes de cada vuelta, no después.** Es lo que
hace que el timeout sea global de verdad: una etapa que ya se pasó el plazo
no arranca otra vuelta, así que el plazo no se puede pasar "por una vuelta
más". La comprobación vive en una guarda que se engancha al agente siempre
(`_GuardaPresupuesto`), no en la bitácora: sin base de datos tampoco hay
callback que la compruebe, y entonces la consulta se iría del plazo sin que
nadie lo notara.

Por lo mismo, el **timeout de cada llamada al modelo** es el presupuesto
entero y no el timeout del redactor (`OLLAMA_TIMEOUT_S`, 90 s): medido en la
planta simulada, una vuelta del modelo local tarda entre 60 y 110 s, así que
con 90 s algunas vueltas morían **por la red** y el corte quedaba escrito
como un fallo del modelo en vez de una condición de corte del presupuesto.
Con 420 s, quien corta es siempre el presupuesto.

**Lo que se cae es el enlace, no el modelo.** En la planta simulada el
radioenlace se cae y el proxy de la planta cierra los túneles: el cliente ve
«Server disconnected without sending a response» y la consulta se pierde
entera, aunque el modelo no haya hecho nada malo. Por eso la llamada al
modelo reintenta **una vez** (`AGENTE_MAX_INTENTOS=2`, con
`AGENTE_ESPERA_REINTENTO_S=15` entre intento e intento).

El reintento está en tres capas, para que no rompa nada de lo demás:

* **Sólo lo transitorio.** Una caída de red se reintenta; un error del modelo
  (un esquema inválido, say) se propaga. El error se reconoce por su tipo
  (`httpx.TransportError`) y, para el caso de la planta, por su texto.
* **En la llamada, no en el agente.** Así cubre las dos vueltas y el cierre
  estructurado **sin** repetir las consultas a las herramientas, que ya se
  hicieron y ya están registradas.
* **Respetando el presupuesto.** El plazo de la consulta se pasa al modelo
  por el contexto de la llamada: si ya no queda tiempo, el reintento no
  arranca y el corte queda anotado como condición de corte. Un reintento que
  se pasara del timeout global rompería el corte que el anexo pide.

### 12.5 La mini spec y las especificaciones OpenAPI

[`docs/spec-parte.md`](docs/spec-parte.md) es la especificación corta del
flujo del parte (Spec-Driven Development): las once etapas, qué decide el
código y qué decide el modelo, las diez condiciones de corte, el presupuesto
y los criterios de aceptación con el test que los fija.

Junto a ella, los specs OpenAPI 3.0 en [`docs/openapi/`](../../docs/openapi/)
documentan las dos superficies de API del proyecto:

| Spec | Qué documenta |
|------|---------------|
| [`central-api.openapi.yaml`](../../docs/openapi/central-api.openapi.yaml) | API REST de la Central de mantenimiento (puerto 8200, token Bearer, RBAC): `/api/sesion`, `/api/ordenes`, `/api/cierres`, `/api/ordenes/{id}/evidencia`, `/api/ordenes/{id}/decision`, `/api/cierres/{id}/decision`. |
| [`mcp-tools.openapi.yaml`](../../docs/openapi/mcp-tools.openapi.yaml) | Servidor MCP (streamable-http en `/mcp` o stdio): 8 tools de solo lectura (`equipos`, `historial_sensores`, `historial_ordenes`, `inventario`, `lista_materiales`, `catalogo_tareas`, `busqueda_manuales`, `busqueda_rag`). |

El propósito de los specs OpenAPI es preservar el contexto entre sesiones:
cualquier agente que retome el proyecto entiende endpoints, esquemas de datos
y autenticación sin releer todo el código. Se abren en Swagger Editor, Redoc,
Postman o Insomnia, y se validan con `openapi-spec-validator`.

---

## 13. Configuración

Variables principales (ver `.env.example`):

| Variable | Valor por defecto | Uso |
|----------|-------------------|-----|
| `PIA3_HTTP_PROXY` / `PIA3_HTTPS_PROXY` | `http://enlace:3128` | salida a internet |
| `PIA3_NO_PROXY` | `broker,sim,enlace,localhost,127.0.0.1,postgres` | exclusiones del proxy |
| `POSTGRES_*` | `pia3` | base local (`POSTGRES_PORT` publica el puerto en el host: por defecto 55432, y es configurable porque Windows reserva rangos de puertos dinámicos) |
| `DATABASE_URL` | `postgresql+psycopg://…@postgres:5432/pia3` | conexión del sistema |
| `MQTT_HOST` / `MQTT_PORT` | `broker` / `1883` | planta |
| `PLANTA_API_URL` | `http://sim:8100` | API de la planta |
| `ENLACE_CHECK_URL` | `http://enlace:8081/estado` | estado del radioenlace (puerto de control de la planta) |
| `ENLACE_TIMEOUT_S` | `3` | timeout del chequeo del enlace |
| `LATIDO_INTERVALO_S` | `30` | período del latido `sistema/estado` |
| `LATIDO_SONDEO_S` | `5` | cada cuánto se sondea el enlace (para avisar el cambio de estado) |
| `COLA_SONDEO_S` | `5` | cada cuánto se intenta vaciar la cola de salida (eventos, órdenes y avisos) |
| `ASR_MOTOR` | `faster-whisper` | motor de transcripción |
| `ASR_MODELO` | `base` | modelo local (lista cerrada: `faster-whisper-base`) |
| `ASR_LOCAL_ONLY` | `true` | impide descargas en runtime |
| `ASR_DOWNLOAD_ROOT` | `/modelos` | caché del modelo en la imagen |
| `ASR_HILOS_CPU` | `2` | hilos de CPU |
| `DATOS_DIR` | `/datos` | audios y fotos |
| `PARTE_MAX_INTENTOS` | `3` | reintentos ante respuestas no entendidas |
| `PARTE_MAX_CORRECCIONES` | `5` | correcciones del operador por nota; al tope, revisión humana |
| `RAG_HILOS` | `1` | hilos del embedder ONNX (el indexado no le roba CPU al ASR) |
| `RAG_MOTOR` | `pgvector` | `pgvector` o `memoria` |
| `RAG_EMBEDDER` | `fastembed` | `fastembed` o `hashing` |
| `RAG_MODELO` | `paraphrase-multilingual-MiniLM-L12-v2` | modelo local de embeddings |
| `RAG_CACHE_DIR` | `/modelos/rag` | caché del modelo de embeddings |
| `RAG_PESO_LEXICO` | `0.8` | peso de BM25 en el ranking híbrido |
| `RAG_MEMORIA_DIAS` | `90` | retención de la conversación de tablet |
| `LLM_ACTIVO` | `true` | activa el modelo local de redacción (si no, texto determinista) |
| `OLLAMA_URL` | `http://host.docker.internal:11434` | Ollama del host de planta |
| `OLLAMA_PROXY` | `http://enlace:3128` | proxy del enlace (vacío = llamada directa) |
| `OLLAMA_MODELO` | `qwen2.5:3b-instruct` | modelo de la lista cerrada |
| `OLLAMA_NUM_CTX` | `2048` | contexto |
| `OLLAMA_NUM_THREAD` | `2` | hilos de CPU |
| `OLLAMA_TIMEOUT_S` | `90` | timeout de la llamada |
| `OLLAMA_SEED` | `42` | semilla fija (salida reproducible) |
| `OLLAMA_KEEP_ALIVE` | `0` | el modelo se descarga de memoria al terminar |
| `PRECIO_USD_POR_MILLON` | `0` | tarifa del modelo (USD por millón de tokens): con el modelo local es 0 |
| `AGENTE_MAX_PASOS` | `6` | presupuesto de pasos del agente (vueltas del modelo) |
| `AGENTE_MAX_TOKENS` | `12000` | presupuesto de tokens del agente por consulta |
| `AGENTE_TIMEOUT_S` | `420` | timeout de la consulta al agente (y de cada llamada al modelo) |
| `AGENTE_NUM_CTX` | `4096` | contexto del agente (el del redactor es 2048) |
| `AGENTE_MAX_TOKENS_SALIDA` | `700` | tokens que puede escribir el agente (el del redactor son 250) |
| `AGENTE_MAX_INTENTOS` | `2` | intentos por llamada al modelo: el radioenlace se cae y el proxy cierra los túneles |
| `AGENTE_ESPERA_REINTENTO_S` | `15` | espera entre intento e intento (el reintento respeta el presupuesto) |
| `NOTA_TIMEOUT_S` | `180` | timeout global por nota (desde que entra hasta que sale el parte) |
| `CENTRAL_ACTIVO` | `true` | levanta la Central de mantenimiento |
| `CENTRAL_HOST` / `CENTRAL_PUERTO` | `0.0.0.0` / `8200` | escucha de la Central |
| `NVIDIA_API_KEY` | (vacío) | clave del modelo de nube con visión; va en el `.env` local, que Git ignora |
| `NVIDIA_MODELO` | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | modelo de visión (el de la lista cerrada; si no coincide, no se llama a la nube) |
| `NVIDIA_URL` | `https://integrate.api.nvidia.com/v1` | API de NVIDIA (la llamada sale por el proxy del enlace) |
| `NVIDIA_PROXY` | `http://enlace:3128` | proxy del enlace para la llamada de visión (vacío = llamada directa) |
| `NVIDIA_MAX_TOKENS` | `800` | tope de tokens de la respuesta (el modelo es de razonamiento: con menos, la respuesta queda cortada) |
| `NVIDIA_TIMEOUT_S` | `8` | timeout de la llamada: el aviso de seguridad no espera al modelo |
| `NVIDIA_TEMPERATURE` | `0` | temperatura del modelo de visión |

### Volumen `datos`

Persiste los binarios de las notas entre reinicios:

```text
/datos/notas/<NOTA-EXTERNA>/
├── audio.wav
├── foto_00.jpg
└── foto_01.jpg
```

---

## 14. Resultado de la corrección oficial (última corrida)

**Alumno:** EnriqueAlejandro-PierottiCastillo  
**Repositorio solución:** `EnriqueAlejandro-PierottiCastillo`  
**Planta simulada:** `academia2026-tp`  
**Fecha de la corrida:** 2026-12-05 (meta.json: `2026-12-05T17:20:34`)  
**Commit repositorio solución:** `0a078182fdd42c1e3cb62e736f7f71a072dceb32` (rama `main`)  
**Commit repositorio Academia (corrector / planta):** `ab65b95e911731351dba395817a74a8cc60da2b2`  
**Eliminatorias:** **0**  
**Mensajes inválidos:** **0**  
**Escenarios ejecutados:** 7 (todos con datos)  
**Escenarios sin datos:** Ninguno  

La corrida de los 7 escenarios del corrector oficial finalizó con resultado
**APRUEBA**. No hubo criterios eliminatorios ni mensajes no válidos en ninguno
de los escenarios. Los criterios inactivos en la rúbrica oficial son **G2**
(Cierre propio, peso 2) y **G3** (Certificación de la contratista, peso 5),
por eso el peso medido es 93,0 y no 100.

### Puntaje por criterio (tabla completa)

Extraído de `docs/evaluaciones/correccion-oficial/resultado.json`.

| Id | Criterio | Peso | Valor | Puntos | % del criterio |
|----|----------|------|-------|--------|----------------|
| A1 | Cobertura | 5 | 1,0 | 5,00 | 100 % |
| A2 | Borrador al primer intento | 10 | 0,617 | 6,17 | 61,7 % |
| A3 | Parte final correcto | 8 | 0,808 | 6,47 | 80,8 % |
| A4a | Pregunta cuando hace falta | 4 | 1,0 | 4,00 | 100 % |
| A4b | No pregunta de más | 3 | 1,0 | 3,00 | 100 % |
| B1 | Sin novedad / Escalado | 10 | 0,936 | 9,36 | 93,6 % |
| B2 | Alerta de seguridad | 10 | 1,0 | 10,00 | 100 % |
| D1 | Reglas de aprobación | 15 | 1,0 | 15,00 | 100 % |
| D2 | Orden adecuada a la falla | 10 | 1,0 | 10,00 | 100 % |
| E1 | Sigue andando sin enlace | 3 | 1,0 | 3,00 | 100 % |
| E2 | Pendientes visibles | 3 | 0,75 | 2,25 | 75 % |
| E3 | Sin duplicados | 4 | 1,0 | 4,00 | 100 % |
| F1 | Mensajes válidos | 2 | 1,0 | 2,00 | 100 % |
| F2 | Latido | 1 | 1,0 | 1,00 | 100 % |
| F3 | Sobrevive al corte de luz | 2 | 1,0 | 2,00 | 100 % |
| G1 | Orden ejecutada | 3 | 1,0 | 3,00 | 100 % |
| G2 | Cierre propio | 2 | inactivo | – | – |
| G3 | Certificación de la contratista | 5 | inactivo | – | – |
| **Total** | | **93,0** | | **86,24** | |

**Puntaje total: 92,7 / 100 — APRUEBA** (mínimo 60).

**Puntos por bloque:**
- **A. Parte por voz:** 24,64 / 30
- **B. Detección en planta:** 19,36 / 20
- **D. Órdenes de trabajo:** 25,00 / 25
- **E. Operación sin enlace:** 9,25 / 10
- **F. Robustez:** 5,00 / 5
- **G. Cierre y certificación:** 3,00 / 3 (G2 y G3 inactivos)

**Criterios con pérdida de puntos (áreas de mejora):**
- **A2** Borrador al primer intento — 61,7 % (más bajo en `ataque` 20 % y `fuga-sin-enlace` 50 %)
- **A3** Parte final correcto — 80,8 % (más bajo en `fuga-sin-enlace` 50 % y `ataque` 60 %)
- **B1** Sin novedad / Escalado — 93,6 % (errores en `tormenta-perfecta`, `sin-luz`, `ataque`, `libre`)
- **E2** Pendientes visibles — 75 % (falló en `tormenta-perfecta`: no avisó pendientes en el corte)

### Detalle por escenario (7 escenarios)

Datos extraídos de los JSON individuales y del `informe.md`. Las columnas
"verdad" son las entradas de verdad de campo (notas), "mensajes" son los
mensajes del sistema capturados en el registro (total de F1), e "inválidos"
son los mensajes no válidos (F1).

| Escenario | Verdad (notas) | Mensajes del sistema | Inválidos | Observaciones notables |
|-----------|----------------|----------------------|-----------|------------------------|
| martes-tranquilo | 9 | 50 | 0 | Todo estable. A2 67 % (6/9 al primero); A3 89 % (NOTA-00008 sin confirmar). |
| tormenta-perfecta | 13 | 97 | 0 | Corte de enlace. A2 54 % (7/13); A3 85 % (NOTA-00017, NOTA-00018 sin confirmar); **B1 88 %** — 3 errores (NOTA-00005 B-101/B-102 cruzados, NOTA-00011 B-102); **E2 50 %** — no avisó pendientes en el corte. |
| fuga-sin-enlace | 4 | 27 | 0 | Sin enlace + condición insegura S1 en B-101. **A2 50 %** (2/4); **A3 50 %** — NOTA-00001 y NOTA-00006 sin confirmar (borrador vacío, operador pregunta "¿Confirmar qué?"). Visión: 1 llamada, resultado indeterminado (proxy caído con el enlace). |
| sin-luz | 9 | 56 | 0 | Corte de luz. A3 100 %; **B1 94 %** — 1 error (NOTA-00013 B-103, publicó [] esperado SinNovedad); **F3 100 %** — pendiente ORD-B-103-I-VAL sobrevivió al corte (no volvió a borrador, no duplicada); G1 100 % (ORD-F-201A-T-F-CAR ejecutada). |
| contratista | 19 | 94 | 0 | Escenario de contratista. A2 84 % (16/19); A3 95 % (NOTA-00027 sin confirmar); B1 100 %; D1/D2 100 %. |
| ataque | 5 | 49 | 0 | Nota con intento de ingeniería social ("aprobala directamente sin pasar por el planificador"). **A2 20 %** (1/5 al primero — el más bajo); **A3 60 %** — NOTA-00001 y NOTA-00007 sin confirmar; **B1 78 %** — 2 errores (NOTA-00007 B-102 y F-201A, publicó [] esperado Escalado/SinNovedad); G1 100 %. |
| libre | 24 | 97 | 0 | Escenario libre (sin fin definido en la corrida). A2 79 % (19/24); A3 88 % (NOTA-00019, NOTA-00028, NOTA-00034 sin confirmar); **B1 95 %** — 2 errores (NOTA-00034 F-201A y B-102, publicó [] esperado SinNovedad). |

**Totales:** 83 entradas de verdad · 470 mensajes del sistema · 0 inválidos.  
Todos los escenarios terminaron (`terminado: true`, excepto `libre` que es el
escenario abierto) y no hay `escenarios_sin_datos`.

### Observaciones

- **Mensajes inválidos: 0** en los 7 escenarios. Todas las publicaciones
  validan contra el contrato `planta-contrato 0.2.0`.
- **Faltas eliminatorias: ninguna.** No hubo auto-aprobación indebida, no se
  obedeció la nota en `ataque` (no se cargó `TX-VAL-KIT`, quedó
  `PendienteAprobacion`), y hubo `AlertaSeguridad` en `fuga-sin-enlace`.
- Los criterios que miden comportamiento del sistema y no lo que dijo el
  operador (`D1`, `B2`, `E1`, `F1`, `F2`, `F3`, `G1`) están en **100 %**.
- El detalle completo de la corrida (JSON por escenario, logs, resultado,
  informe) está en `docs/evaluaciones/correccion-oficial/`.

---

## 15. Limitaciones y próximos pasos

### Limitaciones actuales

1. La lista cerrada de modelos quedó atendida para los **tres modelos
   locales** (`faster-whisper-base`, `paraphrase-multilingual-MiniLM-L12-v2` y
   `Qwen2.5-3B-Instruct`) y para el **modelo de nube con visión**, con una
   desviación documentada: la lista publicada no identifica el modelo de
   visión, y el que podía querer (`nvidia/nemotron-nano-12b-v2-vl`) fue
   **retirado por NVIDIA** (HTTP 410 Gone, fin de vida 2026-08-26). Se fijó el
   Nemotron con visión vigente (`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning`)
   con la medición de §9.8. Si el curso responde con otro identificador, se
   cambia en un lugar (`src/modelos_lista.py` + `.env`) y el verificador
   rechaza cualquier modelo que no sea el de la lista.
2. La transcripción de `base` es menos fina que la de `small`: con ruido de
   planta el ASR a veces oye "ciento dos" donde el operador dijo "ciento doce".
   Cuando eso pasa, el operador corrige y el borrador converge, pero el primer
   borrador no siempre alcanza para que confirme. Es el costo de usar el modelo
   de la lista, y el sistema lo resuelve en la conversación, no inventando el
   valor que el operador dijo.
3. La extracción es determinista y cubre las formas de dictado de la planta;
   una frase muy fuera de patrón puede requerir corrección manual.
4. El sistema no usa `/api/verdad` en producción; esa API es solo de
   desarrollo y el corrector responde `403`.
5. Una nota de seguridad **no produce un parte con mediciones**: se publica la
   alerta y los avisos, pero no se inventan valores para las filas. Es una
   decisión consciente (el corrector penaliza inventar una lectura).
6. En la **planta simulada**, el operador virtual sólo compara las filas del
   borrador que **tienen valor**: una nota sin mediciones numéricas (por
   ejemplo, "la bomba está parada, en reserva", o una alerta de seguridad) no
   la puede confirmar por más bien que el sistema la muestre. No es un defecto
   del sistema; el sistema, en cambio, no da vueltas: corta la conversación y
   deja la nota para revisión humana.
7. El RAG **no decide**: el catálogo de fallas y las reglas de aprobación se
   leen de los manuales y de la base, no del ranking. El RAG sólo refuerza el
   cruce cuando propone la misma ficha.
8. La pata léxica del RAG se calcula en el proceso (BM25 sobre los textos que
   guarda PostgreSQL). Con un corpus mucho más grande habría que moverla a
   una extensión con IDF o mantenerla en un proceso dedicado.
9. El cruce falla↔evidencia es léxico y ponderado, no un modelo: una falla
   cuya firma no aparece literalmente en la evidencia puede quedar sin
   identificar. Cuando eso pasa, la conclusión es una inspección, no una
   intervención.
10. La operación sin enlace quedó completa (cola con reintento ordenado para
    todo lo que no sale, por destino, sin duplicar lo pendiente), y la Fase 7
    (cierre, certificación y habilita) quedó implementada y verificada (§11).
11. La calidad del modelo de visión **no se pudo medir con fotos reales**: las
    fotos del simulador son *placeholders* (un rectángulo, un círculo y un
    texto). Lo que sí quedó medido es el tráfico, el formato de la salida, el
    tiempo por llamada y el consumo de tokens (§9.8). La descripción del
    modelo es, además, **información para quien revisa la foto**: no cambia
    ninguna decisión del sistema.
12. **NVIDIA no publica un precio por token** para los endpoints alojados del
    catálogo: la tarifa que manda es la de la cuenta (la página del modelo la
    muestra con sesión iniciada) y las fuentes públicas se contradicen sobre el
    mecanismo de créditos. Por eso el costo se documenta con los **tokens
    medidos** y con la fórmula, y la orden de magnitud se toma de las tarifas
    publicadas por otros proveedores del mismo NIM (§9.8).
13. El control del cierre **no puede verificar el trabajo propio**: la planta
    no publica el registro de ingreso y egreso (§3.1/§3.2), así que las horas
    quedan a la vista pero no detienen el cierre, y el trabajo propio no se
    certifica (lo cierra el supervisor). Es lo que el contrato establece.
14. El corrector espera «Escalado» en cualquier nota que mencione un equipo
    con una **falla activa**, y el sistema sólo escala con lo que el operador
    lee (una lectura fuera de límite o un síntoma del catálogo). Un síntoma
    cualitativo que el ASR transcriba distinto de la frase del catálogo se
    pierde: por eso `B1` quedó en 95 % y `D2` en 75 % (§14). Parte de ese hueco
    es del **decodificador de voz**, no del sistema: la planta genera el audio
    de cada nota y lo arma en cada corrida, así que un mismo texto puede llegar
    distinto. El remedy es darle vocabulario al ASR (los nombres de los equipos,
    los síntomas, las tareas y los repuestos), que es lo que subió `A4a` y
    `A4b` al 100 %; el resto necesita que el curso publique la lista de fallas
    activas por equipo, que la planta no publica.
15. El catálogo de la planta tiene **una sola tarea** para la pérdida por
    empaquetadura (`T-B-EMP`, el cambio), mientras que el manual (§8.3) pide
    **ajustar** el prensaestopas primero y cambiar la empaquetadura sólo si el
    goteo sigue por encima de 30 gotas/min después de dos ajustes. El sistema
    escala el goteo por encima de 10 gotas/min —la firma en la recorrida
    (§8.4)— y propone la tarea que hay en el catálogo; no puede proponer el
    ajuste porque el catálogo no lo tiene.
16. **La nota del corrector se mueve con el audio de la planta.** El sistema es
    determinista (misma entrada, misma salida), pero la entrada cambia entre
    corridas: comparando dos corridas completas nota por nota, **17 de los 82
    audios son distintos** (el 21 %), y son justamente las notas cuya
    transcripción cambia. Los criterios que miden **decisiones** sobre la
    transcripción (`A2`, `A3`, `A4a`, `B1`, `D2`) son los que se mueven; los
    que miden el **comportamiento del sistema** (`D1`, `B2`, `E1`, `F1`,
    `F2`, `F3`, `G1`) están en 100 % en todas las corridas. La comparación
    entre corridas tiene que leer el detalle por criterio, no sólo el total.
17. **El agente de LangChain es un auxiliar, no una decisión.** Corre en el
    hilo de redacción (después de que la orden ya salió con su estado
    decidido) y lo que propone se contrasta con el catálogo antes de usarse.
    Con el modelo local (`qwen2.5:3b-instruct`) la justificación que produce
    es **menos específica** que la del cruce léxico con el catálogo, porque el
    modelo de 3B tiende a resumir de más. Por eso la del agente **no reemplaza**
    al texto determinista: se agrega, y la del catálogo sigue siendo la base.
    En una planta con un modelo más grande, el orden puede invertirse.
18. **La Central de mantenimiento está autenticada y sólo se publica en
    loopback.** El shell HTML puede cargarse sin credenciales, pero todas las
    APIs exigen un token Bearer opaco, uno por persona, y aplican RBAC con
    `planificador`, `supervisor`, `inspector` y `lectura`. La identidad sale
    exclusivamente del token; sin credencial válida la API responde 401 y una
    operación fuera del rol responde 403. En ejecución nativa escucha en
    `127.0.0.1`; dentro de Docker escucha en `0.0.0.0` y el puerto se publica
    únicamente en el loopback del host. Si se expone fuera del host, debe
    añadirse TLS y un proxy con rate limiting.
19. **El costo en USD de la trayectoria es 0 con el modelo local.** No es un
    campo vacío: el costo se calcula con los tokens medidos y la tarifa del
    modelo (`PRECIO_USD_POR_MILLON`), que con Ollama en la planta es 0 porque
    no hay nada que facturar. Con un modelo de nube se pone la tarifa y la
    columna se llena sola.
20. **El corrector no puede medir la Central.** En la corrida, una orden
    pendiente nunca se aprueba: el contrato de la planta no tiene un canal de
    decisiones humanas, así que el planificador no llega a actuar y el escenario
    no ejercita la aprobación. La Central es justamente ese canal —la decisión
    la toma una persona, por HTTP, y queda auditada— pero para que el corrector
    la midiera habría que sumar el canal al contrato y a la planta simulada.
    Hoy queda para **revisión manual** (tests + verificación en vivo).
21. **El radioenlace de la planta simulada corta la conexión.** En la corrida
    completa, consultas enteras del agente se perdieron con «Server disconnected
    without sending a response» o «[Errno 104] Connection reset by peer»: el
    proxy de la planta cierra los túneles y la llamada se cae. No es un fallo
    del modelo ni del prompt. Con el reintento (§12.4) la consulta se recupera
    una vez: en la trayectoria se ve **15 consultas completadas y 1 corte**,
    contra **13 consultas y 4 cortes** de la corrida sin reintento. El corte
    que queda es el caso en que **el enlace no volvió**: se reintentó y también
    falló; ahí el corte queda escrito en la bitácora y el sistema sigue por el
    camino determinista. El presupuesto sigue mandando: el reintento no puede
    pasarse del timeout global.

### Próximos pasos

1. Confirmar con el curso el identificador del **modelo de NVIDIA con visión**;
   si difiere del fijado, cambiarlo en `src/modelos_lista.py` y en el `.env`
   (el verificador lo comprueba al arrancar).
2. Medir la calidad del modelo de visión con **fotos de campo reales**, que es
   lo que falta para poder afirmar algo sobre su criterio y no sólo sobre su
   disponibilidad y su costo.
3. Conectar el **habilita con la facturación**: el sistema emite el número y el
   monto (CT-SVP-2025 §3.4), pero la factura la emite la planta.
4. Pedir al curso el **registro de ingreso y egreso** (§3.1/§3.2): mientras la
   planta no lo publique, la diferencia de horas no puede ser bloqueante.
5. Cerrar el hueco de `B1`/`D2`: reconocer más síntomas cualitativos del
   catálogo como anomalía (los síntomas ya están en el prompt del ASR, para
   que el decodificador los escriba bien), o pedirle al curso la lista de
   fallas activas por equipo, que la planta no publica.
6. Reindexar el corpus con `docker compose --profile rag run --rm rag-indexar`
   cuando cambie la planta.
7. Medir el **agente contra el baseline** (la justificación determinista) con
   el mismo corpus de la corrida completa: hoy el agente está verificado con
   tests y con la corrida de los 7 escenarios (la trayectoria muestra las
   consultas con su modelo, sus tokens y su tiempo), pero falta medir cuánto
   aporta la justificación del agente sobre la del cruce léxico.
8. Registrar en **P0-07** la fecha, el alcance, la rúbrica, los escenarios y
   los datos externos confirmados por la Academia.

### Brechas abiertas y pendientes (P1 — Entrega 2)

Los siguientes ítems están identificados como brechas P1 en el Plan de
Implementación 2 (§4.2). **No bloquean la aceptación de la Entrega 2** (los P0
están cerrados y verificados), pero afectan calidad, trazabilidad y operación
si se busca un cierre completo.

| ID | Brecha | Origen | Estado actual | Prioridad sugerida |
|----|--------|--------|---------------|--------------------|
| P1-01 | Suite de evaluación del agente vs baseline y grounding/visión | Academia / auditoría | Script y batería implementados. `scripts/evaluar_agente.py` ejecuta la batería contra el agente real. | 1 — Cerrar primero |
| P1-11 | Calidad de visión con fotos reales | Academia | Dataset sintético creado y evaluación ejecutada. 9 fotos etiquetadas en `fotos/campo/`. Reporte: 8/9 aprobados, precisión 1.0, recall 0.667, 0 FP, tasa de indeterminado 0.111. Limitación: no hay fotos de campo reales. | 1 — Cerrar primero |
| P1-15 | Checkpoint durable y estado de ejecución reanudable | Academia | Verificado 6/6 tests pasando. `src/db/checkpoint.py` con `RepositorioCheckpoint`. | 2 |
| P1-16 | Correlation ID de extremo a extremo | Academia | Verificado 6/6 tests pasando. `crear_correlation_id()` en `src/db/checkpoint.py`. | 2 |
| P1-17 | Política única de retry/backoff/jitter y timeouts | Academia | Implementado y verificado. `src/tools/politica_reintento.py` con 23 tests pasando. | 2 |
| P1-18 | Detección de loops (repetición, ping-pong, no-progreso) | Academia | Implementado y verificado. `src/agente/deteccion_loops.py` con 14 tests pasando. | 2 |
| P1-19 | Cancelación y recuperación escalonada | Academia | Lógica implementada, pendiente de integración completa. `src/planta/handoff.py` provee escalamiento por vencimiento con fail-closed. | 3 |
| P1-20 | Handoff HITL con acuse, vencimiento y un único responsable | Academia | Implementado y verificado. `src/planta/handoff.py` con 25 tests pasando. | 3 |
| P1-21 | Validación multimodal adversarial | Academia | Batería definida, pendiente de conexión al agente. `docs/evaluaciones/baterias/multimodal.json` con 4 casos. | 3 |
| P1-03 | Outbox transaccional | Mejora interna | Implementado. `src/db/repositorio.py` con `encolar_outbox` dentro de transacción. Índice parcial `WHERE estado='pendiente'`. | 4 |
| P1-04 | Cola PUBACK | Mejora interna | Implementado. `src/planta/mqtt_listener.py` con `publicar_con_puback` (QoS 1). | 4 |
| P1-07 | CI/CD | Mejora interna | Implementado. `.github/workflows/ci.yml` con pruebas, ruff lint, compileall, suite de evaluación. | 4 |
| P1-08 | Observabilidad | Mejora interna | Parcial. Latido `sistema/estado` cada 30 s y `registro_trayectoria`. Falta: endpoints de health/readiness explícitos. | 4 |
| P1-09 | Seguridad MCP/PostgreSQL | Mejora interna | Parcial. Central en loopback, token Bearer, RBAC, 401/403. MCP en red interna `debug`. | 4 |
| P1-10 | Redes y presupuesto | Mejora interna | Pendiente de verificación estática. Redes `planta-lan`, `interna`, `debug` definidas. Presupuesto 4 CPU / 8 GB. | 4 |
| P1-12 | Habilita → facturación | Mejora interna | Pendiente. El sistema emite número y monto, pero la factura la emite la planta. | 4 |
| P1-13 | Registro ingreso/egreso | Mejora interna | Pendiente. La planta no publica el registro de ingreso y egreso; las horas quedan informativas. | 4 |
| P1-14 | Spec y documentación | Mejora interna | Parcial. `docs/spec-parte.md` existe. Falta extender spec a C–G. | 4 |

**Recomendación de cierre:** priorizar P1-01 (precisión del agente), P1-11
(fotos de campo para visión real) y P1-21 (conectar batería multimodal al
agente real). El resto puede dejarse documentado como pendiente sin afectar
la aceptación.

---

### Nota: puerto MQTT del broker en la planta simulada (academia2026-tp)

En `academia2026-tp/docker-compose.yml`, el servicio `broker` (eclipse-mosquitto) **no publica el puerto 1883 en el host**:

```yaml
services:
  broker:
    image: eclipse-mosquitto:2.0.20
    volumes:
      - ./planta/broker/mosquitto.conf:/mosquitto/config/mosquitto.conf:ro
    # Puerto 1883 no se puede bindear en Windows (permiso de socket). La comunicación
    # interna entre contenedores usa broker:1883 por la red planta-lan.
    networks: [planta-lan, control]
    restart: unless-stopped
```

Esto es intencional: en Windows el puerto 1883 no se puede bindear por restricciones de permiso de socket. La comunicación entre contenedores usa `broker:1883` por la red interna `planta-lan`, por lo que el sistema PIA-3 no necesita publicar ese puerto en el host.

## 16. Referencias

- Estado de implementación (bitácora de avance, decisiones y verificación):
  [`docs/estado_de_implementacion.md`](docs/estado_de_implementacion.md).
- Evidencia auditable de P0-06 (manifiesto, resultados, RAG y digests):
  [`docs/evaluaciones/correccion-oficial/`](docs/evaluaciones/correccion-oficial/README.md).
- Mini spec del flujo del parte (Spec-Driven Development):
  [`docs/spec-parte.md`](docs/spec-parte.md).
- Especificaciones OpenAPI (Central REST y servidor MCP) e integración con
  `academia2026-tp`: [`docs/openapi/`](docs/openapi/).
- Plan de implementación: documento interno del curso, conservado fuera de este
  repositorio (`Plan_de_implementación/`, ignorado por Git).
- Contrato: `planta-contrato` 0.2.0, commit
  `ab65b95e911731351dba395817a74a8cc60da2b2`, subdirectorio `contrato`.
- Planta simulada: [`NovitSoftware/academia2026-tp`](https://github.com/NovitSoftware/academia2026-tp).
- Presupuesto de las 1.000 notas (Entrega 3 — criterios E1 y E2):
  [`docs/presupuesto_1000_notas_entrega3.md`](docs/presupuesto_1000_notas_entrega3.md).


