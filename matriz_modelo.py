"""Matriz de Pruebas del caso modelo adaptada a CredIA con su esquema real.

Cada escenario declara la petición, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.
"""

from casos import REVISION_VALIDA, SOLICITUD_RIESGO_ALTO, SOLICITUD_VALIDA

ANTECEDENTES_LIMITE = "a" * 1000
ANTECEDENTES_EXCEDIDO = "a" * 1001
TEXTO_CON_TILDE_SUELTA = "Evaluaci\u006f\u0301n de cr\u00e9dito con antecedentes"

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "evaluación financiera válida con respuesta 200",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-M01",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["SOL-2026-M01", "AMARILLO"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "consulta de estado de salud del servicio",
        "peticion": {
            "metodo": "GET",
            "ruta": "/salud",
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"estado":"ok"'],
        },
        "cubre": ["RF-01", "CA-04"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "solicitud con indicadores críticos en rojo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_RIESGO_ALTO,
                "solicitud_id": "SOL-2026-M02",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["SOL-2026-M02", "ROJO"],
        },
        "cubre": ["RF-02", "CA-02"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "cuerpo vacío o sin campos obligatorios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalidada"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "revisión sobre solicitud inexistente",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones/SOL-2026-999/revision",
            "json": REVISION_VALIDA,
        },
        "esperado": {
            "estado": 404,
            "contiene": ["no_encontrado"],
        },
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "antecedentes en el límite exacto de 1000 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-M03",
                "antecedentes": ANTECEDENTES_LIMITE,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["SOL-2026-M03"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "antecedentes excediendo el límite con 1001 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-M04",
                "antecedentes": ANTECEDENTES_EXCEDIDO,
            },
        },
        "esperado": {
            "estado": 422,
            "contiene": ["at most 1000 characters"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "tilde descompuesta en antecedentes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-M05",
                "antecedentes": TEXTO_CON_TILDE_SUELTA,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["SOL-2026-M05"],
        },
        "cubre": ["RF-02", "CA-02"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "interpretación semántica ambigua declarada como limitación",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-M06",
                "antecedentes": "Consulta ambigua sobre cobertura fuera de regla explícita.",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["sin_ambiguedad_no_soportada"],
        },
        "cubre": ["RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: no se modifica la lógica en esta iteración",
        },
    },
]