import generar_api_md as g


def test_curl_de_un_get():
    ej = {"metodo": "GET", "ruta": "/salud"}
    assert g.curl(ej) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    ej = {"metodo": "POST", "ruta": "/evaluaciones", "json": {"a": "é"}}
    orden = g.curl(ej)
    assert "Content-Type: application/json" in orden
    assert "'{\"a\": \"é\"}'" in orden


def test_regla_resume_longitud_formato_y_minimos():
    assert g.regla({"minLength": 3, "maxLength": 40}) == "3 a 40 caracteres"
    assert "SOL" in g.regla({"pattern": "^SOL-\\d{4}$"})
    assert g.regla({"exclusiveMinimum": 0}) == "mayor que 0"
    assert g.regla({}) == "sin restriccion"


def test_la_revision_se_documenta_bajo_su_plantilla():
    ruta = "/evaluaciones/SOL-2026-002/revision"
    assert g.ruta_de(ruta) == "/evaluaciones/{solicitud_id}/revision"
    assert g.ruta_de("/salud") == "/salud"


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "SALIDA", tmp_path / "api.md")
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:1])
    faltan = g.sin_ejemplos(g.app.openapi())
    assert "POST /evaluaciones" in faltan
