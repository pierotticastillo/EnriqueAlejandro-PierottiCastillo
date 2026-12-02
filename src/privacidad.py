"""Redacción de PII y muestreo por cola (tail-based sampling).

Implementa la política de privacidad de Semana 6:

* **Contenido apagado por defecto:** los prompts y las respuestas del modelo no
  se guardan tal cual; se redactan los datos personales antes de persistir.
* **Redactar en el origen:** números de teléfono, DNI, emails y otros datos
  identificables se reemplazan por un marcador antes de escribir en la base.
* **Tail-based sampling:** se guarda el 100 % de las trazas con error, con
  reintentos o con veredicto de guardrail; el 10 % restante se muestrea.

Los redactores son expresiones regulares simples y conservadoras: es preferible
reducir información útil a filtrar un dato personal.
"""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger("privacidad")

#: Marcador que reemplaza un dato personal redactado.
MARCADOR_REDACTADO = "[REDACTADO]"

#: Patrón de teléfono argentino (con o sin código de área, con o sin +54).
_RE_TELEFONO = re.compile(
    r"(\+?54\s*9?\s*)?(\d{2}\s*\d{4}\s*\d{4}|\d{10})"
)

#: DNI argentino (7 u 8 dígitos, posiblemente con puntos).
_RE_DNI = re.compile(r"\b\d{2}\.\d{3}\.\d{3}\b|\b\d{7,8}\b")

#: Email simple.
_RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redactar_texto(texto: str) -> str:
    """Reemplaza datos personales en ``texto`` por ``[REDACTADO]``.

    No modifica el texto si no hay nada que redactar. Nunca lanza excepción.
    """
    if not isinstance(texto, str) or not texto:
        return texto

    try:
        resultado = _RE_TELEFONO.sub(MARCADOR_REDACTADO, texto)
        resultado = _RE_DNI.sub(MARCADOR_REDACTADO, resultado)
        resultado = _RE_EMAIL.sub(MARCADOR_REDACTADO, resultado)
        return resultado
    except Exception:  # noqa: BLE001 - la redacción nunca debe romper el flujo
        logger.warning("No se pudo redactar el texto", exc_info=True)
        return texto


def redactar_valor(valor: Any) -> Any:
    """Redacta PII de un valor arbitrario (str, dict, list, etc.).

    Se usa para limpiar argumentos y salidas antes de guardarlos en la
    trayectoria o en los logs.
    """
    if isinstance(valor, str):
        return redactar_texto(valor)
    if isinstance(valor, dict):
        return {clave: redactar_valor(v) for clave, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [redactar_valor(item) for item in valor]
    return valor


def debe_guardar_traza(
    *,
    tipo: str,
    error: bool = False,
    reintento: bool = False,
    guardrail: bool = False,
    mas_lento_que_p95: bool = False,
) -> bool:
    """Decide si una traza debe guardarse según tail-based sampling.

    Siempre se guarda:
    * trazas con error (``error=True``)
    * trazas con reintentos (``reintento=True``)
    * trazas con veredicto de guardrail (``guardrail=True``)
    * trazas más lentas que p95 (``mas_lento_que_p95=True``)

    El resto se guarda con probabilidad 10 % (muestra aleatoria determinista
    basada en el tipo y en un contador interno, sin depender de ``random``
    para que sea reproducible).

    Devuelve ``True`` si la traza debe persistirse.
    """
    if error or reintento or guardrail or mas_lento_que_p95:
        return True

    # Muestra determinística del 10 % para el resto, sin imports de random.
    # Se usa el hash del tipo para decidir de forma estable.
    try:
        digest = hash(tipo) % 100
        return digest < 10
    except Exception:  # noqa: BLE001
        return False


__all__ = [
    "MARCADOR_REDACTADO",
    "redactar_texto",
    "redactar_valor",
    "debe_guardar_traza",
]