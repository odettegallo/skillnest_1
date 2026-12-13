# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué cuesta.
El README las resume; aquí está el detalle. Un identificador no se reutiliza.

## D-01 Recuperación por palabras clave, sin embeddings en el servicio

- **Estado:** vigente
- **Contexto:** El servicio usa pocas políticas de referencia y debe dar resultados repetibles, sin red ni claves, para poder probarlo.
- **Decisión:** servicio/cadena.py recupera las políticas cuyas palabras clave aparecen en la consulta. Si ninguna aparece, usa la política de ratios y semáforos.
- **Alternativas descartadas:** Búsqueda por embeddings: exige una clave y una red que las pruebas no deben necesitar, y aporta poco con tan pocas políticas.
- **Costo:** No distingue el sentido de una consulta (LIM-01), y ante una consulta sin palabras clave entrega una política que puede no venir al caso.

## D-02 Modelo simulado por omisión, y falla a la vista

- **Estado:** vigente
- **Contexto:** Las pruebas y demostraciones no pueden depender de un servicio externo, y un modelo caído no debe reemplazarse sin avisar.
- **Decisión:** MODELO vale simulado por omisión. Con MODELO=real y sin modelo disponible se responde 503. El respaldo solo actúa con PERMITIR_RESPALDO=1, y /salud dice cuál atiende.
- **Alternativas descartadas:** Caer siempre al simulado oculta fallos y entrega respuestas que nadie pidió. Exigir el modelo real impide ejecutar el proyecto sin clave.
- **Costo:** Las respuestas no vienen de un modelo real, y el cliente real del servicio aún no está integrado (docs/respaldos.md).

## D-03 Contratos en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La entrada del usuario no es de fiar y un componente defectuoso de la cadena debe poder identificarse.
- **Decisión:** Pydantic valida las solicitudes y decisiones; la cadena valida lo que entrega cada paso; los errores de las evaluaciones tienen codigo, mensaje y campos.
- **Alternativas descartadas:** Validar solo en la ruta dejaría pasar datos malos entre componentes. Errores libres obligarían a cada cliente a tratar cada caso distinto.
- **Costo:** Más código en cada componente, y los mensajes de validación de Pydantic salen en inglés, como muestra docs/api.md.

## D-04 Defensa en capas, no solo una instrucción

- **Estado:** vigente
- **Contexto:** Un filtro único se puede evadir y una instrucción en el prompt no obliga al modelo.
- **Decisión:** Se revisa la consulta, se descartan los fragmentos con órdenes, se limpia la salida y se comprueba que se apoye en las políticas recuperadas.
- **Alternativas descartadas:** Solo instrucciones en el prompt: el modelo puede ignorarlas. Solo un filtro de entrada: una orden escondida en una política lo atraviesa.
- **Costo:** Las reglas leen palabras y cifras, así que tienen huecos conocidos: LIM-03, LIM-04, LIM-05 y LIM-06, con revisión manual.

## D-05 Dos contenedores: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz es una pieza de demostración y no debe poder acceder a la clave del modelo.
- **Decisión:** api e interfaz son dos servicios de compose.yaml. La interfaz solo llama a la API por la red interna y no recibe GEMINI_API_KEY.
- **Alternativas descartadas:** Una sola imagen con todo: la interfaz heredaría el acceso a la clave y no se podría reconstruir por separado.
- **Costo:** Hay dos imágenes que mantener y la interfaz debe esperar a que la API esté sana para arrancar.

## D-06 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento escrito a mano se desactualiza sin que nadie lo note.
- **Decisión:** docs/api.md se genera ejecutando ejemplos contra el servicio, y python generar_api_md.py --comprobar avisa si está viejo.
- **Alternativas descartadas:** Escribirlo a mano. Usar solo /docs de FastAPI, que no muestra las respuestas reales de cada caso.
- **Costo:** Cada operación nueva exige al menos un ejemplo en ejemplos_api.py y volver a generar el documento.

## D-07 Pausa de revisión humana ante AMARILLO

- **Estado:** vigente
- **Contexto:** Un indicador en AMARILLO es un caso dudoso que no conviene aprobar de forma automática.
- **Decisión:** La evaluación queda en revision_humana_pendiente hasta que un revisor la aprueba o la rechaza con una justificación.
- **Alternativas descartadas:** Aprobar solo por ratios ignora la alerta. Rechazar todo AMARILLO descartaría casos que un analista puede aceptar con condiciones.
- **Costo:** El caso no se cierra sin una persona, y las evaluaciones se guardan en memoria: se pierden al reiniciar el servicio.
