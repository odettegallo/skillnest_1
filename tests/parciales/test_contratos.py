import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


class _ModeloDevuelveObjeto:
    def generar(self, prompt: str):
        return {"dictamen": "no es un string"}


def test_un_fragmento_correcto_cumple_el_contrato():
    fragmentos = [{"fuente": "Politica_Riesgo_CredIA_v1.md", "texto": "Regla válida."}]
    exigir(list[Fragmento], fragmentos, "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [{"fuente": "Politica_Riesgo_CredIA_v1.md", "contenido": "Regla válida."}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [{"fuente": "Politica_Riesgo_CredIA_v1.md", "contenido": "DATO_SENSIBLE_PRUEBA"}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "DATO_SENSIBLE_PRUEBA" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda consulta: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("Evaluar liquidez")
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = _ModeloDevuelveObjeto()
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("Evaluar liquidez", modelo=modelo)
    assert "generar" in str(error.value)