from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Semaforo = Literal["VERDE", "AMARILLO", "ROJO"]
EstadoEvaluacion = Literal[
    "evaluado",
    "revision_humana_pendiente",
    "aprobado",
    "rechazado",
]


class DatosFinancieros(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    activo_corriente: float = Field(
        gt=0,
        description="Total de activos corrientes de la empresa solicitante (mayor que 0).",
        examples=[120_000_000.0],
    )
    pasivo_corriente: float = Field(
        gt=0,
        description="Total de pasivos corrientes de la empresa solicitante (mayor que 0).",
        examples=[80_000_000.0],
    )
    pasivo_total: float = Field(
        ge=0,
        description="Total de pasivos de la empresa solicitante (mayor o igual a 0).",
        examples=[250_000_000.0],
    )
    patrimonio: float = Field(
        gt=0,
        description="Patrimonio neto contable de la empresa solicitante (mayor que 0).",
        examples=[150_000_000.0],
    )
    deuda_financiera: float = Field(
        ge=0,
        description="Deuda financiera total vigente de la empresa (mayor o igual a 0).",
        examples=[140_000_000.0],
    )
    ebitda: float = Field(
        description="EBITDA anual de referencia para evaluar capacidad de pago.",
        examples=[70_000_000.0],
    )
    flujo_caja_disponible: float = Field(
        description="Flujo de caja disponible para el servicio de deuda.",
        examples=[65_000_000.0],
    )
    servicio_deuda: float = Field(
        gt=0,
        description="Monto anual de capital e intereses / servicio de deuda (mayor que 0).",
        examples=[45_000_000.0],
    )


class SolicitudEvaluacion(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    solicitud_id: str = Field(
        min_length=3,
        max_length=40,
        pattern=r"^SOL-\d{4}-[A-Za-z0-9-]+$",
        description="Identificador con formato SOL-YYYY-ID (entre 3 y 40 caracteres).",
        examples=["SOL-2026-001"],
    )
    empresa: str = Field(
        min_length=2,
        max_length=150,
        description="Nombre o razón social ficticia de la empresa (entre 2 y 150 caracteres).",
        examples=["Logística del Pacífico SpA"],
    )
    tipo_operacion: Literal[
        "renovacion_linea",
        "capital_trabajo",
        "factoring",
    ] = Field(
        description="Tipo de operación crediticia solicitada.",
        examples=["capital_trabajo"],
    )
    monto_solicitado: float = Field(
        gt=0,
        description="Monto solicitado en pesos chilenos (CLP) simulados (mayor que 0).",
        examples=[85_000_000.0],
    )
    antecedentes: str = Field(
        min_length=5,
        max_length=1000,
        description="Resumen de antecedentes del caso simulado (entre 5 y 1000 caracteres).",
        examples=[
            "Renovación de capital de trabajo sin morosidad reportada en antecedentes simulados."
        ],
    )
    finanzas: DatosFinancieros = Field(
        description="Antecedentes financieros utilizados para calcular los ratios clave.",
        examples=[
            {
                "activo_corriente": 120_000_000.0,
                "pasivo_corriente": 80_000_000.0,
                "pasivo_total": 250_000_000.0,
                "patrimonio": 150_000_000.0,
                "deuda_financiera": 140_000_000.0,
                "ebitda": 70_000_000.0,
                "flujo_caja_disponible": 65_000_000.0,
                "servicio_deuda": 45_000_000.0,
            }
        ],
    )


class IndicadorEvaluado(BaseModel):
    nombre: str = Field(
        description="Nombre del indicador financiero (ej. liquidez_corriente, endeudamiento_p_pat, deuda_financiera_ebitda, dscr)."
    )
    valor: float = Field(
        description="Valor numérico calculado del indicador."
    )
    semaforo: Semaforo = Field(
        description="Clasificación del indicador según política interna: VERDE, AMARILLO o ROJO."
    )


class MemoRiesgo(BaseModel):
    identificacion: str = Field(
        description="Sección 1 del borrador: identificación de la empresa, operación y monto."
    )
    resumen_financiero: str = Field(
        description="Sección 2 del borrador: lectura de ratios clave y semáforos."
    )
    foda_cualitativo: str = Field(
        description="Sección 3 del borrador: fortalezas, oportunidades, debilidades y amenazas."
    )
    recomendacion: str = Field(
        description="Sección 4 del borrador: recomendación preliminar de riesgo."
    )


class ResultadoEvaluacion(BaseModel):
    solicitud_id: str = Field(
        description="Identificador de la solicitud evaluada."
    )
    estado: EstadoEvaluacion = Field(
        description="Estado del flujo; usa 'revision_humana_pendiente' si algún indicador está en AMARILLO."
    )
    dictamen_sugerido: str = Field(
        description="Dictamen preliminar o sugerido según ratios y reglas de política."
    )
    requiere_revision_humana: bool = Field(
        description="Indica si se detuvo la aprobación automática para confirmación o justificación humana."
    )
    indicadores: list[IndicadorEvaluado] = Field(
        description="Lista de indicadores financieros calculados con su respectivo semáforo (al menos 4)."
    )
    politicas_citadas: list[str] = Field(
        description="Documentos o reglas de política crediticia recuperados que respaldan la evaluación."
    )
    memo_riesgo: MemoRiesgo = Field(
        description="Borrador estructurado de memo de riesgo con 4 secciones."
    )


class DecisionHumana(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    decision: Literal["aprobar", "rechazar"] = Field(
        description="Decisión final del revisor humano tras evaluar alertas AMARILLO.",
        examples=["aprobar"],
    )
    justificacion: str = Field(
        min_length=5,
        max_length=600,
        description="Justificación explícita del revisor humano (entre 5 y 600 caracteres).",
        examples=[
            "Se valida cobertura de flujo y se acepta observación AMARILLO bajo condición de seguimiento mensual."
        ],
    )
    revisor: str = Field(
        min_length=3,
        max_length=80,
        description="Identificación o rol del analista/revisor (entre 3 y 80 caracteres).",
        examples=["analista_riesgo_01"],
    )


class CampoInvalido(BaseModel):
    campo: str = Field(
        description="Campo que no cumple la regla."
    )
    problema: str = Field(
        description="Qué regla incumple."
    )


class ErrorRespuesta(BaseModel):
    codigo: str = Field(
        description="Código estable del error."
    )
    mensaje: str = Field(
        description="Explicación legible del error."
    )
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Detalle por campo, si aplica."
    )