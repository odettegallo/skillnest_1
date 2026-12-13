from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica, respaldo
from servicio.errores import registrar
from servicio.esquemas import (
    DecisionHumana,
    ErrorRespuesta,
    ResultadoEvaluacion,
    SolicitudEvaluacion,
)

PATRON_SOLICITUD_ID = r"^SOL-\d{4}-[A-Za-z0-9-]+$"

SIN_MODELO = "Se pidio el modelo real, no esta disponible y no se permite respaldo."

ERRORES_EVALUACION = {
    503: {"model": ErrorRespuesta, "description": SIN_MODELO},
    422: {
        "model": ErrorRespuesta,
        "description": "La petición no cumple el formato o las reglas de validación.",
    },
}

ERRORES_REVISION = {
    404: {
        "model": ErrorRespuesta,
        "description": "No existe una evaluación registrada con el identificador indicado.",
    },
    422: {
        "model": ErrorRespuesta,
        "description": "Identificador o cuerpo de decisión humana con formato inválido.",
    },
}

app = FastAPI(
    title="CredIA - Servicio de Evaluación Crediticia Corporativa",
    version="0.2.0",
    description=(
        "API de simulación de evaluación crediticia corporativa en tres capas "
        "(esquemas, lógica y servicio HTTP) con cálculo de ratios, semáforos, "
        "pausa ante alertas AMARILLO, sanitización anti-inyección y manejo "
        "estandarizado de errores."
    ),
)

registrar(app)


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar el servicio",
    responses={503: {"description": SIN_MODELO}},
)
def salud():
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    datos = {"entorno": config.entorno(), "modelo": modelo}
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as error:
        datos |= {
            "estado": "error",
            "modelo_activo": "ninguno",
            "motivo": str(error),
        }
        return JSONResponse(datos, status_code=503)
    return {"estado": "ok", "modelo_activo": activo, **datos}


@app.post(
    "/evaluaciones",
    response_model=ResultadoEvaluacion,
    tags=["evaluaciones"],
    summary="Evaluar una solicitud crediticia simulada",
    responses=ERRORES_EVALUACION,
)
def crear_evaluacion(solicitud: SolicitudEvaluacion) -> ResultadoEvaluacion:
    """Calcula ratios, semáforos, políticas, revisión humana y memo de riesgo."""
    return logica.evaluar_solicitud(solicitud)


@app.post(
    "/evaluaciones/{solicitud_id}/revision",
    response_model=ResultadoEvaluacion,
    tags=["revision-humana"],
    summary="Registrar decisión humana sobre una evaluación",
    responses=ERRORES_REVISION,
)
def revisar_evaluacion(
    solicitud_id: Annotated[
        str,
        Path(
            pattern=PATRON_SOLICITUD_ID,
            description="Identificador de solicitud con formato SOL-YYYY-ID.",
            examples=["SOL-2026-001"],
        ),
    ],
    decision: DecisionHumana,
) -> ResultadoEvaluacion:
    """Resuelve una evaluación en revisión humana (aprobar o rechazar)."""
    resultado = logica.resolver_revision_humana(solicitud_id, decision)
    if resultado is None:
        raise HTTPException(
            status_code=404,
            detail=f"No existe la evaluacion {solicitud_id}.",
        )
    return resultado