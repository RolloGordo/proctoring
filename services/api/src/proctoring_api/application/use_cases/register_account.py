"""Caso de uso: alguien crea su cuenta de docente o de estudiante."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from proctoring_api.application.ports.account_registry import AccountRegistry
from proctoring_api.domain.account import NewAccount
from proctoring_api.domain.user import UserRole


@dataclass(frozen=True, slots=True)
class RegisteredAccount:
    id: UUID
    email: str
    full_name: str
    role: UserRole


class RegisterAccount:
    """Valida los datos en el dominio y crea la cuenta.

    La cuenta queda confirmada: no se envía correo de verificación (el plan
    gratuito de Supabase limita los correos a unos pocos por hora, y una sección
    entera registrándose a la vez se quedaría esperando).
    """

    def __init__(self, registry: AccountRegistry) -> None:
        self._registry = registry

    def execute(
        self,
        *,
        email: str,
        password: str,
        full_name: str,
        role: UserRole,
        student_code: str | None = None,
    ) -> RegisteredAccount:
        cuenta = NewAccount.create(
            email=email,
            password=password,
            full_name=full_name,
            role=role,
            student_code=student_code,
        )
        nuevo = self._registry.create(cuenta)
        return RegisteredAccount(
            id=nuevo, email=cuenta.email, full_name=cuenta.full_name, role=cuenta.role
        )
