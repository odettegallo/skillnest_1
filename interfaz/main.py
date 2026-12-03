import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz de CredIA")

PAGINA = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>CredIA - Interfaz</title>
</head>
<body>
  <h1>CredIA - Evaluacion Crediticia</h1>

  <label for="solicitud_id">ID Solicitud:</label>
  <input id="solicitud_id" size="25" value="SOL-2026-001">

  <label for="empresa">Empresa:</label>
  <input id="empresa" size="35" value="Logística del Pacífico SpA"><br><br>

  <label for="tipo_operacion">Tipo operacion:</label>
  <select id="tipo_operacion">
    <option value="capital_trabajo" selected>capital_trabajo</option>
    <option value="renovacion_linea">renovacion_linea</option>
    <option value="factoring">factoring</option>
  </select>

  <label for="monto_solicitado">Monto solicitado:</label>
  <input id="monto_solicitado" type="number" step="any" value="85000000"><br><br>

  <label for="antecedentes">Antecedentes:</label>
  <input id="antecedentes" size="65" value="Renovación de capital de trabajo sin morosidad reportada en antecedentes simulados."><br><br>

  <h3>Datos financieros</h3>
  <label for="activo_corriente">Activo corriente:</label>
  <input id="activo_corriente" type="number" step="any" value="120000000">

  <label for="pasivo_corriente">Pasivo corriente:</label>
  <input id="pasivo_corriente" type="number" step="any" value="80000000"><br><br>

  <label for="pasivo_total">Pasivo total:</label>
  <input id="pasivo_total" type="number" step="any" value="250000000">

  <label for="patrimonio">Patrimonio:</label>
  <input id="patrimonio" type="number" step="any" value="150000000"><br><br>

  <label for="deuda_financiera">Deuda financiera:</label>
  <input id="deuda_financiera" type="number" step="any" value="140000000">

  <label for="ebitda">EBITDA:</label>
  <input id="ebitda" type="number" step="any" value="70000000"><br><br>

  <label for="flujo_caja_disponible">Flujo caja disponible:</label>
  <input id="flujo_caja_disponible" type="number" step="any" value="65000000">

  <label for="servicio_deuda">Servicio deuda:</label>
  <input id="servicio_deuda" type="number" step="any" value="45000000"><br><br>

  <button onclick="evaluar()">Evaluar</button>
  <pre id="r"></pre>
  <script>
    async function evaluar() {
      const payload = {
        solicitud_id: document.getElementById("solicitud_id").value,
        empresa: document.getElementById("empresa").value,
        tipo_operacion: document.getElementById("tipo_operacion").value,
        monto_solicitado: Number(document.getElementById("monto_solicitado").value),
        antecedentes: document.getElementById("antecedentes").value,
        finanzas: {
          activo_corriente: Number(document.getElementById("activo_corriente").value),
          pasivo_corriente: Number(document.getElementById("pasivo_corriente").value),
          pasivo_total: Number(document.getElementById("pasivo_total").value),
          patrimonio: Number(document.getElementById("patrimonio").value),
          deuda_financiera: Number(document.getElementById("deuda_financiera").value),
          ebitda: Number(document.getElementById("ebitda").value),
          flujo_caja_disponible: Number(document.getElementById("flujo_caja_disponible").value),
          servicio_deuda: Number(document.getElementById("servicio_deuda").value)
        }
      };
      const r = await fetch("/evaluar", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
      });
      document.getElementById("r").textContent = JSON.stringify(await r.json(), null, 2);
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.post("/evaluar")
def evaluar(cuerpo: dict):
    datos = json.dumps(cuerpo).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL.rstrip("/") + "/evaluaciones",
        data=datos,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        cuerpo_error = e.read().decode("utf-8", errors="replace")
        try:
            contenido = json.loads(cuerpo_error)
        except json.JSONDecodeError:
            contenido = {"detalle": cuerpo_error}
        return JSONResponse(contenido, status_code=e.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )