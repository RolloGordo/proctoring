"""Limitación de peticiones.

Las pruebas usan una app propia con el límite **activado**: el resto de la suite
corre con él desactivado, porque hace decenas de peticiones seguidas desde el
mismo cliente y chocaría con el límite sin estar probando nada de eso.
"""

from __future__ import annotations

import base64
import json
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from proctoring_api.adapters.inbound.http.rate_limit import Limite
from proctoring_api.config import Settings
from proctoring_api.main import create_app

from tests.conftest import NOW, FixedClock

pytestmark = pytest.mark.integration


def jwt_de(sujeto: str, firma: str = "firma") -> str:
    """Un JWT con ese `sub`. El límite no verifica la firma; la autenticación sí."""
    cabecera = base64.urlsafe_b64encode(b'{"alg":"ES256"}').rstrip(b"=").decode()
    carga = base64.urlsafe_b64encode(json.dumps({"sub": sujeto}).encode()).rstrip(b"=").decode()
    return f"{cabecera}.{carga}.{firma}"


def app_limitada(general: Limite, estrictas: dict[str, Limite] | None = None) -> TestClient:
    app = create_app(
        Settings(
            env="test",
            auth_enabled=False,
            event_repository="memory",
            job_queue="memory",
            rate_limit_enabled=False,  # se añade a mano para controlar los límites
        ),
        clock=FixedClock(NOW),
    )
    from proctoring_api.adapters.inbound.http.rate_limit import RateLimitMiddleware

    app.add_middleware(RateLimitMiddleware, general=general, estrictas=estrictas or {})
    return TestClient(app)


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    with app_limitada(Limite(peticiones=3, ventana_segundos=60)) as c:
        yield c


class TestLimiteGeneral:
    def test_corta_al_pasarse(self, cliente: TestClient) -> None:
        cuerpo = {"title": "Examen", "starts_at": "2026-10-04T10:00:00Z", "duration_minutes": 60}

        codigos = [cliente.post("/api/v1/sessions", json=cuerpo).status_code for _ in range(5)]

        assert codigos[:3] == [201, 201, 201]
        assert codigos[3:] == [429, 429]

    def test_el_429_dice_cuanto_esperar(self, cliente: TestClient) -> None:
        cuerpo = {"title": "Examen", "starts_at": "2026-10-04T10:00:00Z", "duration_minutes": 60}
        for _ in range(3):
            cliente.post("/api/v1/sessions", json=cuerpo)

        respuesta = cliente.post("/api/v1/sessions", json=cuerpo)

        assert respuesta.status_code == 429
        assert "Retry-After" in respuesta.headers
        assert int(respuesta.headers["Retry-After"]) > 0
        assert "Demasiadas peticiones" in respuesta.json()["detail"]

    def test_las_lecturas_no_cuentan(self, cliente: TestClient) -> None:
        # La pantalla en vivo del docente lee a menudo; limitarla estorbaria sin
        # proteger gran cosa, porque lo que cuesta son las escrituras.
        codigos = [cliente.get("/api/v1/sessions").status_code for _ in range(10)]

        assert all(c == 200 for c in codigos)

    def test_el_healthcheck_nunca_se_limita(self, cliente: TestClient) -> None:
        # El contenedor lo consulta cada 15 s; bloquearlo reiniciaria el servicio.
        assert all(cliente.get("/health").status_code == 200 for _ in range(20))


class TestLimiteDelCodigoDeAcceso:
    """La fuerza bruta sobre el codigo de acceso es el riesgo concreto."""

    def test_tiene_su_propio_limite_mas_estricto(self) -> None:
        with app_limitada(
            Limite(peticiones=100, ventana_segundos=60),
            {"/api/v1/sessions/join": Limite(peticiones=2, ventana_segundos=60)},
        ) as cliente:
            codigos = [
                cliente.post("/api/v1/sessions/join", json={"access_code": "ZZZZZZ"}).status_code
                for _ in range(4)
            ]

        # Los dos primeros fallan por codigo inexistente (400), no por limite.
        assert codigos[:2] == [400, 400]
        assert codigos[2:] == [429, 429]

    def test_el_limite_general_no_tapa_al_estricto(self) -> None:
        # Con un general holgado, el estricto tiene que seguir cortando.
        with app_limitada(
            Limite(peticiones=1000, ventana_segundos=60),
            {"/api/v1/sessions/join": Limite(peticiones=1, ventana_segundos=60)},
        ) as cliente:
            cliente.post("/api/v1/sessions/join", json={"access_code": "AAAAAA"})
            segunda = cliente.post("/api/v1/sessions/join", json={"access_code": "BBBBBB"})

        assert segunda.status_code == 429


class TestIdentificacionDelCliente:
    def test_dos_tokens_distintos_no_comparten_cupo(self) -> None:
        """Detrás de la red de una universidad todos comparten IP de salida.

        Limitar por IP castigaría a todos los estudiantes por culpa de uno.
        """
        cuerpo = {"title": "Examen", "starts_at": "2026-10-04T10:00:00Z", "duration_minutes": 60}
        with app_limitada(Limite(peticiones=2, ventana_segundos=60)) as cliente:
            ana = {"Authorization": "Bearer " + jwt_de("ana")}
            luis = {"Authorization": "Bearer " + jwt_de("luis")}

            for _ in range(2):
                cliente.post("/api/v1/sessions", json=cuerpo, headers=ana)

            de_ana = cliente.post("/api/v1/sessions", json=cuerpo, headers=ana)
            de_luis = cliente.post("/api/v1/sessions", json=cuerpo, headers=luis)

        assert de_ana.status_code == 429
        assert de_luis.status_code == 201

    def test_renovar_la_sesion_no_da_cupo_nuevo(self) -> None:
        """SEC-05: cada renovación trae un token distinto, pero es la misma persona.

        Antes la clave era el final del token, y renovar la sesión estrenaba
        cupo: con una cuenta se podía probar códigos de acceso sin el límite de
        diez por minuto.
        """
        cuerpo = {"access_code": "ABC123"}
        estricto = {"/api/v1/sessions/join": Limite(peticiones=2, ventana_segundos=60)}
        with app_limitada(Limite(peticiones=100, ventana_segundos=60), estricto) as cliente:
            codigos = [
                cliente.post(
                    "/api/v1/sessions/join",
                    json=cuerpo,
                    headers={"Authorization": "Bearer " + jwt_de("ana", firma=f"firma{i}")},
                ).status_code
                for i in range(3)
            ]

        assert codigos[-1] == 429

    def test_tokens_basura_distintos_comparten_la_ventana_de_la_ip(self) -> None:
        """Sin `sub` legible no hay persona: cuenta como anónimo, por IP."""
        cuerpo = {"title": "Examen", "starts_at": "2026-10-04T10:00:00Z", "duration_minutes": 60}
        with app_limitada(Limite(peticiones=2, ventana_segundos=60)) as cliente:
            codigos = [
                cliente.post(
                    "/api/v1/sessions", json=cuerpo, headers={"Authorization": f"Bearer basura{i}"}
                ).status_code
                for i in range(3)
            ]

        assert codigos[-1] == 429


class TestVentanaDeslizante:
    def test_cuenta_por_ventana_y_no_por_bloques(self) -> None:
        """Contar por bloques fijos deja pasar el doble en el cambio de bloque."""
        from proctoring_api.adapters.inbound.http.rate_limit import VentanaDeslizante

        ventana = VentanaDeslizante()
        limite = Limite(peticiones=2, ventana_segundos=60)

        assert ventana.admite("x", limite)[0] is True
        assert ventana.admite("x", limite)[0] is True
        admitida, espera = ventana.admite("x", limite)

        assert admitida is False
        assert 0 < espera <= 61

    def test_claves_distintas_no_se_estorban(self) -> None:
        from proctoring_api.adapters.inbound.http.rate_limit import VentanaDeslizante

        ventana = VentanaDeslizante()
        limite = Limite(peticiones=1, ventana_segundos=60)

        assert ventana.admite("a", limite)[0] is True
        assert ventana.admite("b", limite)[0] is True
        assert ventana.admite("a", limite)[0] is False


def test_el_limite_viene_activado_por_defecto() -> None:
    # Si la variable falta en un despliegue, se protege.
    assert Settings(_env_file=None).rate_limit_enabled is True  # type: ignore[call-arg]


class TestTokensFalsos:
    """AS-H07: un token con firma falsa no gasta el cupo de la persona del `sub`."""

    def test_tokens_falsos_no_bloquean_a_la_victima(self) -> None:
        from fastapi import FastAPI
        from fastapi.testclient import TestClient as Cliente

        from proctoring_api.adapters.inbound.http.rate_limit import RateLimitMiddleware

        autentico = jwt_de("victima", firma="firma-buena")

        def verificar(token: str) -> str | None:
            return "victima" if token == autentico else None

        app = FastAPI()

        @app.post("/api/v1/sessions/join")
        def unirse() -> dict[str, str]:
            return {"ok": "si"}

        app.add_middleware(
            RateLimitMiddleware,
            general=Limite(peticiones=100, ventana_segundos=60),
            estrictas={"/api/v1/sessions/join": Limite(peticiones=3, ventana_segundos=60)},
            verificar_sujeto=verificar,
        )
        with Cliente(app) as atacante:
            falsos = [
                atacante.post(
                    "/api/v1/sessions/join",
                    headers={"Authorization": "Bearer " + jwt_de("victima", firma=f"falsa{i}")},
                ).status_code
                for i in range(5)
            ]
            # El atacante agota su propia ventana (la de su IP)...
            assert falsos[-1] == 429
            # ...pero la víctima, con su token auténtico, sigue entrando.
            victima = atacante.post(
                "/api/v1/sessions/join", headers={"Authorization": "Bearer " + autentico}
            )
        assert victima.status_code == 200
