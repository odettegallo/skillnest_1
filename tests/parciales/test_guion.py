import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
PRUEBAS_EN_GUION = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.diapositivas,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura (2 min)",
        "Otra frase de relleno. " * 25 + "\n\n## 2. Arquitectura (2 min)",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_ped_1001_no_se_confunde_con_un_identificador():
    assert m.citados("El pedido PED-1001 no se lee como decisión.") == set()


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: PRUEBAS_EN_GUION + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {PRUEBAS_EN_GUION} pruebas y hay {PRUEBAS_EN_GUION + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: PRUEBAS_EN_GUION)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_riesgos_mayores_falla_si_falta_uno_de_mayor_residual(monkeypatch):
    riesgos_prueba = [
        {"id": "R-01", "residual": {"probabilidad": 3, "impacto": 4}},  # 12
        {"id": "R-06", "residual": {"probabilidad": 3, "impacto": 4}},  # 12
    ]
    monkeypatch.setattr(m.riesgos, "RIESGOS", riesgos_prueba)
    sin_r06 = TEXTO.replace("R-06", "R-09")
    ok, evidencia = m.riesgos_mayores(sin_r06)
    assert not ok
    assert "R-06" in evidencia


def test_pendientes_y_secretos_detecta_marcas_pendiente():
    ok, _ = m.pendientes_y_secretos("Falta [COMPLETAR] en el guion.")
    assert not ok


def test_diapositivas_rechaza_mas_de_ocho_filas():
    extra = "\n".join(f"| {i} | Demo | Fila {i} |" for i in range(1, 10))
    ok, _ = m.diapositivas(f"## Diapositivas\n{extra}\n")
    assert not ok