"""Registro de una cuenta nueva: qué datos se aceptan y por qué.

Regla **pura**: no sabe de Supabase ni de HTTP. La web valida lo mismo para
avisar antes, pero la que manda es esta: un cliente puede saltarse la web.

El rol lo elige quien se registra (decisión del PM del 10/12/2026). Es un riesgo
aceptado y documentado: cualquiera puede crearse una cuenta de docente. Lo que
limita el daño es que un docente solo ve lo suyo: sus exámenes, sus cursos y los
estudiantes que entraron con su código.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from proctoring_api.domain.errors import DomainError
from proctoring_api.domain.user import UserRole

#: Lo que pide la mayoría de guías (NIST SP 800-63B): longitud antes que
#: complejidad. Con una letra y un número se descartan las claves de un solo tipo.
MIN_PASSWORD = 8
MAX_PASSWORD = 72  # bcrypt, que usa Supabase Auth, ignora lo que pasa de 72 bytes
MIN_NAME, MAX_NAME = 3, 120
#: Correo: forma razonable, no la RFC completa. Lo demás lo comprueba Auth.
_CORREO = re.compile(r"^[^\s@]+@[^\s@]+\.[A-Za-z]{2,}$")
#: Nombre: letras (con tildes y ñ), espacios, guion y apóstrofo. Sin números ni
#: signos: un nombre de persona, no un usuario de red social.
_NOMBRE = re.compile(r"^[^\W\d_]+(?:[ '\-][^\W\d_]+)*$")
_CODIGO = re.compile(r"^\d{6,12}$")


class InvalidAccountError(DomainError):
    """Un dato del registro no es válido. El mensaje dice cuál y qué hacer."""


class EmailAlreadyRegisteredError(DomainError):
    """Ya hay una cuenta con ese correo."""


@dataclass(frozen=True, slots=True)
class NewAccount:
    """Una cuenta lista para crear, con sus datos ya normalizados."""

    email: str
    password: str
    full_name: str
    role: UserRole
    student_code: str | None = None

    @classmethod
    def create(
        cls,
        *,
        email: str,
        password: str,
        full_name: str,
        role: UserRole,
        student_code: str | None = None,
    ) -> NewAccount:
        """Valida y normaliza. Lanza `InvalidAccountError` con un mensaje claro.

        Normaliza lo que una persona escribe sin querer: espacios de sobra en el
        nombre, mayúsculas en el correo, el código con espacios.
        """
        correo = email.strip().lower()
        if not _CORREO.match(correo) or len(correo) > 254:
            raise InvalidAccountError(
                "El correo no tiene un formato válido (por ejemplo, nombre@upao.edu.pe)."
            )

        nombre = " ".join(unicodedata.normalize("NFC", full_name).split())
        if not MIN_NAME <= len(nombre) <= MAX_NAME:
            raise InvalidAccountError(
                f"El nombre debe tener entre {MIN_NAME} y {MAX_NAME} caracteres."
            )
        if not _NOMBRE.match(nombre):
            raise InvalidAccountError(
                "El nombre solo puede tener letras, espacios, guiones y apóstrofos."
            )
        if len(nombre.split()) < 2:
            raise InvalidAccountError("Escribe tu nombre y al menos un apellido.")

        if len(password) < MIN_PASSWORD:
            raise InvalidAccountError(
                f"La contraseña debe tener al menos {MIN_PASSWORD} caracteres."
            )
        if len(password.encode()) > MAX_PASSWORD:
            raise InvalidAccountError(f"La contraseña no puede pasar de {MAX_PASSWORD} caracteres.")
        if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
            raise InvalidAccountError("La contraseña debe tener al menos una letra y un número.")
        if password.strip() != password:
            raise InvalidAccountError("La contraseña no puede empezar ni terminar con espacios.")

        codigo = (student_code or "").replace(" ", "") or None
        if role is UserRole.TEACHER:
            codigo = None
        elif codigo is not None and not _CODIGO.match(codigo):
            raise InvalidAccountError(
                "El código de estudiante debe tener solo números (de 6 a 12 dígitos)."
            )

        return cls(
            email=correo, password=password, full_name=nombre, role=role, student_code=codigo
        )
