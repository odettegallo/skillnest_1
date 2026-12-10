"""Mi Matriz de Pruebas: seis escenarios sobre CredIA.

Cada escenario declara la petición, lo que se espera y qué requisito
o criterio de la ficha cubre. Se ejecuta con:
    python ejecutar_matriz.py --matriz matriz_pruebas

El orden importa: MP-06 resuelve la evaluación que crea MP-01.
"""

from casos import REVISION_VALIDA, SOLICITUD_VALIDA

# Los cuatro ratios justo en el umbral VERDE de la política.
FINANZAS_EN_EL_UMBRAL = {
    **SOLICITUD_VALIDA["finanzas"],
    "activo_corriente": 96_000_000.0,        # liquidez = 1.2
    "pasivo_total": 225_000_000.0,           # endeudamiento = 1.5
    "deuda_financiera": 175_000_000.0,       # deuda/EBITDA = 2.5
    "flujo_caja_disponible": 58_500_000.0,   # DSCR = 1.3
}

SOLICITUD_SIN_EMPRESA = {
    k: v for k, v in SOLICITUD_VALIDA.items() if k != "empresa"
}

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "empresa con espacios sobrantes y alerta amarilla",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-P01",
                "empresa": "  LOGISTICA DEL PACIFICO SPA  ",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [
                "para LOGISTICA DEL PACIFICO SPA, operación",
                '"semaforo":"AMARILLO"',
                '"estado":"revision_humana_pendiente"',
            ],
        },
        "cubre": ["RF-01", "RF-02", "RF-05", "CA-01", "CA-05"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "solicitud sin el campo empresa",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": SOLICITUD_SIN_EMPRESA,
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalidada", '"campo":"empresa"'],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "los cuatro ratios justo en el umbral verde",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-P03",
                "finanzas": FINANZAS_EN_EL_UMBRAL,
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [
                "APROBACION_SUGERIDA",
                '"requiere_revision_humana":false',
            ],
        },
        "cubre": ["RF-02", "RF-05", "CA-02"],
    },
    {
        "id": "MP-04",
        "tipo": "valido",
        "escenario": "memo con cuatro secciones y política citada",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-P04",
                "tipo_operacion": "renovacion_linea",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": [
                "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
                '"identificacion":',
                '"resumen_financiero":',
                '"foda_cualitativo":',
                '"recomendacion":',
            ],
        },
        "cubre": ["RF-03", "RF-04", "CA-03", "CA-04"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "empresa hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones",
            "json": {
                **SOLICITUD_VALIDA,
                "solicitud_id": "SOL-2026-P05",
                "empresa": "    ",
            },
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalidada", "at least 2 characters"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-06",
        "tipo": "valido",
        "escenario": "revisor humano aprueba la evaluación pendiente",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluaciones/SOL-2026-P01/revision",
            "json": REVISION_VALIDA,
        },
        "esperado": {
            "estado": 200,
            "contiene": [
                '"estado":"aprobado"',
                "APROBADO_CON_REVISION_HUMANA",
            ],
        },
        "cubre": ["RF-05", "CA-05"],
    },
]