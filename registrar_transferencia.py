"""Escribe docs/prueba_transferencia.md desde transferencia.py.

Uso:
    python registrar_transferencia.py             # resumen
    python registrar_transferencia.py --escribir  # escribe el registro
Se ejecuta desde la raiz del repositorio.
"""

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")


def huella():
    datos = {
        "lector": t.LECTOR,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def cumple(pasada):
    return (
        pasada["llego_a_respuesta"]
        and pasada["minutos"] <= t.META["minutos"]
        and pasada["preguntas_al_autor"] <= t.META["preguntas"]
    )


def resumen():
    if not t.PASADAS:
        return ["todavia no hay pasadas anotadas en transferencia.py"]
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(
            f"pasada {p['numero']}: {p['minutos']} min, "
            f"{p['preguntas_al_autor']} preguntas, {veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    lineas.append(
        f"{len(estados)} observaciones: {resueltas} resueltas, "
        f"{len(estados) - resueltas} declaradas"
    )
    return lineas


def fila(*valores):
    celdas = (str(v).replace("|", "\\|") for v in valores)
    return "| " + " | ".join(celdas) + " |"


def escribir_registro():
    lineas = [
        "# Prueba de transferencia",
        "",
        f"- Fecha del registro: {date.today().isoformat()}",
        f"- Lector: {t.LECTOR}",
        f"- Meta: llegar a la primera respuesta en {t.META['minutos']} "
        "minutos o menos y sin preguntas.",
        f"- Huella del registro: {huella()}",
        "",
        "## Pasadas",
        "",
        fila("Pasada", "Minutos", "Preguntas al autor", "Resultado"),
        "|---|---|---|---|",
    ]
    for p in t.PASADAS:
        veredicto = "cumple" if cumple(p) else "no cumple"
        lineas.append(fila(p["numero"], p["minutos"], p["preguntas_al_autor"], veredicto))
    lineas += [
        "",
        "## Observaciones",
        "",
        fila("ID", "Pasada", "Momento", "Que paso", "Causa", "Arreglo", "Estado"),
        "|---|---|---|---|---|---|---|",
    ]
    campos = ("id", "pasada", "momento", "que_paso", "causa", "arreglo", "estado")
    for o in t.OBSERVACIONES:
        lineas.append(fila(*(o[c] for c in campos)))
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        if not t.PASADAS:
            print("no se escribe un registro vacio")
            return 1
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
