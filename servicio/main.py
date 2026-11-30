from fastapi import FastAPI, HTTPException

from servicio import logica
from servicio.esquemas import (
    DecisionHumana,
    ResultadoEvaluacion,
    SolicitudEvaluacion,
)

app = FastAPI(
    title="CredIA - Servicio de Evaluación Crediticia",
    version="0.1.0",
    description=(
        "Evalúa solicitudes crediticias simuladas, calcula ratios y semáforos, "
        "cita políticas internas, genera borrador de memo de riesgo y gestiona "
        "la revisión humana ante alertas AMARILLO."
    ),
)


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el servicio",
)
def salud():
    return {"estado": "ok"}


@app.post(
    "/evaluaciones",
    response_model=ResultadoEvaluacion,
    tags=["evaluaciones"],
    summary="Evaluar solicitud crediticia simulada",
)
def crear_evaluacion(solicitud: SolicitudEvaluacion):
    """Calcula ratios financieros, semáforos, citas de política y borrador de memo."""
    return logica.evaluar_solicitud(solicitud)


@app.post(
    "/evaluaciones/{solicitud_id}/revision",
    response_model=ResultadoEvaluacion,
    tags=["revision_humana"],
    summary="Registrar revisión y justificación humana",
)
def registrar_revision_humana(
    solicitud_id: str,
    decision: DecisionHumana,
):
    """Resuelve una solicitud pausada en semáforo AMARILLO con justificación explícita."""
    resultado = logica.resolver_revision_humana(solicitud_id, decision)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No existe una evaluación pendiente para la solicitud '{solicitud_id}'.",
        )
    return resultado