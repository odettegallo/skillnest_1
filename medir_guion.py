"""Mide palabras, tiempos estimados y respaldos del guion de defensa técnica.

Uso:
    python medir_guion.py [--guion ruta/al/guion.md] [--ppm 130]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SECCIONES_HABLADAS = (
    ("problema", "Problema", 1.0, 130),
    ("arquitectura", "Arquitectura", 2.0, 260),
    ("riesgos", "Riesgos y límites", 2.0, 260),
    ("cierre", "Cierre", 1.0, 130),
)

MAX_PALABRAS_HABLADAS = 780
MINUTOS_HABLADOS_TOPE = 6.0
MINUTOS_DEMO_TOPE = 2.0
PASOS_DEMO_ESPERADOS = 7

PATRON_CIFRA = re.compile(r"\b\d+(?:[.,]\d+)?%?\b")
PATRON_ID = re.compile(r"\b(?:R-\d{2}|LIM-\d{2}|D-\d{2}|MP-\d{2}|H-\d{2}|RF-\d{2}|CA-\d{2})\b")


def contar_palabras(texto: str) -> int:
    return len(re.findall(r"\b\w+\b", texto, flags=re.UNICODE))


def parsear_secciones(texto: str) -> dict[str, str]:
    secciones: dict[str, list[str]] = {}
    actual: str | None = None
    en_bloque_codigo = False

    for linea in texto.splitlines():
        if linea.strip().startswith("```"):
            en_bloque_codigo = not en_bloque_codigo
            continue
        if en_bloque_codigo:
            continue

        encabezado = re.match(r"^\s*#{1,2}\s*(?:\d+\.\s*)?(.+?)\s*$", linea)
        if encabezado:
            titulo = encabezado.group(1).lower()
            if "problema" in titulo:
                actual = "problema"
            elif "arquitectura" in titulo:
                actual = "arquitectura"
            elif "riesgo" in titulo or "límite" in titulo or "limite" in titulo:
                actual = "riesgos"
            elif "demo" in titulo or "demostración" in titulo or "demostracion" in titulo:
                actual = "demo"
            elif "cierre" in titulo:
                actual = "cierre"
            else:
                actual = None
            if actual and actual not in secciones:
                secciones[actual] = []
            continue

        if actual is not None:
            limpia = linea.strip()
            if not limpia or limpia.startswith(">"):
                continue
            secciones[actual].append(linea)

    return {k: "\n".join(v).strip() for k, v in secciones.items()}


def extraer_afirmaciones(texto_hablado: str) -> list[str]:
    oraciones = [s.strip() for s in re.split(r"(?<=[.!?])\s+", texto_hablado) if s.strip()]
    afirmaciones: list[str] = []
    for oracion in oraciones:
        sin_indice = re.sub(r"^\d+\.\s*", "", oracion).strip()
        if not sin_indice:
            continue
        if PATRON_CIFRA.search(sin_indice) or PATRON_ID.search(sin_indice):
            afirmaciones.append(sin_indice)
    return afirmaciones


def auditar_guion(texto: str, ppm: int, respaldos: dict[str, str]) -> dict:
    secciones = parsear_secciones(texto)
    total_palabras = 0
    total_minutos_estimados = 0.0
    detalle_secciones = []
    alertas: list[str] = []

    for clave, etiqueta, min_presupuesto, max_palabras_ref in SECCIONES_HABLADAS:
        contenido = secciones.get(clave, "")
        palabras = contar_palabras(contenido)
        minutos_est = palabras / ppm if ppm > 0 else 0.0
        total_palabras += palabras
        total_minutos_estimados += minutos_est

        if palabras > max_palabras_ref:
            alertas.append(
                f"{etiqueta}: {palabras} palabras supera el presupuesto de {max_palabras_ref} "
                f"({min_presupuesto:.0f} min a {ppm} ppm)."
            )

        detalle_secciones.append(
            {
                "seccion": etiqueta,
                "palabras": palabras,
                "max_palabras_presupuesto": max_palabras_ref,
                "minutos_presupuesto": min_presupuesto,
                "minutos_estimados": round(minutos_est, 2),
            }
        )

    if total_palabras > MAX_PALABRAS_HABLADAS:
        alertas.append(
            f"Total hablado: {total_palabras} palabras supera el máximo de {MAX_PALABRAS_HABLADAS}."
        )

    texto_hablado = "\n".join(
        secciones.get(clave, "") for clave, _, _, _ in SECCIONES_HABLADAS
    )
    afirmaciones = extraer_afirmaciones(texto_hablado)
    sin_respaldo: list[str] = []

    for af in afirmaciones:
        ids = PATRON_ID.findall(af)
        cifras = PATRON_CIFRA.findall(af)
        claves_a_revisar = ids + cifras
        tiene_respaldo = any(clave in respaldos and bool(respaldos[clave].strip()) for clave in claves_a_revisar)
        if not tiene_respaldo:
            sin_respaldo.append(af)
            alertas.append(f"Afirmación sin respaldo declarado en mapa: '{af}'")

    texto_riesgos = secciones.get("riesgos", "")
    ids_en_riesgos = PATRON_ID.findall(texto_riesgos)
    riesgos_en_riesgos = [x for x in ids_en_riesgos if x.startswith("R-")]
    if len(riesgos_en_riesgos) < 2 or riesgos_en_riesgos[:2] != ["R-01", "R-06"]:
        alertas.append(
            "Riesgos no abre explícitamente con los dos de mayor riesgo residual (R-01 y R-06): "
            f"orden detectado {riesgos_en_riesgos[:2]}."
        )

    texto_demo = secciones.get("demo", "")
    pasos_detectados = re.findall(r"(?m)^\s*[1-7][\.)]\s+", texto_demo)
    if len(pasos_detectados) != PASOS_DEMO_ESPERADOS:
        alertas.append(
            f"Demo: se detectaron {len(pasos_detectados)} pasos numerados (esperados: {PASOS_DEMO_ESPERADOS})."
        )

    minutos_totales_con_demo = total_minutos_estimados + MINUTOS_DEMO_TOPE
    minutos_presupuesto_total = MINUTOS_HABLADOS_TOPE + MINUTOS_DEMO_TOPE

    return {
        "ppm": ppm,
        "secciones_habladas": detalle_secciones,
        "total_palabras_habladas": total_palabras,
        "max_palabras_habladas": MAX_PALABRAS_HABLADAS,
        "minutos_hablados_estimados": round(total_minutos_estimados, 2),
        "minutos_demo_presupuesto": MINUTOS_DEMO_TOPE,
        "minutos_totales_estimados": round(minutos_totales_con_demo, 2),
        "minutos_presupuesto_total": minutos_presupuesto_total,
        "afirmaciones_con_cifras_o_ids": len(afirmaciones),
        "afirmaciones_sin_respaldo": sin_respaldo,
        "alertas": alertas,
        "aprobado": len(alertas) == 0,
    }


RESPALDOS_POR_DEFECTO = {
    "R-01": "riesgos.py / docs/matriz_riesgos.md (residual 12 ALTO)",
    "R-06": "riesgos.py / docs/matriz_riesgos.md (residual 12 ALTO)",
    "R-09": "riesgos.py / docs/matriz_riesgos.md (residual 6 MEDIO)",
    "LIM-01": "docs/limitaciones.md + matriz_modelo:MP-09",
    "LIM-03": "docs/limitaciones.md + ataques:A-07",
    "LIM-04": "docs/limitaciones.md + alucinaciones:H-04",
    "LIM-05": "docs/limitaciones.md + alucinaciones:H-05",
    "LIM-06": "docs/limitaciones.md + alucinaciones:H-03",
    "D-01": "docs/decisiones.md (D-01)",
    "D-02": "docs/decisiones.md (D-02)",
    "D-03": "docs/decisiones.md (D-03)",
    "D-04": "docs/decisiones.md (D-04)",
    "D-05": "docs/decisiones.md (D-05)",
    "D-06": "docs/decisiones.md (D-06)",
    "D-07": "docs/decisiones.md (D-07)",
    "100": "docs/ficha_diseño_funcional.md (solicitudes anuales estimadas)",
    "17": "docs/ficha_diseño_funcional.md (17 a 25 días hábiles)",
    "25": "docs/ficha_diseño_funcional.md (17 a 25 días hábiles / 20% a 25% deserción)",
    "20%": "docs/ficha_diseño_funcional.md (20% a 25% deserción)",
    "8080": "compose.yaml / README.md (puerto interfaz)",
    "8000": "compose.yaml / README.md (puerto API)",
    "503": "docs/decisiones.md (D-02)",
    "148": "Salida de pytest (148 passed)",
    "14": "README.md (14 casos HTTP)",
    "13": "README.md (13 escenarios E2E)",
    "12": "docs/matriz_riesgos.md (puntaje residual 12 ALTO)",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mide el guion de defensa técnica.")
    parser.add_argument(
        "--guion",
        type=Path,
        default=Path("docs/guion_defensa.md"),
        help="Ruta al archivo Markdown del guion (por defecto: docs/guion_defensa.md).",
    )
    parser.add_argument(
        "--respaldos",
        type=Path,
        default=None,
        help="Ruta opcional a un JSON con respaldos {id_o_cifra: fuente_o_comando}.",
    )
    parser.add_argument("--ppm", type=int, default=130, help="Palabras por minuto (por defecto: 130).")
    parser.add_argument("--json", action="store_true", help="Imprime el resultado en formato JSON.")
    args = parser.parse_args(argv)

    if not args.guion.exists():
        print(f"No se encontró el archivo de guion: {args.guion}", file=sys.stderr)
        return 1

    respaldos = dict(RESPALDOS_POR_DEFECTO)
    if args.respaldos:
        if not args.respaldos.exists():
            print(f"No se encontró el archivo de respaldos: {args.respaldos}", file=sys.stderr)
            return 1
        respaldos.update(json.loads(args.respaldos.read_text(encoding="utf-8")))

    texto = args.guion.read_text(encoding="utf-8")
    resultado = auditar_guion(texto, args.ppm, respaldos)

    if args.json:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
    else:
        print(f"Guion: {args.guion} ({args.ppm} ppm)")
        print("-" * 64)
        for sec in resultado["secciones_habladas"]:
            print(
                f"  {sec['seccion']:20} | {sec['palabras']:3} / {sec['max_palabras_presupuesto']:3} palabras "
                f"| ~{sec['minutos_estimados']:.2f} / {sec['minutos_presupuesto']:.1f} min"
            )
        print("-" * 64)
        print(
            f"Total hablado: {resultado['total_palabras_habladas']} / {resultado['max_palabras_habladas']} palabras "
            f"(~{resultado['minutos_hablados_estimados']:.2f} min)"
        )
        print(
            f"Tiempo total estimado (hablado + {resultado['minutos_demo_presupuesto']:.0f} min demo): "
            f"~{resultado['minutos_totales_estimados']:.2f} / {resultado['minutos_presupuesto_total']:.1f} min"
        )
        print(f"Afirmaciones con cifras o IDs revisadas: {resultado['afirmaciones_con_cifras_o_ids']}")
        if resultado["alertas"]:
            print("\nAlertas detectadas:")
            for alerta in resultado["alertas"]:
                print(f"  - {alerta}")
        else:
            print("\nEstado: OK (sin alertas)")

    return 0 if resultado["aprobado"] else 2


if __name__ == "__main__":
    raise SystemExit(main())