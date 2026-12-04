# Plan de pruebas parciales — CredIA

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
| --- | --- | --- | --- | --- | --- | --- |
| recuperar | consulta (texto) | lista de {fuente, texto} | ninguno | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | si |
| construir_prompt | consulta y fragmentos | texto del prompt | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | si |
| generar (modelo) | texto del prompt | texto de la respuesta | modelo simulado / doble fijo | tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | si |
| empaquetar | texto y fragmentos | tupla (texto, fuentes sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | si |
| configuracion | variables de entorno | entorno, estado y clave | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir clave sin ella ya no falla | si |
| estado de evaluaciones | solicitud_id (texto) | ResultadoEvaluacion o None | diccionario de pruebas en memoria | tests/parciales/test_evaluaciones.py | un id inexistente devuelve un estado ficticio | si |