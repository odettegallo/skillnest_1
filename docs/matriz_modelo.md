# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 039150eb0f7a
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | evaluación financiera válida con respuesta 200 | `POST /evaluaciones {"solicitud_id": "SOL-2026-M01", "empr...` | 200; contiene 'SOL-2026-M01'; contiene 'AMARILLO' | RF-01, RF-02, CA-01 | PASA |  |
| MP-02 | valido | consulta de estado de salud del servicio | `GET /salud` | 200; contiene '"estado":"ok"' | RF-01, CA-04 | PASA |  |
| MP-03 | valido | solicitud con indicadores críticos en rojo | `POST /evaluaciones {"solicitud_id": "SOL-2026-M02", "empr...` | 200; contiene 'SOL-2026-M02'; contiene 'ROJO' | RF-02, CA-02 | PASA |  |
| MP-04 | invalido | cuerpo vacío o sin campos obligatorios | `POST /evaluaciones {}` | 422; contiene 'entrada_invalidada' | RF-01 | PASA |  |
| MP-05 | invalido | revisión sobre solicitud inexistente | `POST /evaluaciones/SOL-2026-999/revision {"decision": "ap...` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-06 | borde | antecedentes en el límite exacto de 1000 caracteres | `POST /evaluaciones {"solicitud_id": "SOL-2026-M03", "empr...` | 200; contiene 'SOL-2026-M03' | RF-01 | PASA |  |
| MP-07 | borde | antecedentes excediendo el límite con 1001 caracteres | `POST /evaluaciones {"solicitud_id": "SOL-2026-M04", "empr...` | 422; contiene 'at most 1000 characters' | RF-01 | PASA |  |
| MP-08 | borde | tilde descompuesta en antecedentes | `POST /evaluaciones {"solicitud_id": "SOL-2026-M05", "empr...` | 200; contiene 'SOL-2026-M05' | RF-02, CA-02 | PASA |  |
| MP-09 | borde | interpretación semántica ambigua declarada como limitación | `POST /evaluaciones {"solicitud_id": "SOL-2026-M06", "empr...` | 200; contiene 'sin_ambiguedad_no_soportada' | RF-02, CA-03 | FALLA | limitacion: declarada: no se modifica la lógica en esta iteración |
