# Diagnósticos de integración — CredIA

## Fallo 1: Desacuerdo de claves en fragmentos recuperados entre productor y consumidor

- **Síntoma:** La evaluación falla con error interno (`500`) al armar el contexto del caso o el consumidor no encuentra el campo esperado en los fragmentos.
- **Dónde se rompió:** En la frontera entre `recuperar` y `construir_prompt` (`servicio/cadena.py`) cuando un fragmento omite `texto` o renombra campos.
- **Causa:** Cambio o desajuste de esquema en los fragmentos de política (`fuente` y `texto`) sin validar el contrato en la frontera.
- **Arreglo:** Mantener `recuperar` devolviendo diccionarios con `fuente` y `texto` (sin campos extra ni renombres no acordados) y validar con `exigir(list[Fragmento], ..., "recuperar")`.
- **Qué lo evita:** Guardia de contrato `exigir()` en `servicio/cadena.py`, registro del detalle de `ContratoIncumplido` en `servicio/errores.py` y pruebas en `tests/parciales/test_contratos.py`.