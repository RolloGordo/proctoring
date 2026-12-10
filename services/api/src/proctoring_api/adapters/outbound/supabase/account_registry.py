"""Crear cuentas en Supabase Auth con la API de administración (service role).

Se crean ya confirmadas y luego se completa su fila de `profiles` (rol, nombre,
código de estudiante). El trigger de la base crea esa fila como estudiante; solo
la service role puede cambiar el rol (trigger `profiles_prevent_role_change`).

Si completar el perfil falla (por ejemplo, el código de estudiante ya es de otra
persona), la cuenta recién creada se borra: no queda una cuenta a medias.
"""

from __future__ import annotations

import logging
from uuid import UUID

from postgrest.exceptions import APIError
from supabase import Client
from supabase_auth.errors import AuthApiError

from proctoring_api.domain.account import (
    EmailAlreadyRegisteredError,
    InvalidAccountError,
    NewAccount,
)

logger = logging.getLogger(__name__)


class SupabaseAccountRegistry:
    def __init__(self, client: Client) -> None:
        self._client = client

    def create(self, account: NewAccount) -> UUID:
        try:
            respuesta = self._client.auth.admin.create_user(
                {
                    "email": account.email,
                    "password": account.password,
                    "email_confirm": True,
                    "user_metadata": {"full_name": account.full_name},
                }
            )
        except AuthApiError as fallo:
            texto = f"{getattr(fallo, 'code', '')} {fallo}".lower()
            if "exists" in texto or "already" in texto:
                raise EmailAlreadyRegisteredError(
                    "Ya hay una cuenta con ese correo. Inicia sesión o recupera tu contraseña."
                ) from fallo
            if "password" in texto:
                raise InvalidAccountError(
                    "La contraseña no cumple la política de seguridad."
                ) from fallo
            raise
        usuario = respuesta.user
        uid = UUID(str(usuario.id))
        cambios: dict[str, str] = {"role": account.role.value, "full_name": account.full_name}
        if account.student_code:
            cambios["student_code"] = account.student_code
        try:
            self._client.table("profiles").update(cambios).eq("id", str(uid)).execute()
        except APIError as fallo:
            # Deshacer: sin perfil completo, la cuenta no debe quedar creada.
            try:
                self._client.auth.admin.delete_user(str(uid))
            except Exception:
                logger.exception("No se pudo borrar la cuenta a medio crear %s", uid)
            if "student_code" in str(fallo) or "23505" in str(fallo):
                raise InvalidAccountError(
                    "Ese código de estudiante ya está registrado en otra cuenta."
                ) from fallo
            raise
        return uid
