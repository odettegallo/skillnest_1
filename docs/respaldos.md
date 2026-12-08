# Respaldos y piezas incompletas en CredIA

## Qué está incompleto hoy

* **Modelo real de Gemini (`servicio/respaldo.py` — `ModeloReal`)**: la clase expone el contrato esperado (`nombre = "real"`, `motivo_no_disponible()` y `generar(prompt)`), pero aún no está integrada ni conectada a un cliente productivo (`CLIENTE_INTEGRADO = False`), además de requerir `GEMINI_API_KEY` configurada.
* **Recuperación RAG y síntesis LLM en producción (`servicio/logica.py`)**: la integración con `Chroma` y `ChatGoogleGenerativeAI` depende de contar con `GEMINI_API_KEY` y con el directorio de vectorstore (`RUTA_VECTORSTORE`) disponible; mientras tanto, el flujo opera con `ModeloSimulado` o `ModeloRespaldo` y reglas deterministas.

## Cómo se controla (`MODELO` y `PERMITIR_RESPALDO`)

* **`MODELO`** (`simulado` por omisión; admite `real`): define qué modelo se solicita en `servicio/config.py` y `servicio/respaldo.py`. Si no se pide `real`, `elegir_modelo()` devuelve `ModeloSimulado()` (`nombre = "simulado"`).
* **`PERMITIR_RESPALDO`** (`0` por omisión; `1` para habilitar): define si `ModeloRespaldo` (que hereda de `ModeloSimulado` y reporta `nombre = "respaldo"`) puede reemplazar a `ModeloReal` cuando este no está disponible.
* **Comportamiento al pedir `MODELO=real` cuando `ModeloReal` no está listo**:
  * Con `PERMITIR_RESPALDO=0` (o sin definir): `elegir_modelo()` lanza `ModeloNoDisponible` con el motivo concreto (por ejemplo, falta de `GEMINI_API_KEY` o cliente aún no integrado).
  * Con `PERMITIR_RESPALDO=1`: `elegir_modelo()` devuelve `ModeloRespaldo()` para continuar la operación controlada sin ocultar el estado real.

## Cómo se ve en `/salud`, en los errores y en el registro

* **`GET /salud` (`servicio/main.py`)**:
  * Cuando hay un modelo activo (`simulado`, `respaldo` o `real`), responde HTTP `200` incluyendo `"estado": "ok"` y `"modelo_activo"` con el nombre del modelo que atiende.
  * Cuando se pide `MODELO=real` sin disponibilidad y `PERMITIR_RESPALDO` no habilita el respaldo, responde HTTP `503` con `"estado": "error"`, `"modelo_activo": "ninguno"` y `"motivo"`.
* **Errores en endpoints (`servicio/errores.py`)**: las excepciones `ModeloNoDisponible` se capturan y devuelven HTTP `503` con `"codigo": "modelo_no_disponible"` y un mensaje descriptivo sin exponer secretos.
* **Registro de ejecución (`registrar_ejecucion.py` -> `docs/registro_ejecucion.md`)**: consulta `/salud` para leer `modelo_activo` y completa automáticamente la fila `Modelo` en la tabla de componentes con su detalle correspondiente (`simulado`, `respaldo`, `real` o `ninguno`), sin declararlo a mano en `COMPONENTES`.

## Qué falta para pasar a `real`

1. Integrar y probar el cliente real de Gemini en `ModeloReal` (`servicio/respaldo.py`), verificando el cumplimiento del contrato (`generar(prompt)` y manejo de contexto vacío).
2. Configurar `GEMINI_API_KEY` en el entorno / `.env` y verificar que el vectorstore (`RUTA_VECTORSTORE`) esté generado y accesible si se usa recuperación RAG.
3. Cambiar `CLIENTE_INTEGRADO = True` en `servicio/respaldo.py` tras validar las pruebas correspondientes.
4. Ejecutar con `MODELO=real` (y `PERMITIR_RESPALDO=0` una vez validado el camino principal) y comprobar en `GET /salud` y en `docs/registro_ejecucion.md` que `modelo_activo` sea `real`.