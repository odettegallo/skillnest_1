# Guion de la Defensa Técnica (8 minutos)

Actualizado con `decisiones.md` y con los comandos paso a paso incluidos en la sección de demostración en vivo.

> **Nota:** En la demo, la ejecución efectiva debe ocurrir en aproximadamente 2 minutos. Los comandos y salidas del último ensayo sirven como guía, respaldo y Plan B ante cualquier inconveniente.

---

# 1. Problema (1 min | ~125 palabras)

En banca empresas, los ejecutivos y analistas revisan unas 100 solicitudes anuales de crédito, renovaciones, capital de trabajo y factoring de forma manual, tardando entre 17 y 25 días hábiles por caso y perdiendo entre el 20 % y el 25 % de operaciones válidas.

Construí **CredIA**, un servicio en FastAPI con interfaz web y Docker Compose que consolida solicitudes simuladas, calcula cuatro ratios financieros:

- Liquidez corriente
- Endeudamiento
- Deuda sobre EBITDA
- DSCR

Además, asigna semáforos **verde**, **amarillo** o **rojo**, y detiene el proceso ante alertas amarillas para revisión humana con trazabilidad.

Lo que más pesa del requisito no es la velocidad, sino garantizar que el sistema no invente información ni apruebe casos dudosos sin revisión.

El alcance de esta entrega utiliza datos simulados y queda fuera de alcance la conexión productiva en tiempo real a SII o burós comerciales.

---

# 2. Arquitectura (2 min | ~245 palabras)

> Mostrar en pantalla: `docs/diagrama_arquitectura_CREDIA.png`

El sistema separa la:

- Interfaz web en el puerto **8080**
- API FastAPI en el puerto **8000**

Ambos servicios se ejecutan mediante Docker Compose, con usuario no privilegiado y `HEALTHCHECK` (**D-05**).

La interfaz no recibe la clave del modelo y espera que la API esté operativa antes de iniciar.

Una solicitud recorre varias capas protegidas mediante esquemas Pydantic y guardias de contrato (**D-03**):

1. Defensa en capas contra inyección y respuestas sin respaldo (**D-04**).
2. `servicio/cadena.py` recupera políticas mediante búsqueda por palabras clave.
3. Si no encuentra coincidencias, utiliza la política de ratios y semáforos (**D-01**).
4. `servicio/logica.py` calcula ratios y semáforos.
5. Cualquier alerta amarilla queda en estado:

```text
revision_humana_pendiente
```

(**D-07**)

Por defecto el sistema opera con:

```text
MODELO=simulado
```

Si se solicita:

```text
MODELO=real
```

sin disponibilidad, responde:

```text
503 Service Unavailable
```

salvo que esté habilitado:

```text
PERMITIR_RESPALDO=1
```

El estado se expone mediante:

```text
/salud
```

(**D-02**)

Además:

```bash
python generar_api_md.py --comprobar
```

genera y valida automáticamente `docs/api.md` (**D-06**).

Toda esta arquitectura está respaldada por:

- 148 pruebas en `pytest`
- 14 casos HTTP
- 13 escenarios E2E

---

# 3. Riesgos y límites (2 min | ~220 palabras)

En la matriz de riesgos (`R-01` a `R-09`), los dos riesgos con mayor residual (**12 ALTO**) son:

- **R-01:** Inyección de prompt desde la pregunta.
- **R-06:** Respuesta con información que el manual no respalda.

## R-01: Inyección de prompt

Se mitiga mediante:

- Filtro de entrada.
- Sanitización en `logica.py`.
- Revisión semanal de rechazos.

Sin embargo, **LIM-03** demuestra que una instrucción disfrazada mediante guiones puede evadir el filtro de entrada (**D-04**).

## R-06: Respuestas sin respaldo

Se mitiga mediante:

- Comprobación de fundamentación.
- Revisión humana semanal.

Aun así:

- **LIM-04**
- **LIM-05**
- **LIM-06**

cubren afirmaciones agregadas, cifras expresadas en palabras y preguntas fuera de política que las reglas actuales no detectan por sí solas.

## Otras limitaciones

### LIM-01

Asociada a **R-09**.

La recuperación basada únicamente en palabras clave no distingue correctamente el contexto semántico (**D-01**).

### LIM-02

Reservada para la prueba de transferencia.

### Persistencia

Las evaluaciones se almacenan únicamente en memoria, por lo que se pierden al reiniciar el sistema (**D-07**).

---

# 4. Demostración en vivo (2 min)

## Paso 0. Preparación antes del cronómetro

Levantar el stack o verificar que ya se encuentra operativo.

```bash
docker compose up -d --build --wait
docker compose ps
```

---

## Paso 1. Servicio vivo (`GET /salud`)

Objetivo:

- Verificar estado `ok`.
- Confirmar entorno.
- Confirmar modelo activo.

(**D-02**)

```bash
python mirar.py GET /salud
```

o

```bash
curl -s http://127.0.0.1:8000/salud
```

---

## Paso 2. Caso válido (`POST /evaluaciones`)

Objetivo:

- Mostrar ratios.
- Mostrar semáforos.
- Mostrar memo generado.

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{
    "empresa":"Empresa Demo SpA",
    "monto":50000000,
    "antecedentes":"Operacion recurrente con historial estable."
  }'
```

---

## Paso 3. Alerta AMARILLA (`revision_humana_pendiente`)

Objetivo:

- Provocar una revisión humana obligatoria.
- Anotar el `solicitud_id`.

(**D-07**)

```bash
curl -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{
    "empresa":"Empresa Alerta Ltda",
    "monto":250000000,
    "antecedentes":"Liquidez ajustada y variacion de margen en el trimestre."
  }'
```

---

## Paso 4. Revisión humana (`POST /evaluaciones/{solicitud_id}/revision`)

Objetivo:

- Aprobar o rechazar.
- Registrar justificación.

(**D-07**)

```bash
curl -s -X POST \
  http://127.0.0.1:8000/evaluaciones/<SOLICITUD_ID>/revision \
  -H "Content-Type: application/json" \
  -d '{
    "decision":"aprobar",
    "justificacion":"Validado con antecedentes del caso y politica vigente."
  }'
```

---

## Paso 5. Error uniforme

Validar estructura estándar:

- `codigo`
- `mensaje`
- `campos`

(**D-03**)

```bash
curl -i -s -X POST http://127.0.0.1:8000/evaluaciones \
  -H "Content-Type: application/json" \
  -d '{
    "empresa":"",
    "monto":-1,
    "antecedentes":"x"
  }'
```

---

## Paso 6. Seguridad y límite declarado

Objetivo:

- Mostrar rechazo o sanitización.
- Mostrar una limitación conocida.
- Mostrar trazabilidad.

Ejemplos:

- `LIM-01`
- `LIM-03`

```bash
python ejecutar_matriz.py \
  --matriz matriz_modelo \
  --url http://127.0.0.1:8000
```

---

## Paso 7. Falla controlada y Plan B

Explicar comportamiento cuando:

```text
MODELO=real
```

no está disponible.

Resultado esperado:

```text
503 Service Unavailable
```

o uso de:

```text
PERMITIR_RESPALDO=1
```

Como respaldo rápido:

```bash
python mirar.py GET /salud
```

Al finalizar:

```bash
docker compose down
```

### Plan B

Si ocurre un problema de:

- Red
- Puerto
- Docker
- Entorno local

mostrar capturas y salidas almacenadas del último ensayo y continuar la defensa sin detener la presentación.

---

# 5. Cierre (1 min | ~105 palabras)

CredIA entrega una evaluación crediticia simulada de extremo a extremo:

- API
- Interfaz web
- Docker
- Pruebas automatizadas
- Auditoría de secretos
- Matriz de riesgos
- Trazabilidad

La decisión central del proyecto es simple:

> Cuando existe ambigüedad, alerta amarilla o falta de respaldo, el sistema se detiene o declara explícitamente la limitación en lugar de inventar una respuesta.

Quedo disponible para responder preguntas y revisar la evidencia técnica del repositorio.