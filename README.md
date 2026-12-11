# Especialización en Desarrollo con IA Generativa (Accenture)

Aplicación en Python y LangChain conectada a la API de Google Gemini, que integra **CredIA** (servicio de evaluación crediticia simulada en tres capas con FastAPI y Pydantic, cálculo de ratios y semáforos, pausa de revisión humana ante alertas `AMARILLO`, sanitización de *prompt injection*, vistas HTML en `credia_views/`, contenedorización con Docker y verificación automatizada de extremo a extremo), además de los módulos previos de resiliencia, fallback, RAG con ChromaDB, agentes con supervisión y telemetría.

**¿Qué hace?** CredIA evalúa solicitudes de crédito sobre datos simulados y devuelve ratios, semáforos y un memo de riesgo. Sus operaciones son:

* `GET /salud`: estado del servicio y del modelo (`estado: ok`, `modelo_activo`, `entorno`).
* `POST /evaluaciones`: evalúa una solicitud; si algún indicador queda en `AMARILLO`, la evaluación queda en `revision_humana_pendiente`.
* `POST /evaluaciones/{solicitud_id}/revision`: registra la decisión humana que cierra una evaluación pendiente.

---

## 📂 Estructura del Proyecto

```text
plantilla-repositorio-base/
│
├── checkpoints/                        # Persistencia de estados y checkpoints (SQLite / LangGraph)
├── credia_views/                       # Vistas HTML de CredIA
│
├── demo_docs/                          # Scripts y ejemplos de demostración
│   ├── comparar.py
│   ├── inspeccionar.py
│   ├── main_v1.py
│   ├── main_v2.py
│   ├── main_v3.py
│   └── ver_esquema.py
│
├── docs/                               # Documentación técnica, ficha funcional, bitácoras y evidencias
│   ├── bitacora_ajustes.md             # Registro de iteraciones de ajuste E2E (conservar / descartar)
│   ├── decision_personalizacion.md
│   ├── diagrama_arquitectura_API.png
│   ├── diagrama_arquitectura_CREDIA.png
│   ├── diario_de_friccion.md           # Registro de fricciones detectadas al probar sin adivinar
│   ├── elección_arquitectura.md
│   ├── evidencia_petición.png
│   ├── ficha_diseño_funcional.md
│   ├── limites_autonomía_agent.md
│   ├── limites_métrica.md
│   ├── matriz_modelo.md                # Registro generado de la matriz de pruebas (MP-01..MP-09)
│   ├── matriz_riesgos.md               # Matriz de riesgos generada con huella SHA-256 (R-01..R-09)
│   ├── registro_alucinaciones.md       # Registro de sondas de alucinación y decisiones (H-01..H-05)
│   ├── registro_ejecucion.md           # Registro verificado de ejecución completa (zona automática y manual)
│   ├── registro_pruebas.md
│   ├── respaldos.md                    # Documentación de componentes de respaldo y condiciones de retiro
│   ├── revision_alcance.md
│   ├── REVISION_MANUAL.md
│   ├── validación_revisión_trazas.png
│   └── verificacion_cruzada.md
│
├── interfaz/                           # Interfaz web que consume la API de CredIA (puerto 8080)
│   ├── Dockerfile                      # Imagen de la interfaz con usuario sin privilegios y HEALTHCHECK
│   ├── main.py
│   └── requirements.txt
│
├── presupuesto/                        # Cálculo y seguimiento de presupuesto/alcance
│   └── presupuesto_alcance.py
│
├── prompts/                            # Prompts y resultados experimentales
│   ├── registro_resultados.json
│   ├── resultados_metricas.json
│   └── trazas_agent.jsonl
│
├── reports/                            # Logs, trazas y resultados de ejecución
│   ├── eventos_agente.jsonl
│   ├── eventos_supervisor.jsonl
│   ├── registros_latencia_costo.jsonl
│   ├── resultados_evaluacion.txt
│   └── trazas_rag.jsonl
│
├── scripts/                            # Utilidades de ficha de diseño y verificación funcional
│   ├── __init__.py
│   ├── ficha_datos.py
│   ├── resumen_ficha.py
│   ├── verificar_ficha_completa.py
│   └── verificar_ficha_diseño_funcional.py
│
├── servicio/                           # Servicio HTTP CredIA en 3 capas (FastAPI)
│   ├── __init__.py
│   ├── cadena.py                       # Cadena modular de recuperación y síntesis
│   ├── contratos.py                    # Guardias de contrato entre componentes (ContratoIncumplido, Fragmento, exigir)
│   ├── esquemas.py                     # Contratos Pydantic (entradas, salidas, memo y decisión humana)
│   ├── logica.py                       # Ratios, semáforos, políticas, anti-inyección y revisión humana
│   ├── main.py                         # Endpoints FastAPI (/salud, /evaluaciones, /evaluaciones/{id}/revision)
│   └── respaldo.py                     # Selección controlada de modelo (real, simulado o respaldo)
│
├── src/
│   ├── agents/
│   │   ├── agent.py
│   │   └── agent_supervisor.py
│   │
│   ├── core/
│   │   ├── client_api.py
│   │   ├── client.py
│   │   ├── config.py
│   │   ├── corpus.py
│   │   ├── dataset_utils.py
│   │   ├── dataset.py
│   │   ├── metrics.py
│   │   ├── preflight.py
│   │   ├── prompt_registry.py
│   │   ├── prompts.py
│   │   ├── risks.py
│   │   └── strategy.py
│   │
│   ├── pipelines/
│   │   ├── chains/
│   │   │   ├── chain_3_steps.py
│   │   │   └── router_chain.py
│   │   │
│   │   ├── try/
│   │   │   ├── try_búsquedas.py
│   │   │   ├── try_chunking.py
│   │   │   ├── try_dataset.py
│   │   │   ├── try_decision.py
│   │   │   ├── try_embeddings.py
│   │   │   ├── try_ensayo_gate2.py
│   │   │   ├── try_index.py
│   │   │   ├── try_indexar_corpus.py
│   │   │   ├── try_instrumentacion_rag.py
│   │   │   ├── try_pasos_1_a_3.py
│   │   │   ├── try_rag.py
│   │   │   ├── try_recovery.py
│   │   │   ├── try_strategy.py
│   │   │   ├── try_tuning_costs.py
│   │   │   └── try_tuning_stats.py
│   │   │
│   │   ├── aprobar_prompt.py
│   │   ├── costs_rag.py
│   │   ├── dataset_tuning.py
│   │   ├── demo_aprobar_prompt.py
│   │   ├── format_context.py
│   │   ├── indexar_corpus.py
│   │   ├── instrumentacion_rag.py
│   │   ├── metrics_recovery.py
│   │   ├── pipeline_clean_text.py
│   │   └── trazabilidad_citas.py
│   │
│   ├── utils/
│   │   ├── check_trazas.py
│   │   ├── formato_supervision.py
│   │   ├── generate_report_md.py
│   │   ├── latency.py
│   │   ├── leer_registro_latencia.py
│   │   ├── observability.py
│   │   └── security.py
│   │
│   └── main.py
│
├── tests/
│   ├── test_api.py                     # Suite de pruebas de integración contra la API de CredIA
│   ├── test_chain_3_steps.py
│   ├── test_client.py
│   ├── test_gate2.py
│   ├── test_pipeline_clean.py
│   ├── test_prompts_y_supervision.py
│   └── test_router_chain.py
│
├── vectorstore/
├── vectorstore_ejemplo/
├── .dockerignore                       # Exclusiones del contexto de construcción Docker
├── .env.example
├── .gitignore
├── alucinaciones.py                    # Sondas de alucinación y decisiones declaradas (H-01..H-05)
├── ataques.py                          # Casos de ataque y controles de seguridad
├── buscar_secretos.py                  # Auditoría de secretos (SEC-1..SEC-5) en archivos, repositorio e imagen Docker
├── casos.py                            # Definición y ejecución de los 14 casos de prueba HTTP (V-01..V-04, I-01..I-10)
├── cliente_externo.py                  # Cliente HTTP externo para validar el servicio desplegado
├── compose.yaml                        # Stack Docker Compose: api (8000) + interfaz (8080)
├── consulta.json
├── contar_friccion.py                  # Cuenta fricciones por sección en docs/diario_de_friccion.md y valida el README
├── diagnostico.py                      # Diagnóstico paso a paso de la cadena modular sin Docker
├── Dockerfile                          # Imagen Docker optimizada con usuario sin privilegios y HEALTHCHECK
├── ejecutar_escenarios.py              # Ejecutor E2E contra interfaz y API (soporta --dos-veces)
├── ejecutar_matriz.py                  # Ejecutor de la matriz de pruebas, en memoria o por red (--url)
├── escenarios.py                       # 13 escenarios E2E (E-01..E-13) en 7 categorías (incluye fuera de alcance, error esperado y control)
├── LICENSE
├── matriz_modelo.py                    # Matriz de 9 escenarios (MP-01..MP-09): válidos, inválidos y de borde
├── mirar.py                            # Inspección puntual de un endpoint en memoria
├── original_requirements.txt
├── pyproject.toml
├── pytest.ini
├── registrar_alucinaciones.py          # Evalúa sondas de alucinación y genera docs/registro_alucinaciones.md
├── registrar_ejecucion.py              # Generador de docs/registro_ejecucion.md con evidencia de corrida
├── registrar_pruebas.py                # Ejecución y registro de evidencia de los 14 casos de prueba
├── requirements.txt                    # Dependencias de producción del servicio
├── requirements-dev.txt                # Dependencias de desarrollo y pruebas (pytest, httpx)
├── riesgos.py                          # Definición de riesgos (R-01..R-09) y generación de docs/matriz_riesgos.md
├── verificar_defectos.py
├── verificar_dockerfile.py
├── verificar_ejecucion.py              # Comprobaciones EJE-1..EJE-5 de ejecución E2E, repetibilidad y coherencia con bitácora
├── verificar_entrega.py                # Comprobaciones ENT-1..ENT-7 (composición, README, puertos, verificación cruzada y secretos)
├── verificar_imagen.py
├── verificar_parciales.py
├── verificar_registro.py               # Comprobaciones REG-1..REG-6 sobre docs/registro_ejecucion.md y vigencia del commit
├── verificar_riesgos.py                # Comprobaciones RSK-1..RSK-4 sobre riesgos.py, evidencias, huella y pytest asociados
├── verificar_servicio.py
├── verificar_stack.py                  # Comprobaciones STK-1..STK-7 del stack Docker Compose
└── README.md
```

---

## 🚀 Guía de Instalación y Ejecución Local

Sigue estos pasos para configurar y ejecutar el proyecto en tu equipo.

### 1. Clonar el repositorio

```bash
git clone <url-de-tu-repositorio>
cd plantilla-repositorio-base
```

### 2. Configurar el entorno virtual

#### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### macOS / Linux / WSL

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar las dependencias

Las dependencias están separadas entre producción (`requirements.txt`) y desarrollo/pruebas (`requirements-dev.txt`):

```bash
# Dependencias del servicio en producción
pip install -r requirements.txt

# Opcional: dependencias de desarrollo y pruebas (incluye pytest y httpx)
pip install -r requirements-dev.txt

pip install -e .
```

### 4. Configurar las credenciales (.env)

Copia la plantilla de variables de entorno:

#### Windows (PowerShell)

```powershell
Copy-Item .env.example .env
```

#### macOS / Linux / WSL

```bash
cp .env.example .env
```

Abre el archivo `.env` y agrega tu clave real de Google Gemini:

```env
GEMINI_API_KEY=tu_clave_de_api_aqui
```

### 5. Ejecutar servicio CredIA y comprobaciones locales

```bash
# Arrancar el servicio FastAPI de CredIA (documentación interactiva en http://127.0.0.1:8000/docs)
uvicorn servicio.main:app --reload

# Ejecutar el verificador de criterios y documentación de CredIA
python verificar_servicio.py

# Ejecutar y registrar los 14 casos de prueba HTTP
python registrar_pruebas.py

# Ejecutar scripts de verificación de ficha de diseño funcional
python scripts/verificar_ficha_diseño_funcional.py
python scripts/verificar_ficha_completa.py
```

### 6. Ejecutar flujos principales anteriores

```bash
# Aplicación principal
python src/main.py

# Indexar el corpus oficial en ChromaDB
python src/pipelines/indexar_corpus.py

# Ejecutar consulta RAG con instrumentación y registro de latencia/costes
python src/pipelines/instrumentacion_rag.py

# Auditar el historial de trazas de latencia y costes
python src/utils/leer_registro_latencia.py

# Ejecutar agentes y supervisión
python src/agents/agent_supervisor.py

# Ejecutar flujo de aprobación/rechazo de prompts y matriz de riesgos
python src/pipelines/demo_aprobar_prompt.py
python src/pipelines/try/try_pasos_1_a_3.py

# Ensayo integrado RAG, defensa contra prompt injection y trazabilidad
python src/pipelines/try/try_ensayo_gate2.py
```

---

## 🐳 Despliegue y Validación de CredIA con Docker

El servicio **CredIA** cuenta con un `Dockerfile` listo para producción basado en `python:3.11-slim` que incluye:

* Optimización de caché de capas (`requirements.txt` instalado antes de copiar `servicio/`).
* Exclusión de archivos innecesarios o sensibles mediante `.dockerignore` (`.git`, `venv`, `.env`, `tests`, `docs`, `__pycache__`).
* Ejecución con usuario sin privilegios (`app`, UID `10001`) y permisos de escritura en `/app/reports` para el registro de trazas JSONL.
* Exposición en `0.0.0.0:8000` y `HEALTHCHECK` automático sobre `GET /salud`.

### 1. Construir la imagen Docker

Asegúrate de tener **Docker Desktop** activo y ejecuta desde la raíz del repositorio:

```bash
docker build --progress=plain -t credia-servicio:0.3 .
```

### 2. Levantar el contenedor en segundo plano

```bash
docker run -d --name credia -p 8000:8000 credia-servicio:0.3
```

### 3. Verificar estado saludable (`healthy`) y registros

```bash
docker ps
docker logs credia --tail 50
```

La columna `STATUS` debe mostrar `Up ... (healthy)` y el endpoint `http://127.0.0.1:8000/salud` responderá con `200 OK`.

### 4. Confirmar usuario sin privilegios y ausencia de claves

```bash
docker exec credia id
docker exec credia ls -a /app
```

Confirma con `id` que el servicio no corre como root, y con `ls -a /app` que no hay archivos de claves.

### 5. Verificar la caché de capas

Cambia una línea de código, reconstruye la imagen y confirma que las capas de las librerías dicen `CACHED`:

```bash
docker build --progress=plain -t credia-servicio:0.3 .
```

### 6. Validar el contenedor con el cliente externo

Con el contenedor `credia` activo en el puerto `8000`, ejecuta:

```bash
python cliente_externo.py
```

Verifica que los 14 casos (`V-01` a `V-04` e `I-01` a `I-10`) reporten `PASA`.

### 7. Detener o eliminar el contenedor

```bash
# Detener el contenedor
docker stop credia

# Eliminar el contenedor (si deseas volver a crearlo desde cero)
docker rm -f credia
```

---

## 🧩 Stack con Docker Compose (API + Interfaz)

`compose.yaml` levanta dos servicios del proyecto `credia`:

| Servicio | Imagen | Puerto | Descripción |
| --- | --- | --- | --- |
| `api` | `credia/api:0.3` | `8000` | Servicio CredIA (FastAPI), construido desde la raíz del repositorio. |
| `interfaz` | `credia/interfaz:0.1` | `8080` | Interfaz web construida desde `./interfaz`; consume la API mediante `API_URL=http://api:8000`. |

La interfaz declara `depends_on` con `condition: service_healthy`, por lo que solo arranca cuando la API está `healthy`. Ambos servicios definen un `HEALTHCHECK` en su `Dockerfile` (la interfaz consulta `GET /salud`), así `--wait` espera a que estén realmente listos. Los dos contenedores corren con el usuario sin privilegios `app` (UID `10001`).

Las variables `GEMINI_API_KEY` y `ENTORNO` (por defecto `desarrollo`) se leen del archivo `.env`, que no se copia a las imágenes.

### Levantar y comprobar el stack

```powershell
docker compose up -d --build --wait
docker compose ps
```

La columna `STATUS` debe mostrar `(healthy)` en ambos servicios. La API queda en `http://127.0.0.1:8000/docs` y la interfaz en `http://127.0.0.1:8080`.

### Confirmar usuario sin privilegios

```powershell
docker compose exec api id
docker compose exec interfaz id
```

Ambos deben mostrar `uid=10001(app)` y no `uid=0(root)`. Resultado en la interfaz:

```text
uid=10001(app) gid=999(app) groups=999(app)
```

### Apagar el stack

```powershell
docker compose down
```

### Verificación automatizada (`verificar_stack.py`)

```powershell
python verificar_stack.py
```

El script levanta el stack, ejecuta siete comprobaciones y lo apaga siempre al terminar (bloque `finally`), sin dejar contenedores del proyecto:

| Id | Comprobación |
| --- | --- |
| `STK-1` | `compose.yaml` es válido. |
| `STK-2` | Los servicios arrancan: `docker compose up --wait` termina sin errores. |
| `STK-3` | Todos los servicios están sanos (`healthy`). |
| `STK-4` | La API responde en `GET /salud`. |
| `STK-5` | La interfaz llega a la API. |
| `STK-6` | La tabla de casos pasa: 14 de 14 casos en la API. |
| `STK-7` | Se apaga sin dejar restos: no queda ningún contenedor del proyecto. |

Resultado:

```text
PASA STK-1 compose.yaml valido -> compose.yaml es valido
PASA STK-2 los servicios arrancan -> docker compose up --wait termino sin errores
PASA STK-3 todos los servicios sanos -> servicios: {'api': 'healthy', 'interfaz': 'healthy'}
PASA STK-4 la API responde -> GET http://127.0.0.1:8000/salud -> {'estado': 'ok', 'entorno': 'desarrollo', 'modelo': 'configurado'}
PASA STK-5 la interfaz llega a la API -> estado 200
PASA STK-6 la tabla de casos pasa -> 14 de 14 casos en la API
PASA STK-7 se apaga sin dejar restos -> no queda ningun contenedor del proyecto

7 de 7 comprobaciones cumplidas
```

---

## 🎯 Ejecución Verificada de Extremo a Extremo (E2E) y Bitácora

Para validar el comportamiento de la solución completa (interfaz y API) frente a distintos tipos de solicitudes, límites de esquema y estabilidad entre corridas, el proyecto incorpora:

* **`escenarios.py`:** define 13 escenarios (`E-01` a `E-13`) distribuidos en 7 categorías (`frecuente`, `variante`, `compuesta`, `fuera de alcance`, `sin mezcla`, `error esperado` y `control`), incluyendo la validación del límite máximo de 1000 caracteres en `antecedentes` (`E-12` con 1001 caracteres → HTTP `422`).
* **`ejecutar_escenarios.py`:** ejecuta la batería de escenarios contra la interfaz y la API, mostrando tiempos de respuesta, estado HTTP y motivos de fallo. Con `--dos-veces` verifica que dos corridas consecutivas produzcan firmas idénticas.
* **`docs/bitacora_ajustes.md`:** registra de forma trazable cada iteración de ajuste (`Iteración`, `Qué falló`, `Palanca`, `Cambio`, `Antes`, `Después`, `Decisión` en `conservar` o `descartar`).
* **`verificar_ejecucion.py`:** audita automáticamente el conjunto de escenarios, el formato de la bitácora, la salud de los servicios, el cumplimiento de los 13 escenarios y la coherencia con la última iteración conservada.

### Comandos de ejecución E2E

Con el stack levantado (`docker compose up -d --build --wait`):

```bash
# Ejecutar los 13 escenarios y verificar repetibilidad en dos corridas
python ejecutar_escenarios.py --dos-veces

# Ejecutar el verificador de ejecución E2E y bitácora (EJE-1..EJE-5)
python verificar_ejecucion.py
```

### Resultado obtenido (`verificar_ejecucion.py`)

```text
PASA  EJE-1 escenarios completos -> 13 escenarios en 7 categorias
PASA  EJE-2 bitácora de ajustes -> 3 iteraciones, 2 con mejora conservada
PASA  EJE-3 la solución responde -> la interfaz y la API responden en /salud
PASA  EJE-4 los escenarios se cumplen -> 13 de 13 escenarios cumplidos
PASA  EJE-5 repetible y coherente con la bitácora -> dos corridas iguales; 13 de 13 como en la bitácora

5 de 5 comprobaciones cumplidas
```

---

## 📋 Registro de Evidencia de Ejecución Completa

Para consolidar en un único documento reproducible el estado del código, las imágenes activas, las piezas reales o de respaldo y las observaciones cualitativas de la corrida, el proyecto incorpora:

* **`registrar_ejecucion.py`:** consulta la salud del stack, ejecuta los 13 escenarios E2E y la suite de pruebas (`pytest`), verifica el commit actual en Git y actualiza la zona automática (`<!-- AUTO:INICIO -->` a `<!-- AUTO:FIN -->`) de `docs/registro_ejecucion.md` sin sobrescribir las secciones manuales.
* **`docs/registro_ejecucion.md`:** reúne la evidencia automática (fecha UTC, hash del commit limpio, versión de Python, imágenes `healthy`, modo de cada componente y resultados) junto con las tres secciones manuales (*Qué se observó*, *Qué no se probó* y *Siguiente paso*).
* **`docs/respaldos.md`:** documenta el control mediante `MODELO` y `PERMITIR_RESPALDO` (`servicio/respaldo.py`), su reflejo en `GET /salud` y los criterios para pasar al cliente real.
* **`verificar_registro.py`:** audita seis reglas (`REG-1` a `REG-6`) sobre el documento: estructura y marcas, completitud de secciones manuales, vigencia del commit sin cambios posteriores fuera de `docs/`, coherencia numérica con `escenarios.py`, declaración explícita de respaldos y ausencia de secretos o `.env` versionado.

### Comandos para generar y verificar el registro

Con el código confirmado en Git y el stack activo (`docker compose up -d --wait`):

```bash
# 1. Verificar que la ejecución E2E pase 5 de 5
python verificar_ejecucion.py

# 2. Generar la zona automática en docs/registro_ejecucion.md
python registrar_ejecucion.py

# 3. Completar las secciones manuales, confirmar docs/ en Git y verificar (REG-1..REG-6)
git add docs/registro_ejecucion.md
git commit -m "Registra evidencia de ejecucion completa"
python verificar_registro.py
```

### Resultado obtenido (`verificar_registro.py`)

```text
PASA  REG-1 estructura del registro -> zona automática y tres secciones manuales
PASA  REG-2 secciones manuales escritas -> las tres secciones están escritas
PASA  REG-3 commit vigente -> 2294f61 sigue siendo el código actual
PASA  REG-4 cifras coherentes con la tabla -> 13 de 13; 87 pruebas pasan
PASA  REG-5 respaldos declarados -> no se usó ningún respaldo
PASA  REG-6 sin secretos -> ningún valor con forma de secreto

6 de 6 comprobaciones cumplidas
```

---

## 🧭 Decisiones técnicas

* **Recuperación por palabras clave, sin embeddings en el servicio.** El corpus de políticas es pequeño y se busca un resultado repetible, sin red ni claves. Cuesta que no distingue el sentido de una consulta ambigua (escenario `MP-09`, ver *Limitaciones conocidas*).
* **Modo simulado por omisión.** Permite arrancar, probar y repetir corridas sin `GEMINI_API_KEY`; `GET /salud` declara `modelo_activo`. Cuesta que las respuestas no provienen de un modelo real (ver `docs/respaldos.md`).
* **Pausa de revisión humana ante `AMARILLO`.** Evita aprobar automáticamente casos dudosos. Cuesta que esas evaluaciones no se cierran hasta que una persona decide.

---

## 🧪 Matriz de Pruebas, Inspección Puntual y Limitaciones Conocidas

Además de los 14 casos HTTP (`casos.py` / `registrar_pruebas.py`) y los 13 escenarios E2E (`escenarios.py` / `ejecutar_escenarios.py`), el proyecto incorpora matrices de pruebas con huella SHA-256, registro de alucinaciones, verificación de riesgos y un visor rápido en memoria:

* **`matriz_modelo.py`:** define 9 escenarios (`MP-01` a `MP-09`) de tipos `valido`, `invalido` y `borde` adaptados al esquema real de CredIA (`SOLICITUD_VALIDA`, `SOLICITUD_RIESGO_ALTO`, `REVISION_VALIDA`, límites de longitud en `antecedentes`, tildes descompuestas y declaración de `hallazgo` con `clasificacion` y `decision`).
* **`ejecutar_matriz.py`:** ejecuta la matriz en memoria (`TestClient` sobre `servicio.main:app`) o por red (`--url`), calcula la huella SHA-256 de la matriz y, con `--escribir`, genera el registro en `docs/matriz_modelo.md`.
* **`alucinaciones.py` y `registrar_alucinaciones.py`:** evalúan las sondas `H-01` a `H-05` y, con `--escribir`, generan `docs/registro_alucinaciones.md`.
* **`riesgos.py` y `verificar_riesgos.py`:** modelan los 9 riesgos (`R-01` a `R-09`) con puntajes inherente y residual, evidencias vinculadas (`ataques.py`, `alucinaciones.py`, `matriz_modelo.py` y pruebas en `tests/parciales/test_seguridad.py` y `tests/parciales/test_fundamentacion.py`), generan `docs/matriz_riesgos.md` (`--escribir`) y comprueban `RSK-1` a `RSK-4`.
* **`mirar.py`:** envía una petición HTTP en memoria, sin levantar servidor ni usar la red, y muestra el código de estado y la respuesta JSON formateada.

### Comandos de uso

```bash
# Ejecutar la matriz en memoria (sin levantar servidor ni red)
python ejecutar_matriz.py --matriz matriz_modelo

# Generar el registro en Markdown en docs/matriz_modelo.md
python ejecutar_matriz.py --matriz matriz_modelo --escribir

# Ejecutar la matriz contra un servicio en marcha por red
python ejecutar_matriz.py --matriz matriz_modelo --url http://127.0.0.1:8000

# Evaluar sondas de alucinación y generar docs/registro_alucinaciones.md
python registrar_alucinaciones.py --escribir

# Generar docs/matriz_riesgos.md y verificar RSK-1..RSK-4
python riesgos.py --escribir
python verificar_riesgos.py

# Inspeccionar un endpoint en memoria
python mirar.py GET /salud
```

### Limitaciones conocidas

* **Ambigüedad semántica no soportada (`MP-09`):** en la ejecución en memoria de la matriz se cumplen **8 de 9 escenarios**. `MP-09` permanece en `FALLA` (`-> falta 'sin_ambiguedad_no_soportada'`) y está clasificado como `limitacion` declarada (no se modifica la lógica en esta iteración). Se conserva en la matriz sin alterar el resultado.
* **Alertas `AMARILLO` con revisión humana:** las evaluaciones con indicadores en `AMARILLO` quedan en `revision_humana_pendiente` y requieren una decisión humana antes de confirmar la aprobación.
* **Entorno simulado en pruebas locales:** las corridas en memoria y con `modelo_activo: "simulado"` en `GET /salud` validan contratos, reglas y flujos sobre datos simulados.

---

## 🔍 Diario de Fricción y Comprobación de Secciones

Para detectar puntos donde quien recibe el proyecto debe adivinar o revisar archivos sin guía, el repositorio incluye un diario de fricción en clon limpio y su contador por sección:

* **`docs/diario_de_friccion.md`:** tabla estructurada (`Nº | Qué pasó | Qué faltaba | Sección`) con las fricciones observadas al recorrer el proyecto.
* **`contar_friccion.py`:** cuenta las fricciones agrupadas por sección y, al pasar `--readme README.md`, verifica si el documento contiene las secciones pedidas por el diario.

```powershell
python contar_friccion.py
python contar_friccion.py --readme README.md
```

---

## Requisitos

* Docker y Docker Compose instalados. Comprueba con `docker compose version`.
* Puertos `8000` (API) y `8080` (interfaz) libres en tu equipo.
* Opcional, para ejecutar los verificadores locales: Python 3.10 o superior y un entorno virtual con las dependencias de `requirements.txt` y `requirements-dev.txt` (ver la guía de instalación local).

## Configuración

1. Copia el archivo de ejemplo: `cp .env.example .env` (en Windows PowerShell: `Copy-Item .env.example .env`).
2. Completa los valores en `.env`. El archivo `.env` está ignorado por Git y no se incluye en las imágenes Docker.
   * `GEMINI_API_KEY` (secreto): clave de la API de Google Gemini. Puede quedar vacía; el servicio arranca y `/salud` indica el estado del modelo o la clave.
   * `ENTORNO` (configuración): `desarrollo` o `produccion`. Por defecto es `desarrollo`.

## Cómo arrancar

Ejecuta desde la raíz del repositorio:

```bash
docker compose up -d --build --wait
```

Construye `credia/api:0.3` y `credia/interfaz:0.1` y espera a que estén `healthy`. La interfaz solo arranca cuando la API está sana. La API queda en `http://127.0.0.1:8000/docs` y la interfaz en `http://127.0.0.1:8080`.

> Si antes levantaste el contenedor suelto `credia` (sección de Despliegue con Docker), deténlo con `docker rm -f credia`: usa el mismo puerto `8000`.

## Cómo comprobar que funciona

Con el stack levantado:

```bash
docker compose ps
```

Ambos servicios deben mostrar `(healthy)`. Además, `http://127.0.0.1:8000/salud` responde con `estado: ok` y la interfaz en `http://127.0.0.1:8080` permite enviar una evaluación.

| Qué confirmas | Comando | Resultado esperado |
| --- | --- | --- |
| La composición es válida | `docker compose config --quiet` | No imprime nada |
| Los Dockerfiles cumplen las reglas | `python verificar_dockerfile.py` | 7 de 7 reglas cumplidas |
| Los servicios no corren como root | `docker compose exec api id` y `docker compose exec interfaz id` | `uid=10001(app)` |
| No hay secretos en el repositorio ni en la imagen | `python buscar_secretos.py credia/api:0.3` | 5 de 5 comprobaciones cumplidas |
| Los 14 casos pasan contra la API | `python cliente_externo.py` | `PASA` en `V-01` a `V-04` e `I-01` a `I-10` |
| Los 13 escenarios E2E son repetibles | `python ejecutar_escenarios.py --dos-veces` | 13 de 13 escenarios cumplidos en ambas corridas |
| La ejecución E2E y la bitácora son coherentes | `python verificar_ejecucion.py` | 5 de 5 comprobaciones cumplidas |
| El registro de ejecución es íntegro y vigente | `python verificar_registro.py` | 6 de 6 comprobaciones cumplidas |
| La matriz de riesgos y sus pruebas pasan | `python verificar_riesgos.py` | 4 de 4 comprobaciones cumplidas |
| El stack levanta, pasa los casos y se apaga | `python verificar_stack.py` | 7 de 7 comprobaciones cumplidas |
| La entrega está completa | `python verificar_entrega.py` | 7 de 7 comprobaciones cumplidas |

`verificar_stack.py` apaga el stack al terminar; si quieres seguir usándolo, vuelve a levantarlo con `docker compose up -d --wait`.

## Cómo detener

```bash
docker compose down
```

Elimina los contenedores y la red del proyecto. Si usaste el contenedor suelto `credia`, elimínalo con `docker rm -f credia`.

## Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `port is already allocated` o `address already in use` en `8000` u `8080` | Otro proceso o contenedor usa el puerto (por ejemplo `uvicorn` local o el contenedor `credia`) | Detén ese proceso, o ejecuta `docker rm -f credia`. Revisa con `docker ps`. |
| `Cannot connect to the Docker daemon` | Docker Desktop no está en ejecución | Inicia Docker Desktop, espera a que esté listo y repite el comando. |
| `docker compose up --wait` termina con error o un servicio queda `unhealthy` | La API no arrancó bien; la interfaz espera a que la API esté sana | Revisa `docker compose ps` y `docker compose logs api`, corrige y repite. |
| `/salud` no muestra el modelo como configurado | `GEMINI_API_KEY` vacía o ausente en `.env` | Completa `.env` y ejecuta `docker compose up -d --build --wait`. |
| La interfaz responde `api_no_disponible` | La interfaz no puede contactar a la API | Comprueba que la API esté `healthy` con `docker compose ps`. |
| `buscar_secretos.py` no encuentra la imagen `credia/api:0.3` | La imagen aún no se construyó | Ejecuta primero `docker compose up -d --build --wait`. |

## Verificación cruzada

El registro de la revisión del despliegue desde un clon limpio (autoevaluación) está en `docs/verificacion_cruzada.md`.

---

## 🔐 Auditoría de Secretos

El script `buscar_secretos.py` ejecuta cinco comprobaciones (`SEC-1` a `SEC-5`) sobre los archivos del proyecto, el repositorio git y la imagen Docker:

```powershell
python buscar_secretos.py credia-servicio:0.3
```

### Inspección manual de la imagen (`SEC-5`)

Para ver qué contiene la imagen, lista las variables de entorno y el historial de construcción:

```powershell
docker image inspect -f "{{range .Config.Env}}{{println .}}{{end}}" credia-servicio:0.3
docker history --no-trunc --format "{{.CreatedBy}}" credia-servicio:0.3
```

Resultado obtenido en `credia-servicio:0.3`:

```text
PATH=/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
LANG=C.UTF-8
GPG_KEY=A035C8C19219BA821ECEA86B64E628F8D684696D
PYTHON_VERSION=3.11.18
PYTHON_SHA256=9120e0a653868f6e3698d36cdd99e5a58903ec9469e448f21d98f7b16d8fa290
PYTHONDONTWRITEBYTECODE=1
PYTHONUNBUFFERED=1
```

Todas son variables estándar de la imagen base `python:3.11-slim` o configuradas en el `Dockerfile`; **no aparece ninguna clave propia ni de Gemini**, por lo que la imagen no contiene secretos.

### Qué ignora el script

La función `es_inocuo()` descarta los falsos positivos en `SEC-1`, `SEC-4` y `SEC-5`:

* Valores que empiezan con `tu_` (marcadores de posición como `tu_clave_de_api_aqui`).
* Variables públicas de la imagen base listadas en `NOMBRES_PUBLICOS` (`GPG_KEY`, la huella pública con la que se verifica la descarga de Python).

Una clave real (por ejemplo `AIza...` o `MI_TOKEN=tu_abcdef123456789`) sigue siendo detectada.

> **Nota:** el marcador `tu_clave_de_api_aqui` se conserva intencionadamente en `.env.example` y en este `README.md`, porque documenta dónde va la clave real. La clave verdadera vive únicamente en el archivo `.env`, que está en `.gitignore` y `.dockerignore`, y nunca se copia a la imagen.

### Resultado

```text
PASA SEC-1 archivos sin secretos -> ningun valor con forma de secreto
PASA SEC-2 .env ignorado por git -> .env figura en .gitignore
PASA SEC-3 .env fuera del repositorio -> git no sigue el archivo .env
PASA SEC-4 .env.example sin secretos -> .env.example existe y no trae secretos
PASA SEC-5 imagen sin secretos -> credia-servicio:0.3 no guarda valores de secretos

5 de 5 comprobaciones cumplidas
```

---

# 🏗️ Arquitectura RAG, Agentes y Servicio CredIA

El proyecto combina el servicio **CredIA** en tres capas (`servicio/esquemas.py`, `servicio/logica.py`, `servicio/main.py`) con recuperación semántica con ChromaDB, embeddings de Gemini, pipelines RAG con trazabilidad de citas, agentes con supervisión, control de seguridad ante *prompt injection*, versionado de prompts con huella SHA-256 + `diff`, aprobación humana y evaluación de matriz de riesgos.

### Flujo General

```text
Usuario / Propuesta de Prompt / Solicitud CredIA
   │
   ▼
Validación, Esquemas Pydantic y Seguridad (servicio/esquemas.py, logica.py, security.py)
   │
   ▼
Capa de Servicio FastAPI (servicio/main.py) / Retriever (ChromaDB) / Grafo de Supervisión
   │
   ▼
Ratios y Semáforos / Pausa Revisión Humana (AMARILLO) / Decisión Humana
   │
   ▼
Memo de Riesgo / Pipeline RAG / Despliegue Controlado (Docker)
   │
   ▼
Telemetría, Logs JSONL (observability.py / reports/) y Auditoría
```

---

## 🛡️ Características Principales Implementadas

### ✅ Servicio CredIA en Tres Capas (FastAPI) y Contenedorización

* **`servicio/esquemas.py`:** modelos Pydantic con `description` y `examples` (`SolicitudEvaluacion`, `DatosFinancieros`, `IndicadorEvaluado`, `MemoRiesgo`, `ResultadoEvaluacion`, `DecisionHumana`).
* **`servicio/logica.py`:** cálculo de ratios financieros (`liquidez_corriente`, `endeudamiento_p_pat`, `deuda_financiera_ebitda`, `dscr`), asignación de semáforos (`VERDE`, `AMARILLO`, `ROJO`), citación de políticas, sanitización de *prompt injection*, pausa en `revision_humana_pendiente` con resolución humana y trazabilidad JSONL en `reports/`.
* **`servicio/main.py`:** endpoints REST `/salud`, `POST /evaluaciones` y `POST /evaluaciones/{solicitud_id}/revision` con documentación automática en `/docs` y `/openapi.json`.
* **`Dockerfile` y `.dockerignore`:** empaquetado aislado con `python:3.11-slim`, usuario no privilegiado `app` (UID `10001`), `HEALTHCHECK` y separación de dependencias (`requirements.txt` / `requirements-dev.txt`).
* **Verificación automatizada:** `verificar_servicio.py`, `casos.py`, `registrar_pruebas.py`, `tests/test_api.py`, `cliente_externo.py` (14/14 casos aprobados contra el contenedor), además de la ejecución verificada E2E (`escenarios.py`, `ejecutar_escenarios.py`, `verificar_ejecucion.py` y `docs/bitacora_ajustes.md` con 13/13 escenarios cumplidos).

### ✅ Resiliencia, Fallback y Control de Excepciones

* Rotación y respaldo entre modelos ante errores de cuota o disponibilidad (`429` / `503`).
* Cadenas protegidas con `.with_fallbacks()` y manejo seguro de errores.

### ✅ Pipeline RAG, Recuperación y Trazabilidad de Citas

* Fragmentación de documentos con `RecursiveCharacterTextSplitter`.
* Generación de embeddings usando `models/gemini-embedding-001` y persistencia vectorial en `vectorstore/`.
* Recuperación semántica con ChromaDB, citación explícita de fuentes (`[1]`, `[2]`, etc.) y análisis de costes/tiempos en `src/pipelines/costs_rag.py`.

### ✅ Agentes Autónomos y Supervisión

Implementación de agentes mediante `src/agents/agent.py` y `src/agents/agent_supervisor.py` con selección dinámica de herramientas, límites de autonomía, auditoría completa de decisiones y registro en `prompts/trazas_agent.jsonl`.

### ✅ Instrumentación de Latencia y Cálculo Dinámico de Costes

Mide latencia de embeddings, tiempo de recuperación, tiempo de generación, tokens de entrada/salida y coste estimado por ejecución en `reports/registros_latencia_costo.jsonl`.

### ✅ Banco de Prompts, Schemas y Métricas (F1 / Retrieval)

Incluye validación estructurada de respuestas JSON y métricas de precisión, cobertura, recall, F1 Score y evaluación de recuperación semántica.

### ✅ Versionado de Prompts, Supervisión Humana y Matriz de Riesgos

* Huella SHA-256 corta, historial de versiones y comparación palabra a palabra con `difflib.unified_diff` en `src/core/prompt_registry.py`.
* Flujo de supervisión con `StateGraph`, `interrupt()`, `get_state()`, `Command(resume=True/False)` y persistencia en `SqliteSaver` (`src/pipelines/aprobar_prompt.py` y `src/pipelines/demo_aprobar_prompt.py`).
* Cálculo de puntaje, categoría (`CRITICO`, `ALTO`, `MEDIO`, `BAJO`) y detección de casos `[AL LIMITE]` en `src/core/risks.py` y `src/pipelines/try/try_pasos_1_a_3.py`.

### ✅ Seguridad y Observabilidad

* Detección de patrones de *prompt injection* y filtrado de documentos en `src/utils/security.py`.
* Logs estructurados en JSON con `trace_id` y callbacks en `src/utils/observability.py`, con trazas en `reports/` y `prompts/`.

### ✅ Preparación de Datasets y Tuning

* Validación de esquemas JSON, chequeo de balance entre categorías y estimación de esfuerzo/coste de etiquetado en `src/core/dataset_utils.py`, `src/core/dataset.py` y `src/pipelines/dataset_tuning.py`.

---

## 📄 Variables de Entorno

El proyecto requiere una clave de acceso a la API de Google Gemini.

Ejemplo del archivo `.env`:

```env
GEMINI_API_KEY=tu_clave_de_api_aqui
```

> **Importante:** Nunca subas tu archivo `.env` al repositorio ni lo incluyas en la imagen Docker. Mantén este archivo incluido en `.gitignore` y `.dockerignore`.

---

## 📝 Verificación de Resiliencia y Ejecución en Contenedor Docker

### Comando de Montaje Utilizado (Ensayo de Resiliencia Gate 1)

```powershell
docker run --rm -it -v ${PWD}:/app -w /app python:3.10-slim bash
```

### Hallazgos Durante la Ejecución

#### 1. Saturación de Cuotas y Disponibilidad

Al ejecutar el banco de pruebas, el modelo primario respondió en ocasiones con códigos de error asociados a límites de capacidad y disponibilidad (`429 Cuota excedida` y `503 Servicio no disponible`), interceptados durante los reintentos automáticos.

#### 2. Aislamiento y Gestión de Credenciales

El archivo `.env` local fue leído de forma segura dentro del contenedor mediante el volumen mapeado (`-v`), sin necesidad de reinyectar secretos dentro de la imagen Docker.

### Ajustes y Soluciones Aplicadas

1. **Conmutación por Error (Fallback):** El sistema conmutó automáticamente hacia los modelos secundarios configurados ante errores `429` y `503`.
2. **Validación de Estructura JSON:** Los esquemas JSON fueron validados con éxito tras la conmutación.
3. **Persistencia de Evidencias:** El resultado del ensayo quedó registrado en `prompts/registro_resultados.json`.

### Registro del ensayo de rate limit y costos

* **Fecha:** 2026-10-28
* **Peticiones enviadas:** 5 solicitudes de prueba + evaluación del banco de prompts
* **Petición donde apareció el primer 429 / fallback:** Solicitud #1 (`gemini-3.5-flash` agotó reintentos por cuota excedida y aplicó fallback exitoso a `gemini-3.5-flash-lite`).
* **Esperas observadas:** 2.94s, 4.49s (backoff exponencial con jitter y memoria inteligente de modelo).
* **Costo total del ensayo:** $0.00020 USD
* **Resultado:** Peticiones completadas con éxito, JSON validados y registro exportado en `prompts/registro_resultados.json`.

---

## 🧪 Ejecución de Pruebas Unitarias y de API

Con el entorno virtual activo (`requirements-dev.txt` instalado):

```bash
# Verificación de criterios de CredIA
python verificar_servicio.py

# Pruebas de integración de la API CredIA y registro de los 14 casos
pytest tests/test_api.py -v
python registrar_pruebas.py

# Ejecución verificada E2E y comprobación de bitácora (con stack activo)
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py

# Suite de pruebas unitarias de pipelines, clientes y supervisión
pytest tests/ -v
```

---

## 🧪 Pruebas desde Swagger

1. Arranca el servidor localmente (`uvicorn servicio.main:app --reload`) o levanta el contenedor Docker (`docker run -d --name credia -p 8000:8000 credia-servicio:0.3`).
2. Accede a `http://127.0.0.1:8000/docs`.
3. Selecciona cualquier endpoint (`GET /salud`, `POST /evaluaciones`, `POST /evaluaciones/{solicitud_id}/revision`).
4. Pulsa **Try it out**, completa el cuerpo solicitado y ejecuta mediante **Execute**.
5. Verifica validaciones Pydantic, códigos HTTP (`200`, `404`, `405`, `422`), ejemplos generados por OpenAPI, semáforos y decisiones de CredIA.

---

## 🔗 Cadena Modular, Guardias de Contrato y Diagnóstico

La lógica de recuperación y síntesis en `servicio/cadena.py` está dividida en componentes con validación de contrato en sus fronteras mediante `servicio/contratos.py` (`ContratoIncumplido`, `Fragmento` y `exigir`):

```bash
# Diagnóstico paso a paso de la cadena modular (sin Docker)
python diagnostico.py
```

---

## 📚 Documentación

La carpeta `docs/` contiene:

* `docs/ficha_diseño_funcional.md` y `docs/revision_alcance.md` para CredIA.
* `docs/bitacora_ajustes.md` con el registro de iteraciones de ajuste E2E.
* `docs/registro_ejecucion.md` con la evidencia verificada de ejecución completa.
* `docs/respaldos.md` con la especificación de piezas incompletas, variables de control y condiciones de retiro.
* `docs/matriz_modelo.md` con el registro de la matriz de pruebas (`MP-01` a `MP-09`).
* `docs/matriz_riesgos.md` con la matriz de riesgos y evidencias (`R-01` a `R-09`).
* `docs/registro_alucinaciones.md` con el resultado de las sondas de alucinación (`H-01` a `H-05`).
* `docs/diario_de_friccion.md` con el registro de fricciones por sección.
* Diagramas de arquitectura (`diagrama_arquitectura_API.png` y `diagrama_arquitectura_CREDIA.png`).
* Decisiones técnicas (`docs/elección_arquitectura.md`, `docs/decision_personalizacion.md`).
* Revisiones manuales (`docs/REVISION_MANUAL.md`).
* Verificación cruzada del despliegue desde un clon limpio (`docs/verificacion_cruzada.md`).
* Evidencias de ejecución y validaciones de trazabilidad y supervisión.

---

## 👨‍💻 Autor

Proyecto desarrollado por *Odette Gallo* para la evaluación **Especialización en Desarrollo con IA Generativa (Accenture)** y el servicio **CredIA**.