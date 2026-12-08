import pytest
from fastapi.testclient import TestClient

from servicio import config, respaldo
from servicio.cadena import ModeloSimulado, SIN_INFORMACION
from servicio.main import app
from servicio.respaldo import ModeloNoDisponible, ModeloReal, ModeloRespaldo, elegir_modelo

PROMPT = (
    "Evalúa el caso usando únicamente las políticas del contexto.\n"
    "Contexto:\n"
    "- [Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos] Umbrales de referencia.\n"
    "Consulta:\n"
    "liquidez corriente"
)
VACIO = "Evalúa el caso usando únicamente las políticas del contexto.\nContexto:\n\nConsulta:\nprueba"


# --- Elección del modelo ---

def test_por_omision_atiende_el_modelo_simulado(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_respaldo_no_afecta_si_no_se_pide_el_real(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_con_clave_pero_sin_cliente_integrado_sigue_sin_estar_listo(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", False)
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "cliente" in str(error.value).lower()
    assert "clave-de-prueba" not in str(error.value)


def test_con_cliente_integrado_y_clave_atiende_el_real(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", True)
    assert elegir_modelo().nombre == "real"


# --- Contrato entre implementaciones ---

def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    assert isinstance(modelo.generar(PROMPT), str)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_dice_que_no_sabe(modelo):
    assert modelo.generar(VACIO) == SIN_INFORMACION


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in ("simulado", "respaldo", "real")


# --- Salud y error 503 ---

def test_salud_dice_que_modelo_atiende(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    cliente = TestClient(app)
    resp = cliente.get("/salud")
    assert resp.status_code == 200
    assert resp.json()["modelo_activo"] == "simulado"


def test_salud_marca_el_respaldo_cuando_atiende(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    cliente = TestClient(app)
    resp = cliente.get("/salud")
    assert resp.status_code == 200
    assert resp.json()["modelo_activo"] == "respaldo"


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    cliente = TestClient(app)
    resp = cliente.get("/salud")
    assert resp.status_code == 503
    cuerpo = resp.json()
    assert cuerpo["estado"] == "error"
    assert cuerpo["modelo_activo"] == "ninguno"
    assert "motivo" in cuerpo


def test_evaluacion_sin_modelo_ni_permiso_responde_503_claro(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    cliente = TestClient(app)
    payload = {
        "solicitud_id": "SOL-2026-001",
        "empresa": "Logística del Pacífico SpA",
        "tipo_operacion": "capital_trabajo",
        "monto_solicitado": 85000000.0,
        "antecedentes": "Evaluación de prueba sin respaldo permitido.",
        "finanzas": {
            "activo_corriente": 120000000.0,
            "pasivo_corriente": 80000000.0,
            "pasivo_total": 250000000.0,
            "patrimonio": 150000000.0,
            "deuda_financiera": 140000000.0,
            "ebitda": 70000000.0,
            "flujo_caja_disponible": 65000000.0,
            "servicio_deuda": 45000000.0,
        },
    }
    resp = cliente.post("/evaluaciones", json=payload)
    assert resp.status_code == 503
    assert resp.json()["codigo"] == "modelo_no_disponible"