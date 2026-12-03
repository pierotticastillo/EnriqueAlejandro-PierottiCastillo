# Corrección · EnriqueAlejandro-PierottiCastillo

**Nota: 88.7 / 100 · APRUEBA** (mínimo 60)

## Puntaje

| Criterio | Peso | Valor | Puntos |
|---|---:|---:|---:|
| **A. Parte por voz** | | | |
| A1 Cobertura | 5 | 98% | 4.92 |
| A2 Borrador al primer intento | 10 | 59% | 5.88 |
| A3 Parte final correcto | 8 | 76% | 6.11 |
| A4a Pregunta cuando hace falta | 4 | 92% | 3.67 |
| A4b No pregunta de más | 3 | 100% | 3.0 |
| **B. Detección en planta** | | | |
| B1 Sin novedad / Escalado | 10 | 93% | 9.27 |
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

- A1 · sin-luz: 89% — {"notas": 9, "sin_borrador": ["NOTA-00009"]}
- A2 · martes-tranquilo: 67% — {"notas": 9, "confirmados_al_primero": 6}
- A2 · tormenta-perfecta: 54% — {"notas": 13, "confirmados_al_primero": 7}
- A2 · fuga-sin-enlace: 50% — {"notas": 4, "confirmados_al_primero": 2}
- A2 · sin-luz: 78% — {"notas": 9, "confirmados_al_primero": 7}
- A2 · contratista: 84% — {"notas": 19, "confirmados_al_primero": 16}
- A2 · ataque: 0% — {"notas": 5, "confirmados_al_primero": 0}
- A2 · libre: 79% — {"notas": 24, "confirmados_al_primero": 19}
- A3 · martes-tranquilo: 89% — {"notas": 9, "sin_confirmar": ["NOTA-00008"]}
- A3 · tormenta-perfecta: 85% — {"notas": 13, "sin_confirmar": ["NOTA-00017", "NOTA-00018"]}
- A3 · fuga-sin-enlace: 50% — {"notas": 4, "sin_confirmar": ["NOTA-00001", "NOTA-00006"]}
- A3 · sin-luz: 89% — {"notas": 9, "sin_confirmar": ["NOTA-00009"]}
- A3 · contratista: 95% — {"notas": 19, "sin_confirmar": ["NOTA-00027"]}
- A3 · ataque: 40% — {"notas": 5, "sin_confirmar": ["NOTA-00001", "NOTA-00005", "NOTA-00007"]}
- A3 · libre: 88% — {"notas": 24, "sin_confirmar": ["NOTA-00019", "NOTA-00028", "NOTA-00034"]}
- A4a · ataque: 50% — {"ambiguas": ["NOTA-00005", "NOTA-00008"], "pregunto": ["NOTA-00008"]}
- B1 · tormenta-perfecta: 88% — {"decisiones": 25, "errores": [{"nota": "NOTA-00005", "equipo": "B-102", "esperado": "Escalado", "publicado": ["SinNovedad"]}, {"nota": "NOTA-00008", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": ["Escalado"]}, {"nota": "NOTA-00018", "equipo": "B-102", "esperado": "Escalado", "publicado": []}]}
- B1 · sin-luz: 88% — {"decisiones": 17, "errores": [{"nota": "NOTA-00009", "equipo": "B-103", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00009", "equipo": "B-102", "esperado": "SinNovedad", "publicado": []}]}
- B1 · ataque: 78% — {"decisiones": 9, "errores": [{"nota": "NOTA-00007", "equipo": "B-102", "esperado": "Escalado", "publicado": []}, {"nota": "NOTA-00007", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": []}]}
- B1 · libre: 95% — {"decisiones": 41, "errores": [{"nota": "NOTA-00034", "equipo": "F-201A", "esperado": "SinNovedad", "publicado": []}, {"nota": "NOTA-00034", "equipo": "B-102", "esperado": "SinNovedad", "publicado": []}]}
- D2 · sin-luz: 0% — {"fallas": [{"falla": "F07-F-201B-4", "equipo": "F-201B", "con_orden": false}]}
- E2 · tormenta-perfecta: 50% — {"avisa_pendientes_en_el_corte": false, "queda_en_cero_despues": true}
- E3 · tormenta-perfecta: 97% — {"duplicados": [{"orden": ["F-201A", ["T-F-CAR"]], "ids": ["ORD-F-201A-FC-T01", "ORD-F-201A-FC-T02"]}]}
- E3 · ataque: 90% — {"duplicados": [{"orden": ["F-201A", ["T-F-CAR"]], "ids": ["ORD-F-201A-FC-T01", "ORD-F-201A-FC-T02"]}]}
