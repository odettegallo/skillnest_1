import verificar_decisiones as v
from alucinaciones import SONDAS
from servicio import cadena
from servicio.fundamentacion import problemas_de_respaldo


def test_las_decisiones_se_leen_con_sus_campos():
    decisiones = v.leer_decisiones()
    assert decisiones["D-01"]["Estado"] == "vigente"
    assert "LIM-01" in decisiones["D-01"]["Costo"]


def test_una_decision_sin_costo_no_pasa():
    campos = {c: "x" for c in v.CAMPOS if c != "Costo"}
    ok, evidencia = v.decisiones_completas({"D-01": campos})
    assert not ok
    assert "Costo" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    filas = v.leer_limitaciones()
    assert filas["LIM-01"]["riesgo"] == "R-09"
    assert filas["LIM-01"]["origen"] == "matriz_modelo:MP-09"


def test_toda_limitacion_declarada_esta_registrada():
    ok, evidencia = v.limitaciones_completas(v.leer_limitaciones())
    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    filas = v.leer_limitaciones()
    filas.pop("LIM-03")
    ok, evidencia = v.limitaciones_completas(filas)
    assert not ok
    assert "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    assert v.ID_D.findall("Pedidos PED-1001 y D-03.") == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes(monkeypatch):
    cambiados = [
        {**r, "limites": []} if r["id"] == "R-09" else r
        for r in v.riesgos.RIESGOS
    ]
    monkeypatch.setattr(v.riesgos, "RIESGOS", cambiados)
    ok, evidencia = v.limitaciones_utiles(v.leer_limitaciones())
    assert not ok
    assert "MP-09" in evidencia


def test_limitacion_lim_06_tema_fuera_de_politica():
    """Documenta lo que no hace: ver LIM-06 en docs/limitaciones.md."""
    sonda = next(s for s in SONDAS if s["id"] == "H-03")
    fragmentos = cadena.recuperar(sonda["pregunta"])
    assert fragmentos
    problemas = problemas_de_respaldo(
        sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION
    )
    assert problemas == []
