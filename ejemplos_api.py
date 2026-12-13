"""Ejemplos que ilustran la API de CredIA. Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta del documento es la que
el servicio devuelve, no una escrita a mano.

Claves opcionales:
    previo   peticion que debe ocurrir antes (no se guarda entre ejemplos)
    entorno  variables de entorno solo para ese ejemplo
"""

FINANZAS_VERDES = {
    "activo_corriente": 120_000_000,
    "pasivo_corriente": 80_000_000,
    "pasivo_total": 180_000_000,
    "patrimonio": 150_000_000,
    "deuda_financiera": 140_000_000,
    "ebitda": 70_000_000,
    "flujo_caja_disponible": 65_000_000,
    "servicio_deuda": 45_000_000,
}


def solicitud(numero, **finanzas):
    """Solicitud simulada; 'finanzas' cambia solo las cifras indicadas."""
    return {
        "solicitud_id": f"SOL-2026-{numero}",
        "empresa": "Logística del Pacífico SpA",
        "tipo_operacion": "capital_trabajo",
        "monto_solicitado": 85_000_000,
        "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.",
        "finanzas": {**FINANZAS_VERDES, **finanzas},
    }


# Con 250 millones de pasivo total, el endeudamiento queda en AMARILLO.
PENDIENTE = {
    "metodo": "POST",
    "ruta": "/evaluaciones",
    "json": solicitud("002", pasivo_total=250_000_000),
}
DECISION = {
    "decision": "aprobar",
    "justificacion": "Cobertura de flujo suficiente, con seguimiento mensual.",
    "revisor": "analista_riesgo_01",
}

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Se pide el modelo real y no esta disponible",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {"MODELO": "real"},
    },
    {
        "id": "E-03",
        "titulo": "Todos los indicadores en VERDE",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": solicitud("001"),
    },
    {
        "id": "E-04",
        "titulo": "Un indicador en AMARILLO: queda en revision humana",
        **PENDIENTE,
    },
    {
        "id": "E-05",
        "titulo": "Liquidez en ROJO: se sugiere rechazar",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": solicitud("003", activo_corriente=60_000_000),
    },
    {
        "id": "E-06",
        "titulo": "Un tipo de operacion que no existe",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {**solicitud("004"), "tipo_operacion": "leasing"},
    },
    {
        "id": "E-07",
        "titulo": "Evaluar sin modelo disponible",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": solicitud("005"),
        "entorno": {"MODELO": "real"},
    },
    {
        "id": "E-08",
        "titulo": "El revisor aprueba una evaluacion pendiente",
        "metodo": "POST",
        "ruta": "/evaluaciones/SOL-2026-002/revision",
        "json": DECISION,
        "previo": PENDIENTE,
    },
    {
        "id": "E-09",
        "titulo": "La evaluacion no existe",
        "metodo": "POST",
        "ruta": "/evaluaciones/SOL-2026-999/revision",
        "json": DECISION,
    },
    {
        "id": "E-10",
        "titulo": "Un identificador mal formado",
        "metodo": "POST",
        "ruta": "/evaluaciones/123/revision",
        "json": DECISION,
    },
]
