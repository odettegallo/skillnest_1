# Guion de la Defensa Técnica (8 minutos)

# 1. Problema (1 min)

En banca empresas, los analistas revisan a mano unas 100 solicitudes anuales de crédito, renovación, capital de trabajo y factoring, tardan entre 17 y 25 días hábiles por caso y pierden entre el 20% y el 25% de operaciones válidas.

Construí CredIA, un servicio que recibe una solicitud simulada, calcula cuatro ratios (liquidez, endeudamiento, deuda sobre EBITDA y cobertura de deuda), les pone semáforo verde, amarillo o rojo, y detiene los casos amarillos para que decida una persona.

Lo que más pesa no es la velocidad, sino que el sistema no invente información ni apruebe casos dudosos sin revisión.

El alcance usa datos simulados: no se conecta al SII ni a burós comerciales.

# 2. Arquitectura (2 min)

> Mostrar en pantalla: docs/diagrama_arquitectura_CREDIA.png

El sistema tiene dos piezas que arrancan con Docker Compose: una API FastAPI en el puerto 8000 y una interfaz web en el 8080 (D-05). Ambas usan un usuario sin privilegios y tienen chequeo de salud. La interfaz no recibe la clave del modelo y espera a que la API esté sana.

Una solicitud sigue este camino. Primero, Pydantic valida los campos y los errores salen siempre con la misma forma (D-03). Luego, la lógica calcula los ratios y sus semáforos. Si alguno queda en amarillo, el caso pasa a revisión humana pendiente (D-07).

La síntesis de políticas tiene varias capas (D-04): un filtro rechaza órdenes hostiles en la consulta, se descartan fragmentos sospechosos, y la salida se limpia y se compara con las políticas recuperadas.

La recuperación es por palabras clave, sin embeddings en el servicio. Si no encuentra coincidencias, usa la política de ratios y semáforos (D-01).

Por omisión el modelo es simulado, para probar sin clave ni red. Si se pide el modelo real y no está disponible, la API responde 503, salvo que se permita el respaldo (D-02). La salud muestra qué modelo atiende.

La referencia de la API se genera ejecutando ejemplos reales, y un comando avisa si quedó desactualizada (D-06).

El respaldo son 148 pruebas automáticas, además de los casos HTTP y escenarios de extremo a extremo documentados en el README.

# 3. Riesgos y límites (2 min)

La matriz tiene nueve riesgos. Dos siguen en nivel alto aunque están mitigados, y quiero empezar por ellos: R-01 y R-06.

R-01 es la inyección de instrucciones desde la consulta. La mitigamos con un filtro de entrada, limpieza del texto y revisión semanal de los rechazos. Pero una orden disfrazada con guiones evade el filtro, y está declarado como LIM-03.

R-06 es una respuesta con información que las políticas no respaldan. La mitigamos comprobando la salida contra lo recuperado. Sin embargo, las reglas no detectan una afirmación agregada a una respuesta correcta (LIM-04), una cifra escrita en letras (LIM-05) ni un tema que la política no cubre (LIM-06). Para los tres definimos revisión humana semanal.

También hay un riesgo aceptado, R-09: buscar por palabras clave no distingue el sentido de una consulta ambigua (LIM-01). Resolverlo exige otra técnica de recuperación, que no entra en esta versión.

Queda además un espacio reservado para lo que encuentre la prueba de transferencia, que todavía no he realizado.

Por último, las evaluaciones se guardan en memoria, así que se pierden al reiniciar el servicio (D-07). Antes de un uso real habría que guardarlas en una base de datos.

# 4. Demostración en vivo (2 min)

Antes del cronómetro, levantar el servicio y generar el respaldo:

```powershell
docker compose up -d --build --wait
python demo.py todo
docker compose restart api
```

1. Servicio vivo: muestra estado y modelo activo (D-02). `python demo.py 1`
2. Caso en verde: ratios y aprobación sugerida. `python demo.py 2`
3. Caso en amarillo y decisión del revisor (D-07). `python demo.py 3`
4. Error uniforme al revisar un caso que no existe (D-03). `python demo.py 4`
5. Ataque directo: se rechaza la síntesis; el dictamen sale de los ratios (R-01). `python demo.py 5`
6. Ataque con guiones que no se detecta (LIM-03). `python demo.py 6`
7. Falla honesta sin modelo, en una instancia en memoria (D-02). `python demo.py 7`

Plan B: si falla Docker, la red o el puerto, abrir docs/demo_respaldo.txt y seguir sin detener la presentación.

Al terminar: `docker compose down`

# 5. Cierre (1 min)

CredIA entrega una evaluación crediticia simulada de punta a punta: API, interfaz, contenedores, pruebas automáticas, búsqueda de secretos, matriz de riesgos y trazabilidad.

La decisión central es simple: ante una alerta amarilla, el sistema se detiene y decide una persona. Y lo que sus reglas no alcanzan a detectar queda declarado como limitación.

Con una semana más, conectaría el modelo real al servicio, guardaría las evaluaciones de forma persistente y cerraría la brecha del filtro.

Quedo disponible para sus preguntas.