from servicio import logica
from servicio.esquemas import DecisionHumana, IndicadorEvaluado, MemoRiesgo, ResultadoEvaluacion


def _resultado_falso(solicitud_id: str, estado: str = "revision_humana_pendiente") -> ResultadoEvaluacion:
    return ResultadoEvaluacion(
        solicitud_id=solicitud_id,
        estado=estado,
        dictamen_sugerido="OBSERVADO_REVISION_HUMANA",
        requiere_revision_humana=(estado == "revision_humana_pendiente"),
        indicadores=[
            IndicadorEvaluado(
                nombre="liquidez_corriente",
                valor=1.1,
                semaforo="AMARILLO",
            )
        ],
        politicas_citadas=["Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos"],
        memo_riesgo=MemoRiesgo(
            identificacion=f"Solicitud {solicitud_id}",
            resumen_financiero="Liquidez en AMARILLO.",
            foda_cualitativo="Caso simulado de prueba.",
            recomendacion="Derivar a revisión humana.",
        ),
    )


def test_obtener_evaluacion_inexistente_devuelve_none(monkeypatch):
    monkeypatch.setattr(logica, "EVALUACIONES", {})
    assert logica.obtener_evaluacion("SOL-2026-999") is None


def test_obtener_evaluacion_existente_devuelve_resultado(monkeypatch):
    simuladas = {"SOL-2026-001": _resultado_falso("SOL-2026-001")}
    monkeypatch.setattr(logica, "EVALUACIONES", simuladas)
    encontrada = logica.obtener_evaluacion("SOL-2026-001")
    assert encontrada is not None
    assert encontrada.solicitud_id == "SOL-2026-001"


def test_resolver_revision_humana_inexistente_devuelve_none(monkeypatch):
    monkeypatch.setattr(logica, "EVALUACIONES", {})
    monkeypatch.setattr(logica, "_registrar_traza_jsonl", lambda **kwargs: None)
    decision = DecisionHumana(
        decision="aprobar",
        justificacion="Validación de respaldo en prueba unitaria.",
        revisor="analista_test",
    )
    assert logica.resolver_revision_humana("SOL-2026-404", decision) is None


def test_contrato_estado_evaluacion_es_valido_o_none(monkeypatch):
    estados_validos = {"evaluado", "revision_humana_pendiente", "aprobado", "rechazado"}
    simuladas = {
        "SOL-2026-001": _resultado_falso("SOL-2026-001", estado="evaluado"),
        "SOL-2026-002": _resultado_falso("SOL-2026-002", estado="revision_humana_pendiente"),
    }
    monkeypatch.setattr(logica, "EVALUACIONES", simuladas)

    for sol_id in ("SOL-2026-001", "SOL-2026-002", "SOL-2026-NO-EXISTE"):
        actual = logica.obtener_evaluacion(sol_id)
        assert actual is None or actual.estado in estados_validos