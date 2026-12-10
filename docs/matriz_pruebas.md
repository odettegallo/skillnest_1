# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 5807b55e0966
Escenarios: 6 de 6 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | empresa con espacios sobrantes y alerta amarilla | `POST /evaluaciones {"solicitud_id": "SOL-2026-P01", "empr...` | 200; contiene 'para LOGISTICA DEL PACIFICO SPA, operación'; contiene '"semaforo":"AMARILLO"'; contiene '"estado":"revision_humana_pendiente"' | RF-01, RF-02, RF-05, CA-01, CA-05 | PASA |  |
| MP-02 | invalido | solicitud sin el campo empresa | `POST /evaluaciones {"solicitud_id": "SOL-2026-001", "tipo...` | 422; contiene 'entrada_invalidada'; contiene '"campo":"empresa"' | RF-01 | PASA |  |
| MP-03 | borde | los cuatro ratios justo en el umbral verde | `POST /evaluaciones {"solicitud_id": "SOL-2026-P03", "empr...` | 200; contiene 'APROBACION_SUGERIDA'; contiene '"requiere_revision_humana":false' | RF-02, RF-05, CA-02 | PASA |  |
| MP-04 | valido | memo con cuatro secciones y política citada | `POST /evaluaciones {"solicitud_id": "SOL-2026-P04", "empr...` | 200; contiene 'Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos'; contiene '"identificacion":'; contiene '"resumen_financiero":'; contiene '"foda_cualitativo":'; contiene '"recomendacion":' | RF-03, RF-04, CA-03, CA-04 | PASA |  |
| MP-05 | invalido | empresa hecha solo de espacios | `POST /evaluaciones {"solicitud_id": "SOL-2026-P05", "empr...` | 422; contiene 'entrada_invalidada'; contiene 'at least 2 characters' | RF-01 | PASA |  |
| MP-06 | valido | revisor humano aprueba la evaluación pendiente | `POST /evaluaciones/SOL-2026-P01/revision {"decision": "ap...` | 200; contiene '"estado":"aprobado"'; contiene 'APROBADO_CON_REVISION_HUMANA' | RF-05, CA-05 | PASA |  |
