"""Correlation ID de ejecución para logging estructurado.

Provee un ``contextvar`` que transporta el ``correlation_id`` de la solicitud
actual entre los componentes del sistema, y un ``logging.Filter`` que lo
inyecta en cada registro de log para que logs, métricas y trazas se puedan
correlacionar por un único ID (Semana 6: tres señales unidas por IDs
compartidos).

Uso:

    from src.correlation_id import correlation_id_ctx, set_correlation_id
    correlation_id_ctx.set("pia3:abc123")   # al iniciar una solicitud
    logger.info("procesando nota")           # el log lleva correlation_id
    correlation_id_ctx.reset(token)          # al finalizar
"""

from __future__ import annotations

import contextvars
import logging
from typing import Optional

#: Contexto de ejecución que transporta el correlation_id de la solicitud actual.
correlation_id_ctx: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)


def set_correlation_id(valor: Optional[str]) -> contextvars.Token:
    """Establece el correlation_id para el contexto actual y devuelve un token
    para restaurar el valor anterior."""
    return correlation_id_ctx.set(valor)


def reset_correlation_id(token: contextvars.Token) -> None:
    """Restaura el correlation_id anterior usando el token de ``set``."""
    correlation_id_ctx.reset(token)


def get_correlation_id() -> Optional[str]:
    """Devuelve el correlation_id del contexto actual, o ``None`` si no hay."""
    return correlation_id_ctx.get()


class CorrelationIdFilter(logging.Filter):
    """Filtro de logging que añade el campo ``correlation_id`` a cada registro.

    Si no hay correlation_id activo, el campo queda como cadena vacía para no
    romper los formatos que lo esperen.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        cid = get_correlation_id()
        record.correlation_id = cid or ""
        return True