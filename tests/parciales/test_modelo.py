from servicio import cadena


class _ModeloDobleFijo:
    def __init__(self, respuesta: str):
        self.respuesta = respuesta
        self.prompts_recibidos: list[str] = []

    def generar(self, prompt: str) -> str:
        self.prompts_recibidos.append(prompt)
        return self.respuesta


def test_modelo_simulado_devuelve_texto_sin_red():
    modelo = cadena.ModeloSimulado()
    prompt = (
        "Evalúa el caso usando únicamente las políticas del contexto.\n"
        "Contexto:\n- [Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos] Liquidez corriente >= 1.2 verde.\n"
        "Consulta:\nRevisar liquidez"
    )
    salida = modelo.generar(prompt)
    assert isinstance(salida, str)
    assert "Liquidez corriente >= 1.2 verde." in salida


def test_doble_fijo_registra_prompt_y_responde():
    doble = _ModeloDobleFijo("Síntesis controlada de prueba.")
    prompt = "Prompt de prueba"
    salida = doble.generar(prompt)
    assert salida == "Síntesis controlada de prueba."
    assert doble.prompts_recibidos == [prompt]


def test_contrato_modelo_simulado_siempre_retorna_string():
    modelo = cadena.ModeloSimulado()
    for prompt in ("", "Contexto:\nConsulta:\nCaso 1"):
        salida = modelo.generar(prompt)
        assert isinstance(salida, str) and len(salida) > 0