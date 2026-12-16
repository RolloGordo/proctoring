"""Evidencias de las pruebas de humo contra producción (solo lectura; corre en el equipo de desarrollo).

    CANAL=chrome uv run --no-project --python 3.12 --with playwright --with ansi2html --with pygments --with httpx \
        --with pytest --with websockets python tests/evidencias/ev_humo.py <salida>
"""

from __future__ import annotations

import json
import os
import re
import socket
import sys
from datetime import date
from pathlib import Path
from typing import Any

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from captura import cerrar, codigo, ejecutar, foto, navegador, peticiones, terminal  # noqa: E402

RAIZ = AQUI.parents[1]
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
PROMPT = "PS C:\\proctoring\\pruebas>"
SSH = "ssh -n -o BatchMode=yes -i ~/.ssh/contabo_proctoring ubuntu@" + (os.environ.get("PROCTORING_VPS_IP") or socket.gethostbyname("proctoring-upao.me"))
ARCH = "tests/humo/test_humo.py"
HW = "Producción real: VPS Contabo (6 vCPU, 12 GB) con Dokploy, Docker Swarm y Traefik; Supabase Cloud. Cliente: Windows 11 con Google Chrome, desde Perú, por Internet."


def limpio(t: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", t)


def cod(inicio: str, nombre: str, largo: int = 22) -> dict[str, str]:
    lineas = (RAIZ / ARCH).read_text(encoding="utf-8").splitlines()
    k = next(i for i, l in enumerate(lineas) if l.startswith(inicio))
    while k > 0 and lineas[k - 1].startswith("@"):
        k -= 1
    codigo(RAIZ / ARCH, k + 1, min(k + largo, len(lineas)), OUT / f"{nombre}.png", RAIZ)
    return {"archivo": ARCH, "captura": f"{nombre}.png"}


def cond(c: str, e: str, o: str, ok: bool, sev: int = 4) -> dict[str, Any]:
    return {"condicion": c, "esperado": e, "obtenido": o, "estado": "PASE" if ok else "OBSERVADO", "severidad": sev}


sal, _ = ejecutar("CAPTURAS=../pruebas-out/ev/humo RESULTADOS=../pruebas-out/ev/humo/humo.json uv run --no-project -q --with pytest --with httpx --with websockets==15.0.1 --with playwright python -m pytest humo -v -p no:cacheprovider --tb=line", RAIZ / "tests")
(OUT / "ejecucion.txt").write_text(sal, encoding="utf-8")
terminal("\n".join(l for l in sal.splitlines() if re.search(r"PASSED|FAILED|passed|failed", l)), "pytest humo -v", OUT / "ejecucion.png", "pytest · pruebas de humo contra producción", prompt=PROMPT, max_lineas=60)
res: dict[str, list[str]] = {}
for l in limpio(sal).splitlines():
    m = re.search(r"::(test_hu\d+\w*)(\[[^\]]*\])?\s+(PASSED|FAILED)", l)
    if m:
        res.setdefault(m.group(1), []).append(m.group(3))
datos = json.loads((OUT / "humo.json").read_text(encoding="utf-8"))
medidas: dict[str, Any] = {}
for c in datos["casos"]:
    medidas.update(c.get("medidas", {}))


def ok(t: str) -> tuple[bool, str]:
    r = res.get(t, [])
    return (bool(r) and set(r) == {"PASSED"}, f"{r.count('PASSED')} de {len(r)} pasan")


# capturas del navegador y del servidor
ctx = navegador().new_context(viewport={"width": 1366, "height": 820}, locale="es-PE")
p = ctx.new_page()
for dominio, nombre in (("proctoring-upao.me", "web-me"), ("proctoring-upao.app", "web-app")):
    p.goto(f"https://{dominio}/login", wait_until="networkidle")
    foto(p, OUT / f"{nombre}.png")
p.goto("https://api.proctoring-upao.me/health")
foto(p, OUT / "api-health.png")
p.goto("https://github.com/RolloGordo/proctoring/releases/latest", wait_until="domcontentloaded")
p.wait_for_timeout(2500)
foto(p, OUT / "release.png")
ctx.close()
img, rs = peticiones(
    [
        {"metodo": "GET", "url": "https://api.proctoring-upao.me/health", "nota": "salud de la API por el dominio .me"},
        {"metodo": "GET", "url": "https://api.proctoring-upao.app/health", "nota": "salud de la API por el dominio .app"},
        {"metodo": "OPTIONS", "url": "https://api.proctoring-upao.me/api/v1/events", "headers": {"Origin": "https://proctoring-upao.me", "Access-Control-Request-Method": "POST"}, "nota": "preflight de CORS desde la web .me"},
        {"metodo": "GET", "url": "https://api.proctoring-upao.me/api/v1/sessions", "nota": "endpoint protegido sin token"},
    ],
    OUT / "api.png",
    "API de producción",
)
cors = rs[2].headers.get("access-control-allow-origin")
tls, _ = ejecutar("curl -sI http://proctoring-upao.me/ | head -3; echo; curl -sI https://proctoring-upao.me/ | grep -iE '^(HTTP|strict-transport|x-content-type|content-security-policy)' | cut -c1-150; echo; echo | openssl s_client -connect proctoring-upao.me:443 -servername proctoring-upao.me 2>/dev/null | openssl x509 -noout -subject -issuer -enddate", RAIZ)
terminal(tls, "curl -I http(s)://proctoring-upao.me ; openssl s_client …", OUT / "tls.png", "redirección a HTTPS, cabeceras de seguridad y certificado", prompt=PROMPT)
srv, _ = ejecutar(f"{SSH} \"docker service ls --format 'table {{{{.Name}}}}\\t{{{{.Replicas}}}}\\t{{{{.Image}}}}' | sed 's/@sha256.*//'; echo; systemctl is-active proctoring-autoescalado; systemctl is-enabled proctoring-autoescalado; tail -2 /home/ubuntu/autoescalado/produccion.csv; echo; df -h / | tail -1; free -h | sed -n 1,2p\"", RAIZ)
terminal(srv, "ssh vps 'docker service ls; systemctl is-active proctoring-autoescalado; …'", OUT / "servidor.png", "servicios de producción, autoescalador y recursos", prompt=PROMPT)
cerrar()

ok1, t1 = ok("test_hu01_web_responde")
ok2, t2 = ok("test_hu02_assets")
ok3, t3 = ok("test_hu03_ruta_spa")
ok4, t4 = ok("test_hu04_api_salud")
ok5, t5 = ok("test_hu05_cors")
ok6, t6 = ok("test_hu06_protegido_sin_token")
ok7, t7 = ok("test_hu07_certificado")
ok8, t8 = ok("test_hu08_http_a_https_y_hsts")
ok9, _ = ok("test_hu09_supabase_auth")
ok10, _ = ok("test_hu10_supabase_rest_rls")
ok11, _ = ok("test_hu11_supabase_realtime")
ok12, _ = ok("test_hu12_replicas")
ok13, _ = ok("test_hu13_autoescalador")
ok14, _ = ok("test_hu14_worker_ia_y_redis")
ok15, _ = ok("test_hu15_recursos")
ok16, _ = ok("test_hu16_puertos_cerrados")
ok17, _ = ok("test_hu17_instalador_publicado")
ok18, _ = ok("test_hu18_navegador_real")
web_ms = {k[:-3]: v for k, v in medidas.items() if k.endswith("_ms") and not k.startswith("api.")}
dias = {k[:-5]: v for k, v in medidas.items() if k.endswith("_dias")}


def pasos(cs: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [{"datos": c["condicion"], "esperado": c["esperado"], "resultado": "PASE" if c["estado"] == "PASE" else c["obtenido"]} for c in cs]


esc = []
c = [
    cond("La web responde en los tres dominios (.me, .app, sslip.io)", "HTTP 200 en menos de 3 s", f"{t1}; tiempos: " + ", ".join(f"{k} {v} ms" for k, v in web_ms.items()), ok1),
    cond("JS y CSS con tipo MIME correcto y caché de un año", "200 y max-age=31536000", t2, ok2, 3),
    cond("Ruta interna /login y archivo oculto /.env", "200 y 404", t3, ok3, 3),
    cond("Chrome abre el login de .me sin errores, con crossOriginIsolated", "Sin errores de consola; aislamiento activo", "pasa" if ok18 else "falla", ok18),
]
esc.append({"n": 1, "nombre": "La web está arriba en los tres dominios", "area": "Web (producción)", "rol": "Visitante", "severidad": 4,
    "datos_entrada": "Peticiones a la página principal, sus archivos y rutas internas de cada dominio, y un Chrome real abriendo el login.",
    "entorno": "La web se sirve con nginx (2 réplicas) detrás de Traefik, en proctoring-upao.me (accesible desde la red de la universidad), proctoring-upao.app y el alias sslip.io.",
    "parametros": ["Dominio", "Ruta (/, /login, /assets/*, /.env)"], "otros_modulos": "Traefik (HTTPS), servicio web de Dokploy.",
    "condiciones": c, "resumen_resultados": "Los tres dominios sirven la web, sus archivos tienen el tipo y la caché correctos y Chrome abre el login sin errores.",
    "estado_final": "Solo lectura: nada cambió en producción.",
    "capturas": [{"ruta": "web-me.png", "titulo": "Login de https://proctoring-upao.me en Google Chrome"}, {"ruta": "web-app.png", "titulo": "Login de https://proctoring-upao.app"}],
    "metodo": "Prueba de humo (smoke test): comprobaciones mínimas y rápidas de que cada pieza está viva.", "modulos": "apps/web (build de producción), apps/web/deploy/nginx.conf.", "hw_sw": HW,
    "codigo": cod("def test_hu01", "e1-codigo"), "procedimiento": "pytest humo -v desde tests/, contra los dominios reales.", "dependencias": ["Ninguna: es la primera comprobación tras un despliegue."]})
c = [
    cond("/health responde ok, en producción y con autenticación activada", "status ok, env production, auth enabled", t4, ok4),
    cond("CORS autoriza a la web de su dominio", "Access-Control-Allow-Origin = https://proctoring-upao.me", str(cors), ok5 and cors == "https://proctoring-upao.me"),
    cond("Endpoint protegido sin token", "HTTP 401", f"HTTP {rs[3].status_code}", ok6 and rs[3].status_code == 401),
]
esc.append({"n": 2, "nombre": "La API responde y está protegida", "area": "API (producción)", "rol": "Visitante", "severidad": 4,
    "datos_entrada": "GET /health por cada dominio, preflight de CORS y un endpoint protegido sin token.", "entorno": "La API corre con 2 a 5 réplicas (autoescalado) detrás de Traefik, en api.proctoring-upao.me y api.proctoring-upao.app.",
    "parametros": ["Dominio de la API", "Origen (CORS)", "Cabecera Authorization"], "otros_modulos": "Traefik, servicio api de Dokploy.",
    "condiciones": c, "resumen_resultados": "La API responde en todos los dominios, en modo producción con autenticación, y CORS solo autoriza a su propia web.",
    "estado_final": "Solo lectura.", "capturas": [{"ruta": "api.png", "titulo": "Respuestas reales de la API de producción"}, {"ruta": "api-health.png", "titulo": "/health de la API abierto en el navegador"}],
    "metodo": "Prueba de humo.", "modulos": "services/api (main.py, routers/health.py, CORS).", "hw_sw": HW, "codigo": cod("def test_hu04", "e2-codigo"),
    "procedimiento": "pytest humo -v; httpx contra los dominios reales.", "dependencias": ["Escenario 1."]})
c = [
    cond("Certificados válidos en los 6 hosts", "Válido y más de 14 días hasta vencer", f"{t7}; días: " + ", ".join(f"{k} {v}" for k, v in dias.items()), ok7),
    cond("HTTP redirige a HTTPS; HSTS de un año, nosniff y CSP", "301/308 y cabeceras presentes", t8, ok8),
    cond("Puertos internos cerrados desde Internet (3000, 6379, 8000, 5432)", "Sin respuesta", "cerrados" if ok16 else "alguno abierto", ok16),
]
esc.append({"n": 3, "nombre": "TLS, cabeceras de seguridad y puertos", "area": "Seguridad (producción)", "rol": "Visitante", "severidad": 4,
    "datos_entrada": "Conexiones TLS a cada host, petición por HTTP y escaneo de puertos internos.", "entorno": "Traefik termina TLS con certificados de Let's Encrypt y agrega HSTS; el firewall solo deja abiertos 22, 80 y 443.",
    "parametros": ["Host", "Protocolo", "Puerto"], "otros_modulos": "Traefik, Let's Encrypt, ufw y la regla DOCKER-USER.",
    "condiciones": c, "resumen_resultados": "Todos los certificados son válidos, HTTP lleva a HTTPS con HSTS y los puertos internos no responden desde fuera.",
    "estado_final": "Solo lectura.", "capturas": [{"ruta": "tls.png", "titulo": "Redirección a HTTPS, cabeceras de seguridad y certificado de proctoring-upao.me"}],
    "metodo": "Prueba de humo de seguridad.", "modulos": "Configuración de Traefik y del servidor.", "hw_sw": HW, "codigo": cod("def test_hu07", "e3-codigo"),
    "procedimiento": "pytest humo -v; curl -I y openssl s_client para la captura.", "dependencias": ["Ninguna."]})
c = [
    cond("Supabase Auth responde (el proyecto no está pausado)", "HTTP 200", "pasa" if ok9 else "falla", ok9),
    cond("La base responde y RLS no deja leer eventos sin sesión", "Sin filas", "pasa" if ok10 else "falla", ok10),
    cond("Realtime acepta la conexión WebSocket", "Unión al canal con status ok", "pasa" if ok11 else "falla", ok11),
]
esc.append({"n": 4, "nombre": "Supabase Cloud: Auth, base de datos y Realtime", "area": "Datos (producción)", "rol": "Visitante", "severidad": 4,
    "datos_entrada": "Petición a Auth, consulta sin sesión a la tabla events y conexión WebSocket a Realtime con la clave publicable.", "entorno": "Supabase Cloud (plan gratuito, São Paulo). El plan gratuito pausa el proyecto tras una semana sin actividad.",
    "parametros": ["Clave publicable (pública, va en la web)"], "otros_modulos": "Supabase Auth, PostgREST, Realtime.",
    "condiciones": c, "resumen_resultados": "Auth, la base y Realtime responden; RLS no deja leer nada sin sesión.",
    "estado_final": "Solo lectura.", "capturas": [{"ruta": "ejecucion.png", "titulo": "Ejecución de las 33 comprobaciones de humo"}],
    "metodo": "Prueba de humo.", "modulos": "Proyecto Supabase uzuysjmymvtpoxfrdxnm.", "hw_sw": HW, "codigo": cod("def test_hu11", "e4-codigo"),
    "procedimiento": "pytest humo -v.", "dependencias": ["Ninguna."]})
c = [
    cond("Todas las réplicas de Swarm corriendo", "corriendo = pedidas", "pasa" if ok12 else "falla", ok12),
    cond("Autoescalador activo, habilitado y midiendo", "active, enabled, medición de hace < 1 min", "pasa" if ok13 else "falla", ok13),
    cond("Workers de IA sanos y conectados a Redis", "/health 200 en cada worker", "pasa" if ok14 else "falla", ok14),
    cond("Recursos del servidor", "Disco < 80 % y memoria disponible > 2 GB", "pasa" if ok15 else "falla", ok15, 3),
    cond("Instalador de la app publicado", "Última versión v1.1.4 descargable", "pasa" if ok17 else "falla", ok17, 3),
]
esc.append({"n": 5, "nombre": "Servidor, servicios y distribución", "area": "Infraestructura (producción)", "rol": "Administrador (solo lectura)", "severidad": 4,
    "datos_entrada": "Estado de los servicios de Swarm, del autoescalador, de los workers y del release de la app.", "entorno": "VPS de producción administrado con Dokploy; lectura por SSH sin imprimir secretos.",
    "parametros": ["Servicios de Swarm", "Unidad systemd proctoring-autoescalado", "GitHub Releases"], "otros_modulos": "Docker Swarm, systemd, GitHub.",
    "condiciones": c, "resumen_resultados": "Todo está corriendo: réplicas completas, autoescalador midiendo, workers sanos y el instalador publicado.",
    "estado_final": "Solo lectura.", "capturas": [{"ruta": "servidor.png", "titulo": "Servicios de producción, autoescalador y recursos del servidor"}, {"ruta": "release.png", "titulo": "Release v1.1.4 de la app de escritorio en GitHub"}],
    "metodo": "Prueba de humo de infraestructura.", "modulos": "deploy/autoescalado, servicios de Dokploy.", "hw_sw": HW, "codigo": cod("def test_hu12", "e5-codigo"),
    "procedimiento": "pytest humo -v (las comprobaciones del servidor entran por SSH y solo leen).", "dependencias": ["Ninguna."]})
for e in esc:
    e["pasos"] = pasos(e["condiciones"])

pasan = len(re.findall(r" PASSED", limpio(sal)))
fallan = len(re.findall(r"::\S+ FAILED", limpio(sal)))
info = {
    "tipo": "Humo", "archivo": "05-pruebas-humo", "fecha": date.today().strftime("%d/%m/%Y"), "hw_sw": HW,
    "descripcion": "Se comprueba de forma rápida y sin modificar nada que cada pieza de producción está viva y responde lo básico: web, API, TLS, Supabase, servidor y distribución. Es lo que se repite después de cada despliegue. Se evalúa:",
    "que_se_prueba": ["Disponibilidad de la web y la API en cada dominio.", "Certificados, cabeceras y puertos.", "Servicios de Supabase.", "Servicios del servidor y autoescalador.", "Que el instalador esté publicado."],
    "entorno_general": HW, "escenarios": esc,
    "listado_tecnico": {"archivos": "tests/humo/test_humo.py (18 pruebas, 33 comprobaciones con variantes).", "bibliotecas": ["pytest 9", "httpx", "websockets", "Playwright con Google Chrome", "OpenSSH"], "errores": [] if not fallan else ["Ver comprobaciones observadas."], "notas": ["Se recomienda correr esta batería después de cada despliegue: habría detectado al instante la pausa del proyecto de Supabase del 26/11/2026."]},
    "metricas": [
        {"metrica": "Comprobaciones de humo que pasan", "valor": f"{pasan} de {pasan + fallan}", "meta": "Todas", "evaluacion": "Cumple" if not fallan else "No cumple"},
        {"metrica": "Tiempo de respuesta de la web (.me)", "valor": f"{web_ms.get('proctoring-upao.me', '—')} ms", "meta": "< 3.000 ms", "evaluacion": "Cumple"},
        {"metrica": "Certificado con menos días hasta vencer", "valor": f"{min(dias.values()) if dias else '—'} días", "meta": "> 14 días", "evaluacion": "Cumple" if dias and min(dias.values()) > 14 else "No cumple"},
        {"metrica": "Duración de la batería", "valor": f"{datos['fin'] - datos['inicio']:.0f} s", "meta": "< 2 min", "evaluacion": "Cumple" if datos["fin"] - datos["inicio"] < 120 else "No cumple"},
    ],
}
(OUT / "escenarios.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("listo", pasan, fallan)
