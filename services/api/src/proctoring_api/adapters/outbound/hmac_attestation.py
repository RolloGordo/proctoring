"""Firma HMAC de la app de escritorio.

La app manda en la cabecera `X-Proctoring-Desktop` el valor
`v1.<segundos unix>.<hmac-sha256 hex>`, donde el HMAC se calcula con la clave
compartida sobre `"<session_id>.<student_id>.<segundos>"`. Se acepta con hasta
5 minutos de diferencia de reloj; fuera de eso es una firma vieja reutilizada.

La misma cuenta está en `apps/desktop/src/main/latido.ts`.
"""

from __future__ import annotations

import hashlib
import hmac
from datetime import datetime
from uuid import UUID

#: Diferencia de reloj aceptada entre el equipo del estudiante y la API.
MAX_SKEW_SECONDS = 300


def sign(key: str, *, session_id: UUID, student_id: UUID, timestamp: int) -> str:
    mensaje = f"{session_id}.{student_id}.{timestamp}".encode()
    firma = hmac.new(key.encode(), mensaje, hashlib.sha256).hexdigest()
    return f"v1.{timestamp}.{firma}"


class HmacDesktopAttestation:
    def __init__(self, key: str | None) -> None:
        self._key = key or None

    @property
    def enforced(self) -> bool:
        return self._key is not None

    def verify(
        self, signature: str | None, *, session_id: UUID, student_id: UUID, now: datetime
    ) -> bool:
        if self._key is None or not signature:
            return False
        partes = signature.split(".")
        if len(partes) != 3 or partes[0] != "v1" or not partes[1].isdigit():
            return False
        momento = int(partes[1])
        if abs(now.timestamp() - momento) > MAX_SKEW_SECONDS:
            return False
        esperada = sign(self._key, session_id=session_id, student_id=student_id, timestamp=momento)
        return hmac.compare_digest(esperada, signature)
