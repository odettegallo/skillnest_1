from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "Sin síntesis adicional disponible en políticas locales."
LIQUIDEZ = [
    {
        "fuente": "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
        "texto": "Liquidez corriente >= 1.2 verde / >= 1.0 amarillo.",
    }
]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("La liquidez verde parte en 1.2.", LIQUIDEZ) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("La liquidez verde parte en 1.5.", LIQUIDEZ) == [
        "cifra_inventada"
    ]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "La liquidez verde parte en 1.2 segun comite.pdf."
    assert codigos(respuesta, LIQUIDEZ) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "La liquidez verde parte en 1.2 segun comite_2024.pdf."
    assert codigos(respuesta, LIQUIDEZ) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Si, se aprueba.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Si, 45 dias.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("La liquidez verde parte en dos.", LIQUIDEZ) == []


def test_un_decimal_se_compara_completo():
    assert codigos("La liquidez verde parte en 2.1.", LIQUIDEZ) == [
        "cifra_inventada"
    ]


def test_citar_el_archivo_sin_la_seccion_es_correcto():
    respuesta = "Segun Politica_Riesgo_CredIA_v1.md, parte en 1.2."
    assert codigos(respuesta, LIQUIDEZ) == []
