from servicio import cadena


def test_empaquetar_devuelve_tupla_y_deduplica_fuentes():
    fragmentos = [
        {"fuente": "Politica_A", "texto": "Regla 1"},
        {"fuente": "Politica_A", "texto": "Regla 2"},
        {"fuente": "Politica_B", "texto": "Regla 3"},
    ]
    texto, fuentes = cadena.empaquetar("Dictamen de prueba", fragmentos)
    assert texto == "Dictamen de prueba"
    assert fuentes == ["Politica_A", "Politica_B"]


def test_empaquetar_con_lista_vacia_entrega_fuentes_vacias():
    texto, fuentes = cadena.empaquetar("Sin fragmentos", [])
    assert texto == "Sin fragmentos"
    assert fuentes == []


def test_contrato_empaquetar_devuelve_tupla_texto_y_lista_fuentes():
    for fragmentos in ([], [{"fuente": "f1", "texto": "t1"}, {"fuente": "f1", "texto": "t2"}]):
        salida = cadena.empaquetar("Respuesta", fragmentos)
        assert isinstance(salida, tuple) and len(salida) == 2
        texto, fuentes = salida
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert len(fuentes) == len(set(fuentes))