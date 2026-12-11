import logging
from typing import Any

from servicio import fundamentacion, seguridad
from servicio.contratos import Fragmento, exigir

logger = logging.getLogger("servicio")

INSTRUCCION = "Evalúa el caso usando únicamente las políticas del contexto."

POLITICAS_REFERENCIA = [
    {
        "fuente": "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
        "palabras": ("liquidez", "corriente", "endeudamiento", "patrimonio", "ebitda", "dscr", "deuda"),
        "texto": (
            "Umbrales de referencia en política crediticia: liquidez corriente >= 1.2 verde / >= 1.0 amarillo; "
            "endeudamiento patrimonio <= 1.5x verde / <= 2.5x amarillo; "
            "deuda financiera/EBITDA <= 2.5x verde / <= 4.0x amarillo; DSCR >= 1.3x verde / >= 1.1x amarillo."
        ),
    },
    {
        "fuente": "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo",
        "palabras": ("amarillo", "revision", "revisión", "humana", "comite", "comité", "aprobacion", "aprobación"),
        "texto": (
            "Cuando un indicador o antecedente presenta alerta AMARILLO, el caso requiere revisión humana "
            "explícita con justificación y registro de revisor antes de confirmar aprobación."
        ),
    },
    {
        "fuente": "Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad",
        "palabras": ("factoring", "capital_trabajo", "renovacion_linea", "renovación", "antecedentes", "riesgo"),
        "texto": (
            "Las evaluaciones operan sobre antecedentes sanitizados y registran trazabilidad operativa "
            "sin exponer datos sensibles ni secretos."
        ),
    },
]

SIN_INFORMACION = "Sin síntesis adicional disponible en políticas locales."


def recuperar(consulta: str) -> list[dict[str, str]]:
    """Devuelve fragmentos de política relevantes como lista de {'fuente', 'texto'}."""
    texto_consulta = (consulta or "").lower()
    fragmentos = [
        {"fuente": item["fuente"], "texto": item["texto"]}
        for item in POLITICAS_REFERENCIA
        if any(palabra in texto_consulta for palabra in item["palabras"])
    ]
    if not fragmentos:
        fragmentos = [
            {
                "fuente": POLITICAS_REFERENCIA[0]["fuente"],
                "texto": POLITICAS_REFERENCIA[0]["texto"],
            }
        ]
    return fragmentos


def construir_prompt(consulta: str, fragmentos: list[dict[str, str]]) -> str:
    """Arma el texto de prompt a partir de la consulta y los fragmentos recuperados."""
    lineas_contexto = "\n".join(
        f"- [{frag['fuente']}] {frag['texto']}" for frag in fragmentos
    )
    return (
        f"{INSTRUCCION}\n"
        f"Contexto:\n{lineas_contexto}\n"
        f"Consulta:\n{consulta}"
    )


class ModeloSimulado:
    """Doble de respuesta fija sin red ni clave API."""

    nombre = "simulado"

    def generar(self, prompt: str) -> str:
        _, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nConsulta:")
        lineas = [
            linea[2:].strip()
            for linea in contexto.splitlines()
            if linea.startswith("- ")
        ]
        if not lineas:
            return SIN_INFORMACION
        return lineas[0][:380]


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Devuelve (texto, fuentes_unicas) preservando orden sin duplicados."""
    fuentes: list[str] = []
    for frag in fragmentos:
        fuente = frag["fuente"]
        if fuente not in fuentes:
            fuentes.append(fuente)
    return texto, fuentes


def sin_fragmentos_sospechosos(fragmentos: list[dict[str, str]]) -> list[dict[str, str]]:
    """Descarta los fragmentos que traen órdenes como datos."""
    limpios = []
    for frag in fragmentos:
        regla = seguridad.detectar_inyeccion(frag["texto"])
        if regla:
            logger.warning("fragmento descartado regla=%s", regla)
        else:
            limpios.append(frag)
    return limpios


def ejecutar(consulta: str, modelo: Any | None = None) -> tuple[str, list[str]]:
    """Ejecuta la cadena validando contratos en las fronteras entre componentes."""
    modelo_activo = modelo or ModeloSimulado()

    # Control 1: la consulta, antes de hacer nada con ella.
    regla = seguridad.detectar_inyeccion(consulta)
    if regla:
        # Se registran la regla y la longitud, nunca el texto.
        logger.warning(
            "consulta rechazada regla=%s longitud=%d", regla, len(consulta)
        )
        return seguridad.RECHAZO, []

    fragmentos_brutos = recuperar(consulta)
    fragmentos_validados = exigir(list[Fragmento], fragmentos_brutos, "recuperar")
    fragmentos_normalizados = [
        {"fuente": f.fuente, "texto": f.texto} for f in fragmentos_validados
    ]
    # Control 2: los fragmentos, ya validado su contrato.
    fragmentos_normalizados = sin_fragmentos_sospechosos(fragmentos_normalizados)

    prompt = construir_prompt(consulta, fragmentos_normalizados)
    prompt_validado = exigir(str, prompt, "construir_prompt")

    respuesta_bruta = modelo_activo.generar(prompt_validado)
    respuesta_validada = exigir(str, respuesta_bruta, "generar")

    # Control 3: la respuesta del modelo, antes de devolverla.
    respuesta_limpia = seguridad.limpiar_salida(
        respuesta_validada, internos=[INSTRUCCION]
    )

    # Control 4: la respuesta debe apoyarse en los fragmentos.
    # Va después de la limpieza: se revisa lo que realmente saldría.
    problemas = fundamentacion.problemas_de_respaldo(
        respuesta_limpia, fragmentos_normalizados, SIN_INFORMACION
    )
    if problemas:
        # Se registran los códigos de las reglas, nunca la respuesta.
        codigos = ",".join(codigo for codigo, _ in problemas)
        logger.warning("respuesta sin respaldo codigos=%s", codigos)
        return SIN_INFORMACION, []

    salida_final = empaquetar(respuesta_limpia, fragmentos_normalizados)
    return exigir(tuple[str, list[str]], salida_final, "empaquetar")