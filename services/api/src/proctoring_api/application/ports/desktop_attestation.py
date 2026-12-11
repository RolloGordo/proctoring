"""Comprobar que un latido viene de la app de escritorio (hallazgo AT-20)."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol
from uuid import UUID


class DesktopAttestation(Protocol):
    """Verifica la firma que la app de escritorio pone en cada latido.

    La firma usa una clave que viaja dentro del instalador. **No es infalible**:
    quien desarme la app puede sacarla. Lo que consigue es subir el listón de
    «una línea en la consola del navegador» (AT-20) a «desarmar el instalador»,
    y que el docente vea qué cliente se usó.
    """

    @property
    def enforced(self) -> bool:
        """Si hay clave configurada. Sin clave no se puede exigir la firma."""
        ...

    def verify(
        self, signature: str | None, *, session_id: UUID, student_id: UUID, now: datetime
    ) -> bool:
        """`True` si la firma es válida para ese examen, ese estudiante y esta hora."""
        ...
