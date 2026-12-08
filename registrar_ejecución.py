"""Genera docs/registro_ejecucion.md con la evidencia de una corrida.

Uso:
    python registrar_ejecucion.py

Escribe solo la zona automática (entre AUTO:INICIO y AUTO:FIN).
Lo que escribas fuera de esa zona se conserva.
"""

from __future__ import annotations

import datetime
import importlib
import json
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REGISTRO = Path("docs/registro_ejecucion.md")
BITACORA = Path("docs/bitacora_ajustes.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Declara aquí el modo real de cada pieza en esta ejecución ("real", "simulado" o "respaldo").
COMPONENTES: list[tuple[str, str, str]] = [
    (
        "Interfaz web",
        "real",
        "contenedor interfaz (puerto 8080, consume API_URL)",
    ),
    (
        "API CredIA",
        "real",
        "contenedor api (FastAPI, puerto 8000)",
    ),
    (
        "Motor de reglas y ratios",
        "simulado",
        "cálculo determinista en memoria (servicio/logica.py)",
    ),
    (
        "Datos de evaluación",
        "simulado",
        "casos y finanzas en memoria (escenarios.py / logica.py)",
    ),
]

DETALLE_MODELO: dict[str, str] = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real no esta listo",
    "real": "modelo real de Gemini",
    "ninguno": "ningun modelo disponible",
}

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Lo que viste al ejecutar y que las cifras no dicen.

## Qué no se probó

[COMPLETAR] Lo que esta ejecución no demuestra, en una o dos frases.

## Siguiente paso

[COMPLETAR] Una sola acción concreta para la próxima iteración.
"""


def comando(*args: str) -> tuple[int, str]:
    try:
        r = subprocess.run(args, capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        return 127, str(exc)
    return r.returncode, (r.stdout + "\n" + r.stderr).strip()


def commit_del_codigo() -> str:
    codigo, hash_corto = comando("git", "rev-parse", "--short", "HEAD")
    if codigo != 0 or not hash_corto:
        return "sin repositorio git"
    _, cambios = comando(
        "git", "status", "--porcelain", "--", ".", f":!{REGISTRO}"
    )
    estado = "con cambios sin confirmar" if cambios.strip() else "sin cambios"
    return f"{hash_corto} ({estado})"


def _parsear_filas_compose(texto: str) -> list[dict[str, Any]]:
    limpio = texto.strip()
    if not limpio:
        return []
    try:
        data = json.loads(limpio)
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict):
            return [data]
    except json.JSONDecodeError:
        pass

    filas: list[dict[str, Any]] = []
    for ln in limpio.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            item = json.loads(ln)
            if isinstance(item, dict):
                filas.append(item)
        except json.JSONDecodeError:
            continue
    return filas


def imagenes() -> str:
    codigo, texto = comando("docker", "compose", "ps", "--format", "json")
    if codigo != 0:
        return "no disponible (docker compose)"
    filas = _parsear_filas_compose(texto)
    if not filas:
        return "sin servicios activos"
    resumen = []
    for f in filas:
        imagen = str(f.get("Image") or f.get("Service") or "servicio")
        estado = str(f.get("Health") or f.get("State") or "desconocido")
        resumen.append(f"{imagen} ({estado})")
    return ", ".join(resumen)


def pruebas() -> tuple[int, int]:
    _, texto = comando(sys.executable, "-m", "pytest", "-q")
    pasan = re.search(r"(\d+)\s+passed", texto)
    fallan = re.search(r"(\d+)\s+failed", texto)
    return (
        int(pasan.group(1)) if pasan else 0,
        int(fallan.group(1)) if fallan else 0,
    )


def iteraciones() -> tuple[int, int]:
    if not BITACORA.exists():
        return 0, 0
    filas = [
        ln
        for ln in BITACORA.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2:3].isdigit()
    ]
    conservadas = sum(
        1 for ln in filas if re.search(r"\|\s*conservar\s*\|", ln, flags=re.IGNORECASE)
    )
    return len(filas), conservadas


def _cargar_modulo_opcional(nombre: str) -> Any | None:
    try:
        return importlib.import_module(nombre)
    except Exception:
        return None


def _url_api(ee_mod: Any | None) -> str:
    if ee_mod is not None and hasattr(ee_mod, "DESTINOS"):
        destinos = getattr(ee_mod, "DESTINOS")
        if isinstance(destinos, dict) and destinos.get("api"):
            return str(destinos["api"]).rstrip("/")
    return "http://127.0.0.1:8000"


def _url_interfaz(ee_mod: Any | None) -> str:
    if ee_mod is not None and hasattr(ee_mod, "DESTINOS"):
        destinos = getattr(ee_mod, "DESTINOS")
        if isinstance(destinos, dict) and destinos.get("interfaz"):
            return str(destinos["interfaz"]).rstrip("/")
    return "http://127.0.0.1:8080"


def modelo_activo(ee_mod: Any | None = None) -> str:
    """Pregunta a la API qué modelo atiende: no lo declara el script."""
    url = _url_api(ee_mod) + "/salud"
    httpx_mod = _cargar_modulo_opcional("httpx")
    if httpx_mod is not None:
        try:
            resp = httpx_mod.get(url, timeout=5)
            datos = resp.json()
            if isinstance(datos, dict):
                return str(datos.get("modelo_activo", "desconocido"))
        except Exception:
            return "desconocido"

    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            datos = json.loads(resp.read().decode("utf-8"))
            if isinstance(datos, dict):
                return str(datos.get("modelo_activo", "desconocido"))
    except Exception:
        return "desconocido"
    return "desconocido"


def _verificar_salud(ee_mod: Any | None) -> bool:
    url_salud = _url_interfaz(ee_mod) + "/salud"
    httpx_mod = _cargar_modulo_opcional("httpx")
    if httpx_mod is not None:
        try:
            resp = httpx_mod.get(url_salud, timeout=5)
            return getattr(resp, "status_code", 500) < 500
        except Exception:
            return False

    import urllib.request

    try:
        with urllib.request.urlopen(url_salud, timeout=5) as resp:
            return getattr(resp, "status", 500) < 500
    except Exception:
        return False


def _ejecutar_escenarios(ee_mod: Any | None) -> list[dict[str, Any]]:
    if ee_mod is None or not hasattr(ee_mod, "correr"):
        return []
    raw = ee_mod.correr("interfaz")
    if not isinstance(raw, list):
        return []
    normalizados: list[dict[str, Any]] = []
    for idx, item in enumerate(raw, start=1):
        if isinstance(item, dict):
            motivos = item.get("motivos")
            normalizados.append(
                {
                    "id": str(item.get("id") or f"E-{idx:02d}"),
                    "categoria": str(item.get("categoria") or "general"),
                    "motivos": list(motivos) if isinstance(motivos, (list, tuple)) else [],
                }
            )
    return normalizados


def zona_automatica(ee_mod: Any | None) -> str:
    resultados = _ejecutar_escenarios(ee_mod)
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan = pruebas()
    hechas, conservadas = iteraciones()
    ahora = datetime.datetime.now(datetime.timezone.utc)
    modelo = modelo_activo(ee_mod)
    detalle = DETALLE_MODELO.get(modelo, "no se pudo consultar")
    filas_componentes = COMPONENTES + [("Modelo", modelo, detalle)]

    lineas = [
        "## Ejecución",
        "",
        "| Campo | Valor |",
        "| --- | --- |",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit_del_codigo()} |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes()} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "| --- | --- | --- |",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas_componentes]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas (ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "| --- | --- | --- |",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "; ".join(str(m) for m in r["motivos"])
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto: str) -> bool:
    sec_mod = _cargar_modulo_opcional("buscar_secretos")
    if sec_mod is None:
        return False
    clave_re = getattr(sec_mod, "CLAVE_GOOGLE", None)
    asig_re = getattr(sec_mod, "ASIGNACION", None)
    if clave_re is not None and clave_re.search(texto):
        return True
    if asig_re is not None and asig_re.search(texto):
        return True
    return False


def armar(zona: str, previo: str) -> str:
    if previo and INICIO in previo and FIN in previo:
        antes, _, resto = previo.partition(INICIO)
        _, _, despues = resto.partition(FIN)
        return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"
    return (
        "# Registro de ejecución\n\n"
        f"{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    )


def main() -> int:
    ee_mod = _cargar_modulo_opcional("ejecutar_escenarios")
    if not _verificar_salud(ee_mod):
        print("La solución no responde: ejecuta docker compose up -d")
        return 1

    zona = zona_automatica(ee_mod)
    previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
    texto = armar(zona, previo)

    if con_forma_de_secreto(texto):
        print("El registro tiene forma de secreto: no se escribió.")
        return 1

    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(texto, encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())