# Registro de pruebas de la API
Fecha: 2026-12-01
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 14 de 14 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | evaluacion valida con alerta AMARILLO en revision humana | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "empres... | 200 | 200 | PASA |
| V-02 | evaluacion valida con alerta ROJO sin revision humana pendiente | POST /evaluaciones {"solicitud_id": "SOL-2026-002", "empres... | 200 | 200 | PASA |
| V-03 | revision humana aprobando una evaluacion existente | POST /evaluaciones/SOL-2026-001/revision {"decision": "aprobar", "justificacion":... | 200 | 200 | PASA |
| V-04 | comprobacion de salud del servicio | GET /salud | 200 | 200 | PASA |
| I-01 | falta el campo empresa | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "tipo_o... | 422 | 422 | PASA |
| I-02 | empresa vacia | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "empres... | 422 | 422 | PASA |
| I-03 | empresa solo con espacios | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "empres... | 422 | 422 | PASA |
| I-04 | antecedentes demasiado largos (1100 caracteres) | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "empres... | 422 | 422 | PASA |
| I-05 | monto_solicitado con tipo incorrecto | POST /evaluaciones {"solicitud_id": "SOL-2026-001", "empres... | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /evaluaciones {"solicitud_id":  | 422 | 422 | PASA |
| I-07 | identificador de solicitud mal formado en ruta | POST /evaluaciones/ID_MALO/revision {"decision": "aprobar", "justificacion":... | 422 | 422 | PASA |
| I-08 | solicitud bien formada pero inexistente | POST /evaluaciones/SOL-2026-999/revision {"decision": "aprobar", "justificacion":... | 404 | 404 | PASA |
| I-09 | metodo no permitido en /evaluaciones | GET /evaluaciones | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
