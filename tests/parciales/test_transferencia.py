"""Pruebas de las funciones; usan datos propios, no los de la sesion real."""

import registrar_transferencia as reg
import transferencia as t
import verificar_transferencia as v

PASADA = {
    "numero": 1,
    "minutos": 30,
    "preguntas_al_autor": 0,
    "llego_a_respuesta": True,
}
PRODUCTO = {
    "id": "T-05",
    "pasada": 1,
    "momento": "hacer preguntas",
    "que_paso": "dato de prueba",
    "pregunto": False,
    "causa": "producto",
    "arreglo": "dato de prueba",
    "ref": "LIM-01",
    "estado": "declarada",
}


def test_la_meta_exige_tiempo_y_cero_preguntas():
    assert reg.cumple(PASADA)
    assert not reg.cumple({**PASADA, "minutos": 31})
    assert not reg.cumple({**PASADA, "preguntas_al_autor": 1})
    assert not reg.cumple({**PASADA, "llego_a_respuesta": False})


def test_las_preguntas_de_cada_pasada_coinciden(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [PASADA])
    monkeypatch.setattr(t, "OBSERVACIONES", [PRODUCTO])
    ok, _ = v.preguntas_coherentes()
    assert ok


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    monkeypatch.setattr(t, "PASADAS", [{**PASADA, "preguntas_al_autor": 5}])
    monkeypatch.setattr(t, "OBSERVACIONES", [PRODUCTO])
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [{**PRODUCTO, "ref": "pendiente"}])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert "T-05" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    monkeypatch.setattr(t, "OBSERVACIONES", [PRODUCTO])
    antes = reg.huella()
    monkeypatch.setattr(t, "OBSERVACIONES", [{**PRODUCTO, "que_paso": "otra cosa"}])
    assert reg.huella() != antes
