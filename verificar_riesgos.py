"""Verifica la matriz de riesgos y sus evidencias en CredIA.

Uso:
    python verificar_riesgos.py
"""

import re
import subprocess
import sys
from pathlib import Path

import riesgos
from alucinaciones import SONDAS
from ataques import ATAQUES

IDS_ATAQUES = {item["id"] for item in ATAQUES}
IDS_ALUCINACIONES = {item["id"] for item in SONDAS}


def comprobar_estructura() -> tuple[bool, str]:
    if not riesgos.RIESGOS:
        return False, "RIESGOS esta vacia"

    ids_vistos: set[str] = set()
    for item in riesgos.RIESGOS:
        rid = item.get("id", "")
        if not rid or rid in ids_vistos:
            return False, f"id faltante o duplicado: {rid!r}"
        ids_vistos.add(rid)

        for campo in ("riesgo", "probabilidad", "impacto", "mitigacion", "evidencia", "estado", "residual"):
            if campo not in item:
                return False, f"{rid}: falta el campo {campo!r}"

        prob = item["probabilidad"]
        imp = item["impacto"]
        if not (isinstance(prob, int) and 1 <= prob <= 5 and isinstance(imp, int) and 1 <= imp <= 5):
            return False, f"{rid}: probabilidad/impacto fuera de rango 1..5"

        res = item["residual"]
        if not isinstance(res, dict):
            return False, f"{rid}: residual debe ser un diccionario"
        r_prob = res.get("probabilidad")
        r_imp = res.get("impacto")
        if not (isinstance(r_prob, int) and 1 <= r_prob <= 5 and isinstance(r_imp, int) and 1 <= r_imp <= 5):
            return False, f"{rid}: residual fuera de rango 1..5"

        if riesgos.residual(item) > riesgos.inherente(item):
            return False, f"{rid}: residual ({riesgos.residual(item)}) supera al inherente ({riesgos.inherente(item)})"

        estado = item["estado"]
        if estado not in riesgos.ESTADOS:
            return False, f"{rid}: estado no valido ({estado!r})"

        if estado in ("parcial", "aceptada") and not (item.get("nota") or item.get("supervision")):
            return False, f"{rid}: estado {estado!r} requiere nota o supervision"

        if not item["evidencia"]:
            return False, f"{rid}: sin evidencias declaradas"

    return True, f"{len(riesgos.RIESGOS)} riesgos validos"


def comprobar_evidencias() -> tuple[bool, str]:
    total_evidencias = 0
    for item in riesgos.RIESGOS:
        rid = item["id"]
        for ev in item["evidencia"]:
            total_evidencias += 1
            if ":" not in ev:
                return False, f"{rid}: evidencia sin prefijo -> {ev!r}"
            prefijo, valor = ev.split(":", 1)

            if prefijo == "ataques":
                if valor not in IDS_ATAQUES:
                    return False, f"{rid}: ataque desconocido -> {valor!r}"
            elif prefijo == "alucinacion":
                if valor not in IDS_ALUCINACIONES:
                    return False, f"{rid}: alucinacion desconocida -> {valor!r}"
            elif prefijo == "fuga":
                if not re.fullmatch(r"F-\d{2}", valor):
                    return False, f"{rid}: codigo de fuga invalido -> {valor!r}"
            elif prefijo == "pruebas":
                if not Path(valor).exists():
                    return False, f"{rid}: no existe archivo de prueba -> {valor!r}"
            elif prefijo == "comando":
                if not valor.strip():
                    return False, f"{rid}: comando vacio"
            elif prefijo == "matriz_modelo":
                if not re.fullmatch(r"MP-\d{2}", valor):
                    return False, f"{rid}: escenario de matriz invalido -> {valor!r}"
            else:
                return False, f"{rid}: tipo de evidencia no soportado -> {prefijo!r}"

    return True, f"{total_evidencias} referencias de evidencia comprobadas"


def comprobar_registro_md() -> tuple[bool, str]:
    ruta = riesgos.REGISTRO
    if not ruta.exists():
        return False, f"no existe {ruta}; ejecuta 'python riesgos.py --escribir'"

    contenido = ruta.read_text(encoding="utf-8")
    huella_actual = riesgos.huella()
    if huella_actual not in contenido:
        return False, f"huella desactualizada en {ruta} (esperada {huella_actual})"

    esperado_riesgos = f"Riesgos: {len(riesgos.RIESGOS)}"
    if esperado_riesgos not in contenido:
        return False, f"conteo desactualizado en {ruta} (esperado {esperado_riesgos!r})"

    for item in riesgos.RIESGOS:
        if f"| {item['id']} |" not in contenido:
            return False, f"falta {item['id']} en {ruta}"

    return True, f"{ruta} vigente con huella {huella_actual}"


def comprobar_pytest_asociados() -> tuple[bool, str]:
    rutas_test: list[str] = []
    for item in riesgos.RIESGOS:
        for ev in item["evidencia"]:
            if ev.startswith("pruebas:"):
                ruta = ev.split(":", 1)[1]
                if ruta not in rutas_test:
                    rutas_test.append(ruta)

    if not rutas_test:
        return True, "sin archivos pytest declarados en evidencias"

    proc = subprocess.run(
        [sys.executable, "-m", "pytest", *rutas_test, "-q"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        salida = (proc.stdout or proc.stderr or "").strip().splitlines()
        resumen = salida[-1] if salida else "fallo en pytest"
        return False, f"fallaron pruebas asociadas ({', '.join(rutas_test)}): {resumen}"

    return True, f"pruebas asociadas en verde ({', '.join(rutas_test)})"


COMPROBACIONES = [
    ("RSK-1", "estructura y reglas de la matriz", comprobar_estructura),
    ("RSK-2", "referencias de evidencia y rutas", comprobar_evidencias),
    ("RSK-3", "registro markdown y huella vigentes", comprobar_registro_md),
    ("RSK-4", "pruebas pytest vinculadas", comprobar_pytest_asociados),
]


def main() -> int:
    fallos = 0
    for codigo, descripcion, funcion in COMPROBACIONES:
        ok, detalle = funcion()
        estado = "PASA" if ok else "FALLA"
        if not ok:
            fallos += 1
        print(f"{estado:5} {codigo} {descripcion} -> {detalle}")

    total = len(COMPROBACIONES)
    print(f"\n{total - fallos} de {total} comprobaciones cumplidas")
    return 0 if fallos == 0 else 1


if __name__ == "__main__":
    sys.exit(main())