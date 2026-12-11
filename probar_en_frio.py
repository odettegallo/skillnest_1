"""Sigue el README al pie de la letra sobre un clon limpio.

Uso:
    python probar_en_frio.py
Se ejecuta desde la raiz del repositorio, con todo guardado en git:
solo lo que esta en un commit llega al clon.
"""

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO = 8000
ESTADOS = {"evaluado", "revision_humana_pendiente", "aprobado", "rechazado"}
SOLICITUD = {
    "solicitud_id": "SOL-2026-001",
    "empresa": "Logística del Pacífico SpA",
    "tipo_operacion": "capital_trabajo",
    "monto_solicitado": 85_000_000.0,
    "antecedentes": "Renovación de capital de trabajo sin morosidad reportada en antecedentes simulados.",
    "finanzas": {
        "activo_corriente": 120_000_000.0,
        "pasivo_corriente": 80_000_000.0,
        "pasivo_total": 250_000_000.0,
        "patrimonio": 150_000_000.0,
        "deuda_financiera": 140_000_000.0,
        "ebitda": 70_000_000.0,
        "flujo_caja_disponible": 65_000_000.0,
        "servicio_deuda": 45_000_000.0,
    },
}
LENGUAJES = {"", "bash", "sh", "shell", "powershell", "text", "env"}


def lineas_de_codigo(texto, clave, contiene=None):
    """Lineas del primer bloque de la seccion 'clave' (y que contenga 'contiene')."""
    cuerpo = cuerpo_de(texto, clave)
    for bloque in cuerpo.split("```")[1::2]:
        lineas = bloque.splitlines()
        if lineas and lineas[0].strip() in LENGUAJES:
            lineas = lineas[1:]
        lineas = [l.strip() for l in lineas]
        lineas = [l for l in lineas if l and not l.startswith("#")]
        if contiene is None or any(contiene in l for l in lineas):
            return lineas
    return []


def ejecutar(orden, carpeta, entorno):
    r = subprocess.run(
        orden,
        shell=True,
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    texto = r.stdout + r.stderr
    salida = [l for l in texto.splitlines() if l.strip()]
    return r.returncode, (salida[-1][:110] if salida else "")


def carpeta_scripts(venv):
    """Donde el entorno virtual deja pip y uvicorn."""
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proceso):
    """Cierra el servicio y todo lo que arranco para dejarlo en marcha."""
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proceso.pid)],
            capture_output=True,
        )
    else:
        proceso.terminate()
    proceso.wait()


def puerto_libre():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PUERTO)) != 0


def pedir(ruta, cuerpo=None):
    """Devuelve (codigo HTTP, JSON). Los errores HTTP tambien devuelven cuerpo."""
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    peticion = urllib.request.Request(
        f"http://127.0.0.1:{PUERTO}{ruta}",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, None


def esperar_salud():
    for _ in range(60):
        try:
            return pedir("/salud")[1]
        except OSError:
            time.sleep(0.5)
    return None


def paso(resultados, id_, nombre, ok, evidencia):
    resultados.append((id_, nombre, ok, evidencia))
    marca = "PASA " if ok else "FALLA"
    linea = f"{marca} {id_} {nombre} -> {evidencia}"
    print(textwrap.fill(linea, 70, subsequent_indent="      "))
    return ok


def recorrido(resultados):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "proyecto"
        r = subprocess.run(
            ["git", "clone", "--quiet", ".", str(clon)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        archivos = subprocess.run(
            ["git", "ls-files"],
            cwd=clon,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        ).stdout.split()
        if not paso(
            resultados,
            "FRIO-1",
            "clon limpio",
            r.returncode == 0 and bool(archivos),
            f"{len(archivos)} archivos llegan desde git",
        ):
            return

        # El README que se sigue es el del clon, no el de la carpeta de trabajo.
        texto = (clon / README).read_text(encoding="utf-8")

        pasos = [
            l
            for l in lineas_de_codigo(texto, "instalacion", "pip install")
            if "activate" not in l.lower()
        ]
        if not pasos:
            paso(
                resultados,
                "FRIO-2",
                "instalacion",
                False,
                "el README no trae comandos de instalacion",
            )
            return

        # Carpeta del entorno virtual: la que crea el propio README.
        venv = ".venv"
        for l in pasos:
            m = re.search(r"-m venv +(\S+)", l)
            if m:
                venv = m.group(1)

        entorno = dict(os.environ)
        scripts = carpeta_scripts(clon / venv)
        entorno["PATH"] = f"{scripts}{os.pathsep}" + entorno["PATH"]
        entorno.pop("PYTHONPATH", None)
        entorno.pop("VIRTUAL_ENV", None)
        entorno["PYTHONUTF8"] = "1"

        for orden in pasos:
            codigo, ultima = ejecutar(orden, clon, entorno)
            if codigo != 0:
                paso(
                    resultados,
                    "FRIO-2",
                    "instalacion",
                    False,
                    f"{orden!r} termina con {codigo}: {ultima}",
                )
                return
        paso(
            resultados,
            "FRIO-2",
            "instalacion",
            True,
            f"{len(pasos)} comandos del README terminaron bien",
        )

        prueba = "python -m pytest -q"
        codigo, ultima = ejecutar(prueba, clon, entorno)
        paso(resultados, "FRIO-3", "pruebas", codigo == 0, ultima)

        arranque = lineas_de_codigo(texto, "arrancar", "uvicorn")
        if not arranque:
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                "el README no dice como arrancar sin Docker",
            )
            return
        if not puerto_libre():
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                False,
                f"el puerto {PUERTO} esta ocupado; detiene lo que lo usa",
            )
            return
        orden = arranque[0] if WINDOWS else "exec " + arranque[0]
        servidor = subprocess.Popen(
            orden,
            shell=True,
            cwd=clon,
            env=entorno,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            salud = esperar_salud()
            paso(
                resultados,
                "FRIO-4",
                "arranque",
                salud is not None,
                f"/salud responde {salud}"
                if salud
                else "el servicio no respondio en 30 segundos",
            )
            if salud:
                # Consulta real: la solicitud de ejemplo de servicio/esquemas.py.
                codigo, cuerpo = pedir("/evaluaciones", SOLICITUD)
                cuerpo = cuerpo or {}
                indicadores = cuerpo.get("indicadores", [])
                ok = (
                    codigo in (200, 201)
                    and cuerpo.get("solicitud_id") == SOLICITUD["solicitud_id"]
                    and cuerpo.get("estado") in ESTADOS
                    and len(indicadores) >= 4
                )
                paso(
                    resultados,
                    "FRIO-5",
                    "consulta",
                    ok,
                    f"POST /evaluaciones -> {codigo}; estado: "
                    f"{cuerpo.get('estado')}; {len(indicadores)} indicadores",
                )
        finally:
            detener(servidor)


def main():
    resultados = []
    recorrido(resultados)
    cumplidas = sum(ok for _, _, ok, _ in resultados)
    print(f"\n{cumplidas} de {len(resultados)} pasos cumplidos")
    return 0 if all(ok for _, _, ok, _ in resultados) and len(resultados) == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
