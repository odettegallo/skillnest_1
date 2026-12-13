"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
Se ejecuta desde la raiz del repositorio. No usa red ni claves.
"""

import json
import os
import re
import sys
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS
from servicio import logica
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."

# Entorno fijo: el documento sale igual con o sin archivo .env.
ENTORNO_FIJO = {
    "ENTORNO": "desarrollo",
    "MODELO": "simulado",
    "PERMITIR_RESPALDO": "0",
    "GEMINI_API_KEY": "",
    "GOOGLE_API_KEY": "",
}


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "enum" in esquema:
        partes.append("uno de: " + ", ".join(f"`{v}`" for v in esquema["enum"]))
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "exclusiveMinimum" in esquema:
        partes.append(f"mayor que {esquema['exclusiveMinimum']:g}")
    if "minimum" in esquema:
        partes.append(f"mayor o igual a {esquema['minimum']:g}")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def filas_de_campos(spec, esquema, prefijo=""):
    """Una fila por campo; los objetos anidados se abren con punto."""
    filas = []
    for nombre, e in esquema["properties"].items():
        if "$ref" in e:
            hijo = esquema_de(spec, e["$ref"])
            filas += filas_de_campos(spec, hijo, f"{prefijo}{nombre}.")
            continue
        texto = e.get("description", "")
        filas.append(f"| `{prefijo}{nombre}` | {regla(e)} | {texto} |")
    return filas


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def ejecutar(cliente, ej):
    """Ejecuta un ejemplo aislado: sin trazas, sin Gemini y sin memoria previa."""
    entorno = {**ENTORNO_FIJO, **ej.get("entorno", {})}
    with (
        patch.dict(os.environ, entorno),
        patch.object(logica, "EVALUACIONES", {}),
        patch.object(logica, "_obtener_cadena", lambda: None),
        patch.object(logica, "_registrar_traza_jsonl", lambda **datos: None),
    ):
        previo = ej.get("previo")
        if previo:
            cliente.request(previo["metodo"], previo["ruta"], json=previo.get("json"))
        r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
        return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    """/evaluaciones/SOL-2026-002/revision se documenta con {solicitud_id}."""
    return re.sub(
        r"^/evaluaciones/[^/]+/revision$",
        "/evaluaciones/{solicitud_id}/revision",
        ejemplo_ruta,
    )


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    if "entorno" in ej:
        variables = ", ".join(f"`{k}={v}`" for k, v in ej["entorno"].items())
        lineas += [f"Con el servicio arrancado con {variables}.", ""]
    if "previo" in ej:
        previo = ej["previo"]
        lineas += ["Antes hay que enviar esta peticion:", "", "```bash", curl(previo), "```", ""]
    return lineas + [
        "```bash",
        curl(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        json.dumps(cuerpo, ensure_ascii=False, indent=2),
        "```",
        "",
    ]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**",
            "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | {p.get('description', '')} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]["schema"]["$ref"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        lineas += filas_de_campos(spec, esquema_de(spec, ref)) + [""]
    lineas += ["**Respuestas**", "", "| Estado | Significado |", "|--------|-------------|"]
    for codigo, r in sorted(op["responses"].items()):
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas += ["", "**Ejemplos**", ""]
    for ej in EJEMPLOS:
        if ej["metodo"] == metodo.upper() and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Los errores 404, 422 y 503 de las evaluaciones tienen la misma forma "
        "(el 503 de `/salud` informa el estado del servicio):",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API de CredIA",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que "
        "el servicio devuelve. No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8") if SALIDA.exists() else ""
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
