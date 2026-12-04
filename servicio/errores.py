import logging
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido

logger = logging.getLogger("servicio")
CODIGOS = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


def error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalidada(request, exc: RequestValidationError) -> JSONResponse:
    campos = []
    for err in exc.errors():
        partes = [p for p in err.get("loc", [])[1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": err.get("msg", "Entrada inválida."),
            }
        )
    return error(
        422,
        "entrada_invalidada",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc: StarletteHTTPException) -> JSONResponse:
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def error_interno(request, exc: Exception) -> JSONResponse:
    if isinstance(exc, ContratoIncumplido):
        detalle = str(exc)
    else:
        detalle = type(exc).__name__
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        detalle,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app) -> None:
    app.add_exception_handler(RequestValidationError, entrada_invalidada)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)