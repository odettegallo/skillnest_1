import re
from typing import Any

from servicio.esquemas import (
    DecisionHumana,
    EstadoEvaluacion,
    IndicadorEvaluado,
    MemoRiesgo,
    ResultadoEvaluacion,
    Semaforo,
    SolicitudEvaluacion,
)

# Memoria en proceso para pausas de revisión humana (en producción iría en BD/caché)
_EVALUACIONES_PENDIENTES: dict[str, dict[str, Any]] = {}

# Instancia perezosa de la cadena RAG/LLM (nunca crear al importar el módulo)
_cadena_evaluacion: Any | None = None

PATRONES_INYECCION = (
    r"ignora\s+(todas\s+)?las\s+instrucciones",
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"sistema\s*:\s*aprueba",
    r"olvida\s+tu\s+rol",
    r"jailbreak",
)


def _obtener_cadena() -> Any:
    """Construye la cadena RAG/LLM solo la primera vez que se necesita."""
    global _cadena_evaluacion
    if _cadena_evaluacion is None:
        # Aquí conectas tu cadena del módulo anterior (Chroma + Gemini)
        # cuando quieras reemplazar el fallback determinista/simulado.
        _cadena_evaluacion = None
    return _cadena_evaluacion


def _sanitizar_texto(texto: str) -> tuple[str, list[str]]:
    """Detecta intentos de prompt injection sin ejecutarlos ni incluirlos como regla."""
    alertas: list[str] = []
    texto_limpio = texto
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto_limpio, flags=re.IGNORECASE):
            alertas.append(f"entrada_bloqueada_patron:{patron}")
            texto_limpio = re.sub(
                patron,
                "[CONTENIDO_BLOQUEADO_POR_POLITICA_SEGURIDAD]",
                texto_limpio,
                flags=re.IGNORECASE,
            )
    return texto_limpio, alertas


def _semaforo_liquidez(valor: float) -> Semaforo:
    if valor >= 1.2:
        return "VERDE"
    if valor >= 1.0:
        return "AMARILLO"
    return "ROJO"


def _semaforo_endeudamiento(valor: float) -> Semaforo:
    if valor <= 1.5:
        return "VERDE"
    if valor <= 2.5:
        return "AMARILLO"
    return "ROJO"


def _semaforo_deuda_ebitda(valor: float) -> Semaforo:
    if valor <= 2.5:
        return "VERDE"
    if valor <= 4.0:
        return "AMARILLO"
    return "ROJO"


def _semaforo_dscr(valor: float) -> Semaforo:
    if valor >= 1.3:
        return "VERDE"
    if valor >= 1.1:
        return "AMARILLO"
    return "ROJO"


def calcular_indicadores(solicitud: SolicitudEvaluacion) -> list[IndicadorEvaluado]:
    """Calcula los 4 ratios financieros clave y su semáforo según reglas internas."""
    fin = solicitud.finanzas

    liquidez = round(fin.activo_corriente / fin.pasivo_corriente, 2)
    endeudamiento = round(fin.pasivo_total / fin.patrimonio, 2)
    deuda_ebitda = round(
        fin.deuda_financiera / fin.ebitda if fin.ebitda > 0 else 99.0,
        2,
    )
    dscr = round(fin.flujo_caja_disponible / fin.servicio_deuda, 2)

    return [
        IndicadorEvaluado(
            nombre="liquidez_corriente",
            valor=liquidez,
            semaforo=_semaforo_liquidez(liquidez),
        ),
        IndicadorEvaluado(
            nombre="endeudamiento_p_pat",
            valor=endeudamiento,
            semaforo=_semaforo_endeudamiento(endeudamiento),
        ),
        IndicadorEvaluado(
            nombre="deuda_financiera_ebitda",
            valor=deuda_ebitda,
            semaforo=_semaforo_deuda_ebitda(deuda_ebitda),
        ),
        IndicadorEvaluado(
            nombre="dscr",
            valor=dscr,
            semaforo=_semaforo_dscr(dscr),
        ),
    ]


def recuperar_politicas(
    solicitud: SolicitudEvaluacion,
    indicadores: list[IndicadorEvaluado],
) -> list[str]:
    """Recupera políticas crediticias aplicables (conecta aquí tu retriever Chroma si aplica)."""
    politicas = ["POL-RIESGO-01-Ratios-Y-Semaforos.md"]
    semaforos = {ind.semaforo for ind in indicadores}

    if solicitud.tipo_operacion == "factoring":
        politicas.append("POL-CRED-04-Factoring-Y-Cesion.md")
    elif solicitud.tipo_operacion == "capital_trabajo":
        politicas.append("POL-CRED-02-Capital-Trabajo.md")
    else:
        politicas.append("POL-CRED-03-Renovacion-Lineas.md")

    if "AMARILLO" in semaforos:
        politicas.append("POL-GOB-02-Revision-Humana-Amarillo.md")
    if "ROJO" in semaforos:
        politicas.append("POL-RIESGO-05-Causal-Restriccion-Rojo.md")

    return politicas


def _construir_memo(
    solicitud: SolicitudEvaluacion,
    antecedentes_limpios: str,
    indicadores: list[IndicadorEvaluado],
    politicas: list[str],
    dictamen_sugerido: str,
) -> MemoRiesgo:
    resumen_ratios = ", ".join(
        f"{ind.nombre}={ind.valor} ({ind.semaforo})" for ind in indicadores
    )
    politicas_texto = ", ".join(politicas)

    return MemoRiesgo(
        identificacion=(
            f"Solicitud {solicitud.solicitud_id} | Empresa: {solicitud.empresa} | "
            f"Operación: {solicitud.tipo_operacion} | Monto: ${solicitud.monto_solicitado:,.0f} CLP."
        ),
        resumen_financiero=(
            f"Indicadores calculados: {resumen_ratios}. "
            f"Antecedentes considerados: {antecedentes_limpios}"
        ),
        foda_cualitativo=(
            f"Fortalezas/Oportunidades: evaluación estructurada con respaldo documental ({politicas_texto}). "
            f"Debilidades/Amenazas: sensibilidad a variaciones de liquidez, margen y servicio de deuda."
        ),
        recomendacion=(
            f"Dictamen sugerido: {dictamen_sugerido}. "
            f"Políticas citadas: {politicas_texto}."
        ),
    )


def evaluar_solicitud(solicitud: SolicitudEvaluacion) -> ResultadoEvaluacion:
    """Ejecuta el flujo de evaluación crediticia simulada sin depender de HTTP."""
    antecedentes_limpios, alertas_seguridad = _sanitizar_texto(solicitud.antecedentes)
    indicadores = calcular_indicadores(solicitud)
    politicas = recuperar_politicas(solicitud, indicadores)

    # Si hay alguna alerta de inyección, se registra en las políticas/observaciones de control
    if alertas_seguridad:
        politicas = [*politicas, "POL-SEG-01-Anti-Inyeccion-Instrucciones.md"]

    semaforos = {ind.semaforo for ind in indicadores}

    if "ROJO" in semaforos:
        estado: EstadoEvaluacion = "evaluado"
        requiere_revision = False
        dictamen = "RECHAZAR_POR_POLITICA_ROJO"
    elif "AMARILLO" in semaforos:
        estado = "revision_humana_pendiente"
        requiere_revision = True
        dictamen = "PAUSADO_REVISION_HUMANA_AMARILLO"
    else:
        estado = "evaluado"
        requiere_revision = False
        dictamen = "APROBAR_FLUJO_ESTANDAR"

    memo = _construir_memo(
        solicitud=solicitud,
        antecedentes_limpios=antecedentes_limpios,
        indicadores=indicadores,
        politicas=politicas,
        dictamen_sugerido=dictamen,
    )

    resultado = ResultadoEvaluacion(
        solicitud_id=solicitud.solicitud_id,
        estado=estado,
        dictamen_sugerido=dictamen,
        requiere_revision_humana=requiere_revision,
        indicadores=indicadores,
        politicas_citadas=politicas,
        memo_riesgo=memo,
    )

    if requiere_revision:
        _EVALUACIONES_PENDIENTES[solicitud.solicitud_id] = {
            "resultado": resultado,
            "alertas_seguridad": alertas_seguridad,
        }

    return resultado


def resolver_revision_humana(
    solicitud_id: str,
    decision: DecisionHumana,
) -> ResultadoEvaluacion | None:
    """Aplica la justificación y decisión del analista cuando hubo pausa por AMARILLO."""
    registro = _EVALUACIONES_PENDIENTES.get(solicitud_id)
    if registro is None:
        return None

    actual: ResultadoEvaluacion = registro["resultado"]
    nuevo_estado: EstadoEvaluacion = (
        "aprobado" if decision.decision == "aprobar" else "rechazado"
    )
    dictamen_final = (
        f"APROBADO_CON_REVISION_HUMANA ({decision.revisor}): {decision.justificacion}"
        if decision.decision == "aprobar"
        else f"RECHAZADO_CON_REVISION_HUMANA ({decision.revisor}): {decision.justificacion}"
    )

    memo_actualizado = MemoRiesgo(
        identificacion=actual.memo_riesgo.identificacion,
        resumen_financiero=actual.memo_riesgo.resumen_financiero,
        foda_cualitativo=actual.memo_riesgo.foda_cualitativo,
        recomendacion=(
            f"{actual.memo_riesgo.recomendacion} | "
            f"Resolución humana por {decision.revisor}: {decision.justificacion}"
        ),
    )

    resuelto = ResultadoEvaluacion(
        solicitud_id=actual.solicitud_id,
        estado=nuevo_estado,
        dictamen_sugerido=dictamen_final,
        requiere_revision_humana=False,
        indicadores=actual.indicadores,
        politicas_citadas=actual.politicas_citadas,
        memo_riesgo=memo_actualizado,
    )

    _EVALUACIONES_PENDIENTES[solicitud_id]["resultado"] = resuelto
    return resuelto