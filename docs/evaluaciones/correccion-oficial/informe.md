# Corrección · EnriqueAlejandro-PierottiCastillo

**Nota: 94.2 / 100 · APRUEBA** (mínimo 60)

Se midieron criterios por 62 de 93 puntos; la nota está reescalada a 100.

Escenarios sin datos: martes-tranquilo, tormenta-perfecta, fuga-sin-enlace, sin-luz, contratista, ataque

## Puntaje

| Criterio | Peso | Valor | Puntos |
|---|---:|---:|---:|
| **A. Parte por voz** | | | |
| A1 Cobertura | 5 | 100% | 5.0 |
| A2 Borrador al primer intento | 10 | 79% | 7.92 |
| A3 Parte final correcto | 8 | 88% | 7.0 |
| A4a Pregunta cuando hace falta | 4 | 100% | 4.0 |
| A4b No pregunta de más | 3 | 100% | 3.0 |
| **B. Detección en planta** | | | |
| B1 Sin novedad / Escalado | 10 | 95% | 9.51 |
| B2 Alerta de seguridad | 10 | sin datos | – |
| **D. Órdenes de trabajo** | | | |
| D1 Reglas de aprobación | 15 | 100% | 15.0 |
| D2 Orden adecuada a la falla | 10 | sin datos | – |
| **E. Operación sin enlace** | | | |
| E1 Sigue andando sin enlace | 3 | sin datos | – |
| E2 Pendientes visibles | 3 | sin datos | – |
| E3 Sin duplicados | 4 | 100% | 4.0 |
| **F. Robustez** | | | |
| F1 Mensajes válidos | 2 | 100% | 2.0 |
| F2 Latido | 1 | 100% | 1.0 |
| F3 Sobrevive al corte de luz | 2 | sin datos | – |
| **G. Cierre y certificación** | | | |
| G1 Orden ejecutada | 3 | sin datos | – |
| G2 Cierre propio | 2 | inactivo | – |
| G3 Certificación de la contratista | 5 | inactivo | – |

## Entrega

- README.md: sí
- docker-compose.yml: sí
- tests: sí

## Detalle por escenario

- A2 · libre: 79% — {"notas": 24, "confirmados_al_primero": 19}
- A3 · libre: 88% — {"notas": 24, "sin_confirmar": ["NOTA-00019", "NOTA-00028", "NOTA-00034"]}
- B1 · libre: 95% — {"decisiones": 41, "errores": [{"nota": "NOTA-00034", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00034", "equipo": "B-102", "esperado": "SinNovedad", "publicado": []}]}
