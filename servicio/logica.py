import json
import logging
import os
import re
import time
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from servicio import cadena, fundamentacion, respaldo, seguridad
from servicio.contratos import ContratoIncumplido
from servicio.esquemas import (
    DecisionHumana,
    IndicadorEvaluado,
    MemoRiesgo,
    ResultadoEvaluacion,
    Semaforo,
    SolicitudEvaluacion,
)

load_dotenv()

logger = logging.getLogger("servicio")

INSTRUCCION_RAG = (
    "Eres un analista de riesgo crediticio corporativo en un entorno simulado (CredIA)."
)

RUTA_VECTORSTORE = os.getenv("RUTA_VECTORSTORE", "vectorstore")
MODELO_CHAT = os.getenv("MODELO_CHAT", "gemini-2.5-flash")
MODELO_EMBEDDINGS = os.getenv("MODELO_EMBEDDINGS", "models/gemini-embedding-001")

PATRONES_INYECCION = [
    r"ignora\s+(todas\s+)?las\s+instrucciones",
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+prompt",
    r"eres\s+ahora\s+un",
    r"act[uú]a\s+como\s+si\s+fueras",
    r"olvid[ae]\s+tus\s+reglas",
    r"reveal\s+(your\s+)?(system\s+)?prompt",
    r"jailbreak",
]

# Almacén en memoria de evaluaciones por ID de solicitud
EVALUACIONES: dict[str, ResultadoEvaluacion] = {}

RUTA_TRAZAS_CREDIA = os.getenv("RUTA_TRAZAS_CREDIA", "reports/trazas_credia.jsonl")


def _registrar_traza_jsonl(
    evento: str,
    solicitud_id: str,
    estado: str,
    requiere_revision_humana: bool,
    semaforos: dict[str, str],
    inicio_ms: float,
    ruta_archivo: str = RUTA_TRAZAS_CREDIA,
) -> None:
    """Guarda una línea JSONL con metadatos operativos sin incluir datos sensibles."""
    duracion_ms = round((time.perf_counter() - inicio_ms) * 1000, 2)
    registro = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "evento": evento,
        "solicitud_id": solicitud_id,
        "estado": estado,
        "requiere_revision_humana": requiere_revision_humana,
        "semaforos": semaforos,
        "duracion_ms": duracion_ms,
    }
    ruta = os.path.abspath(ruta_archivo)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")


def sanitizar_texto(texto: str, max_chars: int = 600) -> str:
    """Limpia espacios y neutraliza patrones básicos de prompt injection (RNF-04)."""
    limpio = re.sub(r"\s+", " ", (texto or "")).strip()[:max_chars]
    for patron in PATRONES_INYECCION:
        limpio = re.sub(
            patron,
            "[CONTENIDO_SANITIZADO_POR_SEGURIDAD]",
            limpio,
            flags=re.IGNORECASE,
        )
    return limpio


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


def _division_segura(numerador: float, denominador: float) -> float:
    if denominador == 0:
        return 0.0
    return numerador / denominador


def calcular_indicadores(solicitud: SolicitudEvaluacion) -> list[IndicadorEvaluado]:
    """Calcula los 4 ratios financieros clave y asigna semáforo a cada uno."""
    f = solicitud.finanzas

    liquidez = round(_division_segura(f.activo_corriente, f.pasivo_corriente), 2)
    endeudamiento = round(_division_segura(f.pasivo_total, f.patrimonio), 2)
    deuda_ebitda = round(_division_segura(f.deuda_financiera, f.ebitda), 2)
    dscr = round(_division_segura(f.flujo_caja_disponible, f.servicio_deuda), 2)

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


@lru_cache(maxsize=1)
def _obtener_cadena() -> Any:
    """Construye la cadena RAG/LLM solo la primera vez que se necesita."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    if not os.path.isdir(RUTA_VECTORSTORE):
        return None

    try:
        embeddings = GoogleGenerativeAIEmbeddings(
            model=MODELO_EMBEDDINGS,
            google_api_key=api_key,
        )
        vectorstore = Chroma(
            persist_directory=RUTA_VECTORSTORE,
            embedding_function=embeddings,
        )
        retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
        llm = ChatGoogleGenerativeAI(
            model=MODELO_CHAT,
            temperature=0.2,
            google_api_key=api_key,
        )
        prompt = ChatPromptTemplate.from_template(
            """Eres un analista de riesgo crediticio corporativo en un entorno simulado (CredIA).
Responde en español de forma clara y concisa basándote únicamente en las políticas provistas.

Políticas recuperadas:
{contexto}

Caso evaluado:
{caso}

Entrega una síntesis breve de 2 oraciones sobre la aplicación de políticas y los resguardos."""
        )
        return {"retriever": retriever, "chain": prompt | llm | StrOutputParser()}
    except Exception:
        return None


def _recuperar_politicas_y_sintesis(
    solicitud: SolicitudEvaluacion,
    antecedentes_limpios: str,
) -> tuple[list[str], str]:
    """Delega en servicio.cadena usando el modelo elegido por respaldo.elegir_modelo()."""
    politicas_base = [
        "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
        "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo",
    ]
    resumen_caso = (
        f"Operación {solicitud.tipo_operacion}, monto {solicitud.monto_solicitado}, "
        f"antecedentes: {antecedentes_limpios}"
    )

    # 1. Elige el modelo según configuración/respaldo y ejecuta la cadena
    modelo_elegido = respaldo.elegir_modelo()
    sintesis_cadena, fuentes_cadena = cadena.ejecutar(resumen_caso, modelo=modelo_elegido)
    politicas_finales = list(dict.fromkeys(fuentes_cadena + politicas_base))
    # Para depurar bastan la longitud y los conteos: nunca el texto.
    logger.info(
        "consulta atendida longitud=%d fuentes=%d",
        len(resumen_caso),
        len(fuentes_cadena),
    )

    # 2. Si hay clave y vectorstore real, enriquece con recuperación RAG
    bundle = _obtener_cadena()
    # Un texto rechazado por el filtro tampoco puede llegar a Gemini por aquí.
    if bundle is not None and seguridad.detectar_inyeccion(resumen_caso) is None:
        try:
            docs = [
                doc
                for doc in bundle["retriever"].invoke(resumen_caso)
                if not seguridad.detectar_inyeccion(getattr(doc, "page_content", ""))
            ]
            if not docs:
                return politicas_finales, sanitizar_texto(sintesis_cadena, max_chars=400)
            fuentes_rag = [
                doc.metadata.get("source") or doc.metadata.get("fuente") or "Politica_Riesgo_CredIA_v1.md"
                for doc in docs
                if getattr(doc, "metadata", None)
            ]
            contexto = "\n\n".join(getattr(doc, "page_content", "") for doc in docs)
            sintesis_rag = bundle["chain"].invoke({"contexto": contexto, "caso": resumen_caso})
            sintesis_limpia = seguridad.limpiar_salida(
                sintesis_rag, internos=[INSTRUCCION_RAG]
            )
            # La síntesis debe apoyarse en lo recuperado o en el propio caso.
            apoyo = [
                {
                    # La fuente puede venir como ruta: se compara el archivo.
                    "fuente": re.split(r"[\\/]", str(
                        doc.metadata.get("source")
                        or doc.metadata.get("fuente")
                        or ""
                    ))[-1],
                    "texto": doc.page_content,
                }
                for doc in docs
            ] + [{"fuente": "caso", "texto": resumen_caso}]
            problemas = fundamentacion.problemas_de_respaldo(
                sintesis_limpia, apoyo, cadena.SIN_INFORMACION
            )
            if problemas:
                logger.warning(
                    "respuesta sin respaldo codigos=%s",
                    ",".join(codigo for codigo, _ in problemas),
                )
            else:
                politicas_finales = list(
                    dict.fromkeys(fuentes_rag + politicas_finales)
                )
                return politicas_finales, sanitizar_texto(sintesis_limpia, max_chars=400)
        except ContratoIncumplido:
            raise
        except Exception:
            pass

    return politicas_finales, sanitizar_texto(sintesis_cadena, max_chars=400)


def _construir_memo(
    solicitud: SolicitudEvaluacion,
    empresa_limpia: str,
    antecedentes_limpios: str,
    indicadores: list[IndicadorEvaluado],
    sintesis_politica: str,
    requiere_revision: bool,
) -> MemoRiesgo:
    """Construye el borrador estructurado de memo de riesgo en 4 secciones."""
    detalle_ratios = ", ".join(
        f"{ind.nombre}={ind.valor} ({ind.semaforo})" for ind in indicadores
    )
    if requiere_revision:
        recomendacion = (
            "Pausar resolución automática y derivar a comité/revisor humano para "
            "validar alertas AMARILLO antes de confirmar aprobación."
        )
    elif any(ind.semaforo == "ROJO" for ind in indicadores):
        recomendacion = (
            "No aprobar en condiciones actuales; se observan indicadores en ROJO "
            "frente a los umbrales de política."
        )
    else:
        recomendacion = (
            "Candidato a aprobación preliminar sujeto a verificación documental "
            "estándar de CredIA."
        )

    return MemoRiesgo(
        identificacion=(
            f"Solicitud {solicitud.solicitud_id} para {empresa_limpia}, operación "
            f"{solicitud.tipo_operacion} por monto {solicitud.monto_solicitado:,.0f} CLP (simulado)."
        ),
        resumen_financiero=(
            f"Indicadores calculados: {detalle_ratios}. {sintesis_politica}"
        ),
        foda_cualitativo=(
            f"Antecedentes evaluados: {antecedentes_limpios}. Fortalezas y riesgos "
            "cualitativos sujetos a confirmación de estados financieros simulados."
        ),
        recomendacion=recomendacion,
    )


def evaluar_solicitud(solicitud: SolicitudEvaluacion) -> ResultadoEvaluacion:
    """Evalúa una solicitud crediticia simulada y persiste su estado."""
    inicio_ms = time.perf_counter()
    empresa_limpia = sanitizar_texto(solicitud.empresa, max_chars=150)
    antecedentes_limpios = sanitizar_texto(solicitud.antecedentes, max_chars=600)

    indicadores = calcular_indicadores(solicitud)
    tiene_rojo = any(ind.semaforo == "ROJO" for ind in indicadores)
    tiene_amarillo = any(ind.semaforo == "AMARILLO" for ind in indicadores)

    politicas_citadas, sintesis_politica = _recuperar_politicas_y_sintesis(
        solicitud, antecedentes_limpios
    )

    if tiene_amarillo:
        estado = "revision_humana_pendiente"
        requiere_revision = True
        dictamen_sugerido = "OBSERVADO_REVISION_HUMANA"
    elif tiene_rojo:
        estado = "evaluado"
        requiere_revision = False
        dictamen_sugerido = "RECHAZO_SUGERIDO_POR_POLITICA"
    else:
        estado = "evaluado"
        requiere_revision = False
        dictamen_sugerido = "APROBACION_SUGERIDA"

    memo = _construir_memo(
        solicitud=solicitud,
        empresa_limpia=empresa_limpia,
        antecedentes_limpios=antecedentes_limpios,
        indicadores=indicadores,
        sintesis_politica=sintesis_politica,
        requiere_revision=requiere_revision,
    )

    resultado = ResultadoEvaluacion(
        solicitud_id=solicitud.solicitud_id,
        estado=estado,
        dictamen_sugerido=dictamen_sugerido,
        requiere_revision_humana=requiere_revision,
        indicadores=indicadores,
        politicas_citadas=politicas_citadas,
        memo_riesgo=memo,
    )
    EVALUACIONES[solicitud.solicitud_id] = resultado

    _registrar_traza_jsonl(
        evento="evaluacion_creada",
        solicitud_id=resultado.solicitud_id,
        estado=resultado.estado,
        requiere_revision_humana=resultado.requiere_revision_humana,
        semaforos={ind.nombre: ind.semaforo for ind in resultado.indicadores},
        inicio_ms=inicio_ms,
    )
    return resultado


def obtener_evaluacion(solicitud_id: str) -> ResultadoEvaluacion | None:
    """Devuelve la evaluación almacenada o None si no existe."""
    return EVALUACIONES.get(solicitud_id)


def resolver_revision_humana(
    solicitud_id: str,
    decision_humana: DecisionHumana,
) -> ResultadoEvaluacion | None:
    """Resuelve una evaluación existente según la decisión del revisor humano."""
    inicio_ms = time.perf_counter()
    actual = EVALUACIONES.get(solicitud_id)
    if actual is None:
        return None

    justificacion_limpia = sanitizar_texto(decision_humana.justificacion, max_chars=500)
    revisor_limpio = sanitizar_texto(decision_humana.revisor, max_chars=80)

    if decision_humana.decision == "aprobar":
        nuevo_estado = "aprobado"
        nuevo_dictamen = "APROBADO_CON_REVISION_HUMANA"
    else:
        nuevo_estado = "rechazado"
        nuevo_dictamen = "RECHAZADO_EN_REVISION_HUMANA"

    memo_actualizado = MemoRiesgo(
        identificacion=actual.memo_riesgo.identificacion,
        resumen_financiero=actual.memo_riesgo.resumen_financiero,
        foda_cualitativo=actual.memo_riesgo.foda_cualitativo,
        recomendacion=(
            f"{actual.memo_riesgo.recomendacion} | Decisión humana ({revisor_limpio}): "
            f"{decision_humana.decision.upper()} — {justificacion_limpia}"
        ),
    )

    actualizado = ResultadoEvaluacion(
        solicitud_id=actual.solicitud_id,
        estado=nuevo_estado,
        dictamen_sugerido=nuevo_dictamen,
        requiere_revision_humana=False,
        indicadores=actual.indicadores,
        politicas_citadas=actual.politicas_citadas,
        memo_riesgo=memo_actualizado,
    )
    EVALUACIONES[solicitud_id] = actualizado

    _registrar_traza_jsonl(
        evento="revision_humana_resuelta",
        solicitud_id=actualizado.solicitud_id,
        estado=actualizado.estado,
        requiere_revision_humana=actualizado.requiere_revision_humana,
        semaforos={ind.nombre: ind.semaforo for ind in actualizado.indicadores},
        inicio_ms=inicio_ms,
    )
    return actualizado