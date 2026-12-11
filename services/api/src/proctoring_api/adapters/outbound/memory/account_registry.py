"""Registro de cuentas en memoria: para pruebas y desarrollo local sin Supabase."""

from __future__ import annotations

import threading
from uuid import UUID, uuid4

from proctoring_api.adapters.outbound.memory.profile_repository import InMemoryProfileRepository
from proctoring_api.domain.account import (
    EmailAlreadyRegisteredError,
    InvalidAccountError,
    NewAccount,
)
from proctoring_api.domain.user import ProfileSummary


class InMemoryAccountRegistry:
    """Guarda las cuentas en un diccionario y las publica en el repositorio de perfiles."""

    def __init__(self, profiles: InMemoryProfileRepository | None = None) -> None:
        self._profiles = profiles
        self._por_correo: dict[str, UUID] = {}
        self._codigos: set[str] = set()
        self.contrasenas: dict[UUID, str] = {}
        self._lock = threading.Lock()

    def create(self, account: NewAccount) -> UUID:
        with self._lock:
            if account.email in self._por_correo:
                raise EmailAlreadyRegisteredError(
                    "Ya hay una cuenta con ese correo. Inicia sesión o recupera tu contraseña."
                )
            if account.student_code and account.student_code in self._codigos:
                raise InvalidAccountError(
                    "Ese código de estudiante ya está registrado en otra cuenta."
                )
            uid = uuid4()
            self._por_correo[account.email] = uid
            if account.student_code:
                self._codigos.add(account.student_code)
            self.contrasenas[uid] = account.password
        if self._profiles is not None:
            self._profiles.add_profile(
                ProfileSummary(
                    id=uid, role=account.role, email=account.email, full_name=account.full_name
                )
            )
        return uid
