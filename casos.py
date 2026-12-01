ANTECEDENTES_LARGOS = "A" * 1100

SOLICITUD_VALIDA = {
    "solicitud_id": "SOL-2026-001",
    "empresa": "Logistica del Pacifico SpA",
    "tipo_operacion": "capital_trabajo",
    "monto_solicitado": 85_000_000.0,
    "antecedentes": "Operacion simulada sin morosidad en antecedentes.",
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

SOLICITUD_RIESGO_ALTO = {
    "solicitud_id": "SOL-2026-002",
    "empresa": "Comercial Andina Ltda",
    "tipo_operacion": "factoring",
    "monto_solicitado": 200_000_000.0,
    "antecedentes": "Resultado sin aprobacion directa por indicadores criticos en rojo.",
    "finanzas": {
        "activo_corriente": 20_000_000.0,    # liquidez = 0.25 (ROJO < 1.0)
        "pasivo_corriente": 80_000_000.0,
        "pasivo_total": 450_000_000.0,      # endeudamiento = 4.50 (ROJO > 2.5)
        "patrimonio": 100_000_000.0,
        "deuda_financiera": 300_000_000.0,  # deuda/ebitda = 6.00 (ROJO > 4.0)
        "ebitda": 50_000_000.0,
        "flujo_caja_disponible": 10_000_000.0,  # dscr = 0.25 (ROJO < 1.1)
        "servicio_deuda": 40_000_000.0,
    },
}

REVISION_VALIDA = {
    "decision": "aprobar",
    "justificacion": "Se aprueba con seguimiento mensual del caso simulado.",
    "revisor": "analista_01",
}

CASOS = [
    # Válidos (V-)
    {
        "id": "V-01",
        "descripcion": "evaluacion valida con alerta AMARILLO en revision humana",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": SOLICITUD_VALIDA,
        "estado": 200,
        "contiene": "revision_humana_pendiente",
    },
    {
        "id": "V-02",
        "descripcion": "evaluacion valida con alerta ROJO sin revision humana pendiente",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": SOLICITUD_RIESGO_ALTO,
        "estado": 200,
        "contiene": "ROJO",
    },
    {
        "id": "V-03",
        "descripcion": "revision humana aprobando una evaluacion existente",
        "metodo": "POST",
        "ruta": "/evaluaciones/SOL-2026-001/revision",
        "json": REVISION_VALIDA,
        "estado": 200,
        "contiene": '"estado":"aprobado"',
    },
    {
        "id": "V-04",
        "descripcion": "comprobacion de salud del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },
    # Inválidos (I-)
    {
        "id": "I-01",
        "descripcion": "falta el campo empresa",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {k: v for k, v in SOLICITUD_VALIDA.items() if k != "empresa"},
        "estado": 422,
        "contiene": "entrada_invalidada",
    },
    {
        "id": "I-02",
        "descripcion": "empresa vacia",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {**SOLICITUD_VALIDA, "empresa": ""},
        "estado": 422,
        "contiene": "at least 2 characters",
    },
    {
        "id": "I-03",
        "descripcion": "empresa solo con espacios",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {**SOLICITUD_VALIDA, "empresa": "    "},
        "estado": 422,
        "contiene": "at least 2 characters",
    },
    {
        "id": "I-04",
        "descripcion": "antecedentes demasiado largos (1100 caracteres)",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {**SOLICITUD_VALIDA, "antecedentes": ANTECEDENTES_LARGOS},
        "estado": 422,
        "contiene": "at most 1000 characters",
    },
    {
        "id": "I-05",
        "descripcion": "monto_solicitado con tipo incorrecto",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "json": {**SOLICITUD_VALIDA, "monto_solicitado": "no_es_numero"},
        "estado": 422,
        "contiene": "valid number",
    },
    {
        "id": "I-06",
        "descripcion": "cuerpo que no es JSON valido",
        "metodo": "POST",
        "ruta": "/evaluaciones",
        "contenido": '{"solicitud_id": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-07",
        "descripcion": "identificador de solicitud mal formado en ruta",
        "metodo": "POST",
        "ruta": "/evaluaciones/ID_MALO/revision",
        "json": REVISION_VALIDA,
        "estado": 422,
        "contiene": "solicitud_id",
    },
    {
        "id": "I-08",
        "descripcion": "solicitud bien formada pero inexistente",
        "metodo": "POST",
        "ruta": "/evaluaciones/SOL-2026-999/revision",
        "json": REVISION_VALIDA,
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-09",
        "descripcion": "metodo no permitido en /evaluaciones",
        "metodo": "GET",
        "ruta": "/evaluaciones",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
    {
        "id": "I-10",
        "descripcion": "ruta que no existe",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
]


def ejecutar_caso(cliente, caso):
    """Envía el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            json=caso.get("json"),
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text