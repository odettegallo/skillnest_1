from servicio import cadena


def test_recuperar_devuelve_fragmentos_con_fuente_y_texto():
    fragmentos = cadena.recuperar("liquidez corriente y endeudamiento")
    assert len(fragmentos) >= 1
    for frag in fragmentos:
        assert "fuente" in frag and isinstance(frag["fuente"], str) and frag["fuente"]
        assert "texto" in frag and isinstance(frag["texto"], str) and frag["texto"]


def test_recuperar_prioriza_politica_de_revision_humana_amarillo():
    fragmentos = cadena.recuperar("solicitud con alerta amarillo y revision humana")
    fuentes = [f["fuente"] for f in fragmentos]
    assert "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo" in fuentes


def test_recuperar_entrega_respaldo_ante_consulta_sin_palabras_clave():
    fragmentos = cadena.recuperar("xyz_sin_coincidencia_especifica")
    assert len(fragmentos) == 1
    assert fragmentos[0]["fuente"] == "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos"


def test_contrato_fragmentos_tienen_fuente_y_texto_como_texto():
    for consulta in ("liquidez", "alerta amarillo", "consulta_sin_match"):
        fragmentos = cadena.recuperar(consulta)
        assert isinstance(fragmentos, list) and len(fragmentos) >= 1
        for frag in fragmentos:
            assert set(frag.keys()) == {"fuente", "texto"}
            assert isinstance(frag["fuente"], str) and len(frag["fuente"]) > 0
            assert isinstance(frag["texto"], str) and len(frag["texto"]) > 0