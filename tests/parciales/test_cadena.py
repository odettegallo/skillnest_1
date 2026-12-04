from servicio import cadena


class _ModeloEspia:
    def __init__(self, respuesta: str):
        self.respuesta = respuesta
        self.prompts: list[str] = []

    def generar(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.respuesta


def test_cadena_completa_con_modelo_simulado():
    texto, fuentes = cadena.ejecutar("Evaluar liquidez corriente y endeudamiento")
    assert isinstance(texto, str) and len(texto.strip()) > 0
    assert isinstance(fuentes, list) and len(fuentes) >= 1


def test_cadena_pasa_contexto_recuperado_al_modelo_inyectado():
    espia = _ModeloEspia("Evaluación con modelo espía.")
    texto, fuentes = cadena.ejecutar(
        "Caso con alerta amarillo y revisión humana",
        modelo=espia,
    )
    assert texto == "Evaluación con modelo espía."
    assert len(espia.prompts) == 1
    assert "Revision-Humana-Amarillo" in espia.prompts[0]
    assert "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo" in fuentes