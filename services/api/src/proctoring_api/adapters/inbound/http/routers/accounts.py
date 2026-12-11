"""Registro público de cuentas: `POST /api/v1/accounts`."""

from __future__ import annotations

from fastapi import APIRouter, status

from proctoring_api.adapters.inbound.http.dependencies import RegisterAccountDep
from proctoring_api.adapters.inbound.http.schemas import (
    ErrorResponse,
    RegisterAccountRequest,
    RegisteredAccountResponse,
)
from proctoring_api.domain.user import UserRole

router = APIRouter(prefix="/api/v1", tags=["accounts"])


@router.post(
    "/accounts",
    status_code=status.HTTP_201_CREATED,
    response_model=RegisteredAccountResponse,
    summary="Crear una cuenta de docente o de estudiante",
    responses={
        400: {"model": ErrorResponse, "description": "Un dato no es válido; el mensaje dice cuál"},
        409: {"model": ErrorResponse, "description": "Ya hay una cuenta con ese correo"},
        429: {"model": ErrorResponse, "description": "Demasiados registros desde la misma red"},
    },
)
def register_account(
    payload: RegisterAccountRequest, use_case: RegisterAccountDep
) -> RegisteredAccountResponse:
    """Sin token: quien se registra todavía no tiene cuenta. Después inicia sesión normal."""
    cuenta = use_case.execute(
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        role=UserRole(payload.role),
        student_code=payload.student_code,
    )
    return RegisteredAccountResponse(
        id=cuenta.id, email=cuenta.email, full_name=cuenta.full_name, role=cuenta.role.value
    )
