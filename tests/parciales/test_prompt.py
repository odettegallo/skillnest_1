from servicio import cadena


def test_construir_prompt_incluye_consulta_y_fuentes():
    fragmentos = [
        {
            "fuente": "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
            "texto": "Liquidez corriente >= 1.2 en VERDE.",
        }
    ]
    prompt = cadena.construir_prompt("Evaluar liquidez de la empresa", fragmentos)
    assert "Evaluar liquidez de la empresa" in prompt
    assert "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos" in prompt
    assert "Liquidez corriente >= 1.2 en VERDE." in prompt


def test_construir_prompt_mantiene_formato_de_contexto():
    fragmentos = [
        {"fuente": "fuente_a", "texto": "Regla A"},
        {"fuente": "fuente_b", "texto": "Regla B"},
    ]
    prompt = cadena.construir_prompt("Consulta de prueba", fragmentos)
    assert "Contexto:\n" in prompt
    assert "\nConsulta:\nConsulta de prueba" in prompt


def test_contrato_construir_prompt_devuelve_string_no_vacio():
    for fragmentos in (
        [],
        [{"fuente": "f1", "texto": "t1"}],
        [{"fuente": "f1", "texto": "t1"}, {"fuente": "f2", "texto": "t2"}],
    ):
        prompt = cadena.construir_prompt("Consulta", fragmentos)
        assert isinstance(prompt, str) and len(prompt.strip()) > 0