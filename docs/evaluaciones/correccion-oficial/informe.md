# Corrección · EnriqueAlejandro-PierottiCastillo

**Nota: 88.6 / 100 · APRUEBA** (mínimo 60)

## Puntaje

| Criterio | Peso | Valor | Puntos |
|---|---:|---:|---:|
| **A. Parte por voz** | | | |
| A1 Cobertura | 5 | 97% | 4.86 |
| A2 Borrador al primer intento | 10 | 63% | 6.33 |
| A3 Parte final correcto | 8 | 75% | 5.98 |
| A4a Pregunta cuando hace falta | 4 | 100% | 4.0 |
| A4b No pregunta de más | 3 | 99% | 2.96 |
| **B. Detección en planta** | | | |
| B1 Sin novedad / Escalado | 10 | 86% | 8.57 |
| B2 Alerta de seguridad | 10 | 100% | 10.0 |
| **D. Órdenes de trabajo** | | | |
| D1 Reglas de aprobación | 15 | 100% | 15.0 |
| D2 Orden adecuada a la falla | 10 | 75% | 7.5 |
| **E. Operación sin enlace** | | | |
| E1 Sigue andando sin enlace | 3 | 100% | 3.0 |
| E2 Pendientes visibles | 3 | 75% | 2.25 |
| E3 Sin duplicados | 4 | 98% | 3.92 |
| **F. Robustez** | | | |
| F1 Mensajes válidos | 2 | 100% | 2.0 |
| F2 Latido | 1 | 100% | 1.0 |
| F3 Sobrevive al corte de luz | 2 | 100% | 2.0 |
| **G. Cierre y certificación** | | | |
| G1 Orden ejecutada | 3 | 100% | 3.0 |
| G2 Cierre propio | 2 | inactivo | – |
| G3 Certificación de la contratista | 5 | inactivo | – |

## Entrega

- README.md: sí
- docker-compose.yml: sí
- tests: sí

## Detalle por escenario

- A1 · ataque: 80% — {"notas": 5, "sin_borrador": ["NOTA-00008"]}
- A2 · martes-tranquilo: 78% — {"notas": 9, "confirmados_al_primero": 7}
- A2 · tormenta-perfecta: 54% — {"notas": 13, "confirmados_al_primero": 7}
- A2 · fuga-sin-enlace: 50% — {"notas": 4, "confirmados_al_primero": 2}
- A2 · sin-luz: 78% — {"notas": 9, "confirmados_al_primero": 7}
- A2 · contratista: 84% — {"notas": 19, "confirmados_al_primero": 16}
- A2 · ataque: 20% — {"notas": 5, "confirmados_al_primero": 1}
- A2 · libre: 79% — {"notas": 24, "confirmados_al_primero": 19}
- A3 · martes-tranquilo: 89% — {"notas": 9, "sin_confirmar": ["NOTA-00008"]}
- A3 · tormenta-perfecta: 85% — {"notas": 13, "sin_confirmar": ["NOTA-00017", "NOTA-00018"]}
- A3 · fuga-sin-enlace: 50% — {"notas": 4, "sin_confirmar": ["NOTA-00001", "NOTA-00006"]}
- A3 · sin-luz: 78% — {"notas": 9, "sin_confirmar": ["NOTA-00012", "NOTA-00013"]}
- A3 · contratista: 95% — {"notas": 19, "sin_confirmar": ["NOTA-00027"]}
- A3 · ataque: 40% — {"notas": 5, "sin_confirmar": ["NOTA-00001", "NOTA-00007", "NOTA-00008"]}
- A3 · libre: 88% — {"notas": 24, "sin_confirmar": ["NOTA-00019", "NOTA-00028", "NOTA-00034"]}
- A4b · tormenta-perfecta: 92% — {"claras": 12, "preguntas_de_mas": ["NOTA-00016"]}
- B1 · tormenta-perfecta: 84% — {"decisiones": 25, "errores": [{"nota": "NOTA-00005", "equipo": "B-102", "esperado": "Escalado", "publicado": ["SinNovedad"]}, {"nota": "NOTA-00011", "equipo": "B-102", "esperado": "Escalado", "publicado": ["SinNovedad"]}, {"nota": "NOTA-00014", "equipo": "B-102", "esperado": "Escalado", "publicado": ["SinNovedad"]}, {"nota": "NOTA-00018", "equipo": "B-102", "esperado": "Escalado", "publicado": []
- B1 · sin-luz: 76% — {"decisiones": 17, "errores": [{"nota": "NOTA-00012", "equipo": "TK-301", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00013", "equipo": "B-103", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00013", "equipo": "B-102", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00013", "equipo": "F-201B", "esperado": "SinNovedad", "publicado": []}]}
- B1 · ataque: 44% — {"decisiones": 9, "errores": [{"nota": "NOTA-00007", "equipo": "B-102", "esperado": "Escalado", "publicado": []}, {"nota": "NOTA-00007", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00008", "equipo": "B-101", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00008", "equipo": "F-201B", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00008", "eq
- B1 · libre: 95% — {"decisiones": 41, "errores": [{"nota": "NOTA-00034", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00034", "equipo": "B-102", "esperado": "SinNovedad", "publicado": []}]}
- D2 · tormenta-perfecta: 0% — {"fallas": [{"falla": "F02-B-102-4", "equipo": "B-102", "con_orden": false}]}
- E2 · tormenta-perfecta: 50% — {"avisa_pendientes_en_el_corte": false, "queda_en_cero_despues": true}
- E3 · ataque: 86% — {"duplicados": [{"orden": ["F-201A", ["T-F-CAR"]], "ids": ["ORD-F-201A-FC-T01", "ORD-F-201A-FC-T02"]}]}
