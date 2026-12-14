## 1. Problema (1 min)

En banca empresas, los analistas revisan a mano unas 100 solicitudes anuales de crédito, renovación, capital de trabajo y factoring, tardan entre 17 y 25 días hábiles y pierden entre el 20% y el 25% de operaciones válidas.

Construí CredIA, un servicio con FastAPI y pydantic que evalúa solicitudes simuladas, calcula cuatro ratios financieros, asigna semáforos verde, amarillo o rojo y pausa los casos amarillos para revisión humana.

Lo que más pesa no es la velocidad, sino no inventar ni aprobar casos dudosos sin revisión. El alcance usa datos simulados; queda fuera la conexión productiva en tiempo real al SII o burós comerciales.

## 2. Arquitectura (2 min)

El sistema separa la interfaz web en el puerto 8080 y la API en FastAPI con uvicorn en el puerto 8000 mediante Docker Compose, ambos con usuario sin privilegios y chequeo de salud (D-05). La interfaz no recibe la clave del modelo y espera a que la API esté sana.

Una solicitud recorre capas con esquemas pydantic y guardias de contrato (D-03). Primero pasa por defensa en capas contra órdenes hostiles y respuestas sin respaldo (D-04). Luego la recuperación por palabras clave busca políticas sin embeddings en el servicio, o usa la de ratios y semáforos si no hay coincidencia (D-01). Después el cálculo de ratios y semáforos deja cualquier alerta amarilla en revisión humana pendiente (D-07).

Por omisión opera en modo simulado; si se pide el modelo real sin disponibilidad responde 503 salvo con respaldo permitido, y la salud informa qué modelo atiende (D-02). La documentación de la API se genera con ejemplos y se comprueba si está vigente (D-06). El respaldo incluye 148 pruebas automáticas, 9 riesgos, 7 decisiones y 5 limitaciones documentadas.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos, y los dos con mayor residual son R-01 y R-06. R-01 es la inyección de instrucciones desde la consulta, mitigada con filtro de entrada, sanitización y revisión semanal, pero LIM-03 muestra que una orden disfrazada con guiones evade el filtro de entrada (D-04).

R-06 es una respuesta con un dato que las políticas no respaldan, mitigada con comprobación de fundamentación y revisión humana semanal, pero LIM-04, LIM-05 y LIM-06 cubren afirmaciones agregadas, cifras en letras y temas fuera de política que las reglas no detectan solas.

También está R-09: buscar por palabras clave no distingue el sentido de consultas ambiguas (LIM-01), y las evaluaciones en memoria se pierden al reiniciar (D-07).

## 4. Demostración en vivo (2 min)

- Servicio vivo (`GET /salud`)
- Caso válido con cálculo de ratios y semáforos
- Pausa por alerta amarilla (`revision_humana_pendiente`)
- Cierre mediante revisión humana
- Error uniforme (`codigo`, `mensaje`, `campos`)
- Caso de seguridad o limitación declarada
- Falla controlada sin modelo y Plan B con respaldo del último ensayo

## 5. Cierre (1 min)

CredIA entrega una evaluación crediticia simulada de punta a punta, con pruebas, control de secretos, matriz de riesgos y trazabilidad. Ante una alerta amarilla, ambigüedad o falta de respaldo, el sistema se detiene o declara su limitación en vez de inventar. Quedo disponible para preguntas.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | Costo manual actual y alcance simulado |
| 2 | Arquitectura | Dos contenedores Docker, FastAPI y flujo por capas |
| 3 | Riesgos | R-01, R-06, R-09 y limitaciones LIM-01 a LIM-06 |
| 4 | Demo | Siete pasos de verificación y Plan B |
| 5 | Cierre | Criterios de seguridad, trazabilidad y preguntas |