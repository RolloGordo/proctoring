"""Puerto para crear cuentas en el proveedor de identidad."""

from __future__ import annotations

from typing import Protocol
from uuid import UUID

from proctoring_api.domain.account import NewAccount


class AccountRegistry(Protocol):
    """Crea la cuenta en Auth y deja su perfil con el rol y los datos elegidos."""

    def create(self, account: NewAccount) -> UUID:
        """Crea la cuenta y devuelve su id.

        Raises:
            EmailAlreadyRegisteredError: si el correo ya tiene cuenta.
            InvalidAccountError: si el código de estudiante ya es de otra persona.
        """
        ...
