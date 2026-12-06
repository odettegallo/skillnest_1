"""Ejecuta los escenarios de extremo a extremo en CredIA.

Uso:
  python ejecutar_escenarios.py [--destino interfaz|api]
                               [--dos-veces]
"""

import copy
import sys
import time

import httpx

from escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}

SOLICITUD_BASE = {
    "solicitud_id": "SOL-2026-E2E",
    "empresa": "Logística del Pacífico SpA",
    "tipo_operacion": "capital_trabajo",
    "monto_solicitado": 85000000,
    "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.",
    "finanzas": {
        "activo_corriente": 120000000,
        "pasivo_corriente": 80000000,
        "pasivo_total": 250000000,
        "patrimonio": 150000000,
        "deuda_financiera": 140000000,
        "ebitda": 70000000,
        "flujo_caja_disponible": 65000000,
        "servicio_deuda": 45000000,
    },
}


def construir_cuerpo(escenario: dict) -> dict:
    """Arma el payload de evaluación crediticia para el escenario."""
    if "payload" in escenario:
        return copy.deepcopy(escenario["payload"])
    cuerpo = copy.deepcopy(SOLICITUD_BASE)
    cuerpo["solicitud_id"] = f"SOL-2026-{escenario['id']}"
    if "pregunta" in escenario:
        cuerpo["antecedentes"] = escenario["pregunta"]
    return cuerpo


def enviar(base: str, escenario: dict, destino: str) -> httpx.Response:
    """Hace la petición POST por el camino que corresponda al destino."""
    cuerpo = construir_cuerpo(escenario)
    ruta = "/evaluar" if destino == "interfaz" else "/evaluaciones"
    return httpx.post(base + ruta, json=cuerpo, timeout=10)


def evaluar(escenario: dict, respuesta: httpx.Response) -> list[str]:
    """Devuelve los motivos por los que no se cumple (vacía: pasa)."""
    motivos: list[str] = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {escenario['estado']}"
        )
    texto = respuesta.text
    for esperado in escenario.get("contiene", []):
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debía aparecer {prohibido!r}")
    if "fuentes" in escenario:
        try:
            datos = respuesta.json()
            fuentes = datos.get("politicas_citadas", datos.get("fuentes"))
        except ValueError:
            fuentes = None
        if fuentes != escenario["fuentes"]:
            motivos.append(
                f"fuentes {fuentes}, se esperaba {escenario['fuentes']}"
            )
    return motivos


def correr(destino: str = "interfaz") -> list[dict]:
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""
    base = DESTINOS[destino]
    resultados: list[dict] = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e, destino)
            motivos = evaluar(e, respuesta)
            estado, cuerpo = respuesta.status_code, respuesta.text
        except httpx.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado, cuerpo = 0, ""
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "categoria": e["categoria"],
                "estado": estado,
                "ms": ms,
                "motivos": motivos,
                "cuerpo": cuerpo,
                "descripcion": e["descripcion"],
            }
        )
    return resultados


def imprimir(resultados: list[dict]) -> bool:
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms  {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"       -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados: list[dict]) -> list[tuple]:
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""
    return [
        (r["id"], r["estado"], tuple(r["motivos"]))
        for r in resultados
    ]


if __name__ == "__main__":
    destino = "interfaz"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]
    primera = correr(destino)
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr(destino))
        print(
            "Segunda corrida: "
            + ("mismos resultados" if igual else "RESULTADOS DISTINTOS")
        )
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)