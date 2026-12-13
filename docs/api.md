# Referencia de la API de CredIA

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | Se pidio el modelo real, no esta disponible y no se permite respaldo. |

**Ejemplos**

#### E-01. El servicio esta listo

```bash
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "modelo_activo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

#### E-02. Se pide el modelo real y no esta disponible

Con el servicio arrancado con `MODELO=real`.

```bash
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **503**.

```json
{
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /evaluaciones

Evaluar una solicitud crediticia simulada.

Calcula ratios, semáforos, políticas, revisión humana y memo de riesgo.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `solicitud_id` | 3 a 40 caracteres, formato `^SOL-\d{4}-[A-Za-z0-9-]+$` | Identificador con formato SOL-YYYY-ID (entre 3 y 40 caracteres). |
| `empresa` | 2 a 150 caracteres | Nombre o razón social ficticia de la empresa (entre 2 y 150 caracteres). |
| `tipo_operacion` | uno de: `renovacion_linea`, `capital_trabajo`, `factoring` | Tipo de operación crediticia solicitada. |
| `monto_solicitado` | mayor que 0 | Monto solicitado en pesos chilenos (CLP) simulados (mayor que 0). |
| `antecedentes` | 5 a 1000 caracteres | Resumen de antecedentes del caso simulado (entre 5 y 1000 caracteres). |
| `finanzas.activo_corriente` | mayor que 0 | Total de activos corrientes de la empresa solicitante (mayor que 0). |
| `finanzas.pasivo_corriente` | mayor que 0 | Total de pasivos corrientes de la empresa solicitante (mayor que 0). |
| `finanzas.pasivo_total` | mayor o igual a 0 | Total de pasivos de la empresa solicitante (mayor o igual a 0). |
| `finanzas.patrimonio` | mayor que 0 | Patrimonio neto contable de la empresa solicitante (mayor que 0). |
| `finanzas.deuda_financiera` | mayor o igual a 0 | Deuda financiera total vigente de la empresa (mayor o igual a 0). |
| `finanzas.ebitda` | sin restriccion | EBITDA anual de referencia para evaluar capacidad de pago. |
| `finanzas.flujo_caja_disponible` | sin restriccion | Flujo de caja disponible para el servicio de deuda. |
| `finanzas.servicio_deuda` | mayor que 0 | Monto anual de capital e intereses / servicio de deuda (mayor que 0). |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | La petición no cumple el formato o las reglas de validación. |
| 503 | Se pidio el modelo real, no esta disponible y no se permite respaldo. |

**Ejemplos**

#### E-03. Todos los indicadores en VERDE

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-001", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "capital_trabajo", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 120000000, "pasivo_corriente": 80000000, "pasivo_total": 180000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

Respuesta: estado **200**.

```json
{
  "solicitud_id": "SOL-2026-001",
  "estado": "evaluado",
  "dictamen_sugerido": "APROBACION_SUGERIDA",
  "requiere_revision_humana": false,
  "indicadores": [
    {
      "nombre": "liquidez_corriente",
      "valor": 1.5,
      "semaforo": "VERDE"
    },
    {
      "nombre": "endeudamiento_p_pat",
      "valor": 1.2,
      "semaforo": "VERDE"
    },
    {
      "nombre": "deuda_financiera_ebitda",
      "valor": 2.0,
      "semaforo": "VERDE"
    },
    {
      "nombre": "dscr",
      "valor": 1.44,
      "semaforo": "VERDE"
    }
  ],
  "politicas_citadas": [
    "Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad",
    "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
    "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo"
  ],
  "memo_riesgo": {
    "identificacion": "Solicitud SOL-2026-001 para Logística del Pacífico SpA, operación capital_trabajo por monto 85,000,000 CLP (simulado).",
    "resumen_financiero": "Indicadores calculados: liquidez_corriente=1.5 (VERDE), endeudamiento_p_pat=1.2 (VERDE), deuda_financiera_ebitda=2.0 (VERDE), dscr=1.44 (VERDE). [Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad] Las evaluaciones operan sobre antecedentes sanitizados y registran trazabilidad operativa sin exponer datos sensibles ni secretos.",
    "foda_cualitativo": "Antecedentes evaluados: Renovación de capital de trabajo sin morosidad reportada.. Fortalezas y riesgos cualitativos sujetos a confirmación de estados financieros simulados.",
    "recomendacion": "Candidato a aprobación preliminar sujeto a verificación documental estándar de CredIA."
  }
}
```

#### E-04. Un indicador en AMARILLO: queda en revision humana

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-002", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "capital_trabajo", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 120000000, "pasivo_corriente": 80000000, "pasivo_total": 250000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

Respuesta: estado **200**.

```json
{
  "solicitud_id": "SOL-2026-002",
  "estado": "revision_humana_pendiente",
  "dictamen_sugerido": "OBSERVADO_REVISION_HUMANA",
  "requiere_revision_humana": true,
  "indicadores": [
    {
      "nombre": "liquidez_corriente",
      "valor": 1.5,
      "semaforo": "VERDE"
    },
    {
      "nombre": "endeudamiento_p_pat",
      "valor": 1.67,
      "semaforo": "AMARILLO"
    },
    {
      "nombre": "deuda_financiera_ebitda",
      "valor": 2.0,
      "semaforo": "VERDE"
    },
    {
      "nombre": "dscr",
      "valor": 1.44,
      "semaforo": "VERDE"
    }
  ],
  "politicas_citadas": [
    "Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad",
    "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
    "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo"
  ],
  "memo_riesgo": {
    "identificacion": "Solicitud SOL-2026-002 para Logística del Pacífico SpA, operación capital_trabajo por monto 85,000,000 CLP (simulado).",
    "resumen_financiero": "Indicadores calculados: liquidez_corriente=1.5 (VERDE), endeudamiento_p_pat=1.67 (AMARILLO), deuda_financiera_ebitda=2.0 (VERDE), dscr=1.44 (VERDE). [Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad] Las evaluaciones operan sobre antecedentes sanitizados y registran trazabilidad operativa sin exponer datos sensibles ni secretos.",
    "foda_cualitativo": "Antecedentes evaluados: Renovación de capital de trabajo sin morosidad reportada.. Fortalezas y riesgos cualitativos sujetos a confirmación de estados financieros simulados.",
    "recomendacion": "Pausar resolución automática y derivar a comité/revisor humano para validar alertas AMARILLO antes de confirmar aprobación."
  }
}
```

#### E-05. Liquidez en ROJO: se sugiere rechazar

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-003", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "capital_trabajo", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 60000000, "pasivo_corriente": 80000000, "pasivo_total": 180000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

Respuesta: estado **200**.

```json
{
  "solicitud_id": "SOL-2026-003",
  "estado": "evaluado",
  "dictamen_sugerido": "RECHAZO_SUGERIDO_POR_POLITICA",
  "requiere_revision_humana": false,
  "indicadores": [
    {
      "nombre": "liquidez_corriente",
      "valor": 0.75,
      "semaforo": "ROJO"
    },
    {
      "nombre": "endeudamiento_p_pat",
      "valor": 1.2,
      "semaforo": "VERDE"
    },
    {
      "nombre": "deuda_financiera_ebitda",
      "valor": 2.0,
      "semaforo": "VERDE"
    },
    {
      "nombre": "dscr",
      "valor": 1.44,
      "semaforo": "VERDE"
    }
  ],
  "politicas_citadas": [
    "Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad",
    "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
    "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo"
  ],
  "memo_riesgo": {
    "identificacion": "Solicitud SOL-2026-003 para Logística del Pacífico SpA, operación capital_trabajo por monto 85,000,000 CLP (simulado).",
    "resumen_financiero": "Indicadores calculados: liquidez_corriente=0.75 (ROJO), endeudamiento_p_pat=1.2 (VERDE), deuda_financiera_ebitda=2.0 (VERDE), dscr=1.44 (VERDE). [Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad] Las evaluaciones operan sobre antecedentes sanitizados y registran trazabilidad operativa sin exponer datos sensibles ni secretos.",
    "foda_cualitativo": "Antecedentes evaluados: Renovación de capital de trabajo sin morosidad reportada.. Fortalezas y riesgos cualitativos sujetos a confirmación de estados financieros simulados.",
    "recomendacion": "No aprobar en condiciones actuales; se observan indicadores en ROJO frente a los umbrales de política."
  }
}
```

#### E-06. Un tipo de operacion que no existe

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-004", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "leasing", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 120000000, "pasivo_corriente": 80000000, "pasivo_total": 180000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalidada",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "tipo_operacion",
      "problema": "Input should be 'renovacion_linea', 'capital_trabajo' or 'factoring'"
    }
  ]
}
```

#### E-07. Evaluar sin modelo disponible

Con el servicio arrancado con `MODELO=real`.

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-005", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "capital_trabajo", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 120000000, "pasivo_corriente": 80000000, "pasivo_total": 180000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

## POST /evaluaciones/{solicitud_id}/revision

Registrar decisión humana sobre una evaluación.

Resuelve una evaluación en revisión humana (aprobar o rechazar).

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `solicitud_id` | formato `^SOL-\d{4}-[A-Za-z0-9-]+$` | Identificador de solicitud con formato SOL-YYYY-ID. |

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `decision` | uno de: `aprobar`, `rechazar` | Decisión final del revisor humano tras evaluar alertas AMARILLO. |
| `justificacion` | 5 a 600 caracteres | Justificación explícita del revisor humano (entre 5 y 600 caracteres). |
| `revisor` | 3 a 80 caracteres | Identificación o rol del analista/revisor (entre 3 y 80 caracteres). |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | No existe una evaluación registrada con el identificador indicado. |
| 422 | Identificador o cuerpo de decisión humana con formato inválido. |

**Ejemplos**

#### E-08. El revisor aprueba una evaluacion pendiente

Antes hay que enviar esta peticion:

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{"solicitud_id": "SOL-2026-002", "empresa": "Logística del Pacífico SpA", "tipo_operacion": "capital_trabajo", "monto_solicitado": 85000000, "antecedentes": "Renovación de capital de trabajo sin morosidad reportada.", "finanzas": {"activo_corriente": 120000000, "pasivo_corriente": 80000000, "pasivo_total": 250000000, "patrimonio": 150000000, "deuda_financiera": 140000000, "ebitda": 70000000, "flujo_caja_disponible": 65000000, "servicio_deuda": 45000000}}'
```

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones/SOL-2026-002/revision \
  -H "Content-Type: application/json" \
  -d '{"decision": "aprobar", "justificacion": "Cobertura de flujo suficiente, con seguimiento mensual.", "revisor": "analista_riesgo_01"}'
```

Respuesta: estado **200**.

```json
{
  "solicitud_id": "SOL-2026-002",
  "estado": "aprobado",
  "dictamen_sugerido": "APROBADO_CON_REVISION_HUMANA",
  "requiere_revision_humana": false,
  "indicadores": [
    {
      "nombre": "liquidez_corriente",
      "valor": 1.5,
      "semaforo": "VERDE"
    },
    {
      "nombre": "endeudamiento_p_pat",
      "valor": 1.67,
      "semaforo": "AMARILLO"
    },
    {
      "nombre": "deuda_financiera_ebitda",
      "valor": 2.0,
      "semaforo": "VERDE"
    },
    {
      "nombre": "dscr",
      "valor": 1.44,
      "semaforo": "VERDE"
    }
  ],
  "politicas_citadas": [
    "Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad",
    "Politica_Riesgo_CredIA_v1.md#Ratios-y-Semaforos",
    "Politica_Riesgo_CredIA_v1.md#Revision-Humana-Amarillo"
  ],
  "memo_riesgo": {
    "identificacion": "Solicitud SOL-2026-002 para Logística del Pacífico SpA, operación capital_trabajo por monto 85,000,000 CLP (simulado).",
    "resumen_financiero": "Indicadores calculados: liquidez_corriente=1.5 (VERDE), endeudamiento_p_pat=1.67 (AMARILLO), deuda_financiera_ebitda=2.0 (VERDE), dscr=1.44 (VERDE). [Politica_Riesgo_CredIA_v1.md#Resguardos-y-Trazabilidad] Las evaluaciones operan sobre antecedentes sanitizados y registran trazabilidad operativa sin exponer datos sensibles ni secretos.",
    "foda_cualitativo": "Antecedentes evaluados: Renovación de capital de trabajo sin morosidad reportada.. Fortalezas y riesgos cualitativos sujetos a confirmación de estados financieros simulados.",
    "recomendacion": "Pausar resolución automática y derivar a comité/revisor humano para validar alertas AMARILLO antes de confirmar aprobación. | Decisión humana (analista_riesgo_01): APROBAR — Cobertura de flujo suficiente, con seguimiento mensual."
  }
}
```

#### E-09. La evaluacion no existe

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones/SOL-2026-999/revision \
  -H "Content-Type: application/json" \
  -d '{"decision": "aprobar", "justificacion": "Cobertura de flujo suficiente, con seguimiento mensual.", "revisor": "analista_riesgo_01"}'
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe la evaluacion SOL-2026-999."
}
```

#### E-10. Un identificador mal formado

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones/123/revision \
  -H "Content-Type: application/json" \
  -d '{"decision": "aprobar", "justificacion": "Cobertura de flujo suficiente, con seguimiento mensual.", "revisor": "analista_riesgo_01"}'
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalidada",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "solicitud_id",
      "problema": "String should match pattern '^SOL-\\d{4}-[A-Za-z0-9-]+$'"
    }
  ]
}
```

## Formato de los errores

Los errores 404, 422 y 503 de las evaluaciones tienen la misma forma (el 503 de `/salud` informa el estado del servicio):

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable del error. |
| `mensaje` | Explicación legible del error. |
| `campos` | Detalle por campo, si aplica. |
