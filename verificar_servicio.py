import logging
from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app

client = TestClient(app)

CASO_AMARILLO = {
    "solicitud_id": "SOL-2026-001",
    "empresa": "  Logística del Pacífico SpA  ",
    "tipo_operacion": "capital_trabajo",
    "monto_solicitado": 85_000_000.0,
    "antecedentes": "Operación simulada sin morosidad.",
    "finanzas": {
        "activo_corriente": 120_000_000.0,
        "pasivo_corriente": 80_000_000.0,  # liquidez = 1.50 (VERDE)
        "pasivo_total": 250_000_000.0,
        "patrimonio": 150_000_000.0,  # endeudamiento = 1.67 (AMARILLO)
        "deuda_financiera": 140_000_000.0,
        "ebitda": 70_000_000.0,  # deuda/EBITDA = 2.00 (VERDE)
        "flujo_caja_disponible": 65_000_000.0,
        "servicio_deuda": 45_000_000.0,  # DSCR = 1.44 (VERDE)
    },
}


def test_salud():
    r = client.get("/salud")
    assert r.status_code == 200
    assert r.json()["estado"] == "ok"


def test_evaluacion_amarillo_y_revision_humana():
    logica.EVALUACIONES.clear()
    r = client.post("/evaluaciones", json=CASO_AMARILLO)
    assert r.status_code == 200
    data = r.json()
    assert data["estado"] == "revision_humana_pendiente"
    assert data["requiere_revision_humana"] is True
    assert len(data["indicadores"]) == 4
    assert data["memo_riesgo"]["identificacion"]
    assert data["memo_riesgo"]["resumen_financiero"]
    assert data["memo_riesgo"]["foda_cualitativo"]
    assert data["memo_riesgo"]["recomendacion"]

    r_rev = client.post(
        "/evaluaciones/SOL-2026-001/revision",
        json={
            "decision": "aprobar",
            "justificacion": "Se aprueba con seguimiento mensual del pasivo.",
            "revisor": "analista_01",
        },
    )
    assert r_rev.status_code == 200
    assert r_rev.json()["estado"] == "aprobado"
    assert r_rev.json()["requiere_revision_humana"] is False


def test_errores_422_formato_unificado():
    # Cuerpo con empresa vacía/espacios y monto inválido
    r = client.post(
        "/evaluaciones",
        json={
            **CASO_AMARILLO,
            "solicitud_id": "SOL-2026-002",
            "empresa": "   ",
            "monto_solicitado": -10,
        },
    )
    assert r.status_code == 422
    cuerpo = r.json()
    assert cuerpo["codigo"] == "entrada_invalidada"
    assert "mensaje" in cuerpo
    assert isinstance(cuerpo["campos"], list) and len(cuerpo["campos"]) >= 2

    # Identificador de ruta mal formado
    r_id = client.post(
        "/evaluaciones/ID_MALO/revision",
        json={
            "decision": "aprobar",
            "justificacion": "Justificación válida de prueba.",
            "revisor": "analista_01",
        },
    )
    assert r_id.status_code == 422
    assert r_id.json()["codigo"] == "entrada_invalidada"


def test_error_404_y_405():
    logica.EVALUACIONES.clear()
    r_404 = client.post(
        "/evaluaciones/SOL-2026-999/revision",
        json={
            "decision": "rechazar",
            "justificacion": "No existe la evaluación solicitada.",
            "revisor": "analista_01",
        },
    )
    assert r_404.status_code == 404
    assert r_404.json()["codigo"] == "no_encontrado"

    r_405 = client.get("/evaluaciones")
    assert r_405.status_code == 405
    assert r_405.json()["codigo"] == "metodo_no_permitido"


def test_openapi_documenta_errores():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    paths = r.json()["paths"]
    assert "422" in paths["/evaluaciones"]["post"]["responses"]
    assert "404" in paths["/evaluaciones/{solicitud_id}/revision"]["post"]["responses"]
    assert "422" in paths["/evaluaciones/{solicitud_id}/revision"]["post"]["responses"]


def test_error_500_sin_filtrar_detalles(caplog):
    original = logica.evaluar_solicitud

    def fallar(_solicitud):
        raise RuntimeError("clave secreta falsa 123")

    logica.evaluar_solicitud = fallar
    try:
        cliente_sin_raise = TestClient(app, raise_server_exceptions=False)
        with caplog.at_level(logging.ERROR, logger="servicio"):
            r = cliente_sin_raise.post("/evaluaciones", json=CASO_AMARILLO)
        assert r.status_code == 500
        cuerpo = r.json()
        assert cuerpo["codigo"] == "error_interno"
        assert "clave secreta falsa 123" not in r.text
    finally:
        logica.evaluar_solicitud = original


def ejecutar_todo():
    test_salud()
    test_evaluacion_amarillo_y_revision_humana()
    test_errores_422_formato_unificado()
    test_error_404_y_405()
    test_openapi_documenta_errores()
    print("Todas las comprobaciones de CredIA pasaron correctamente.")


if __name__ == "__main__":
    ejecutar_todo()