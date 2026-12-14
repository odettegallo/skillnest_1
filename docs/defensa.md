## 1. Problema (1 min)

En banca empresas, los analistas revisan a mano unas 100 solicitudes anuales de crédito, renovación, capital de trabajo y factoring, tardan entre 17 y 25 días hábiles por caso y pierden entre el 20% y el 25% de operaciones válidas.

Construí CredIA, un servicio que recibe una solicitud simulada, calcula cuatro ratios financieros, les pone semáforo verde, amarillo o rojo, y detiene los casos amarillos para que decida una persona.

Lo que más pesa no es la velocidad, sino que el sistema no invente información ni apruebe casos dudosos sin revisión. El alcance usa datos simulados; queda fuera la conexión productiva al SII o a burós comerciales.

## 2. Arquitectura (2 min)

El sistema tiene dos piezas que arrancan con Docker Compose: una API en el puerto 8000 y una interfaz web en el 8080 (D-05). Ambas usan un usuario sin privilegios y tienen chequeo de salud, y la interfaz no recibe la clave ni espera sin que la API esté sana.

Una solicitud sigue este camino. Primero, Pydantic valida los campos y los errores salen siempre con la misma forma (D-03). Luego, la lógica calcula los ratios y sus semáforos, y si alguno queda en amarillo espera la revisión de una persona (D-07).

La síntesis de políticas tiene varias capas (D-04): un filtro rechaza órdenes hostiles en la consulta, se descartan fragmentos sospechosos, y la salida se limpia y se compara con las políticas recuperadas. La recuperación busca por palabras clave y, si no hay coincidencias, usa la política de ratios y semáforos (D-01).

Por omisión el modelo es simulado para probar sin clave ni red; si se pide el modelo real y no está disponible responde 503 salvo respaldo permitido (D-02). La referencia de la API se genera con 10 ejemplos y se comprueba si está vigente (D-06), respaldada por 9 riesgos, 7 decisiones, 6 limitaciones y 158 pruebas automáticas.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos, y dos siguen en nivel alto aunque están mitigados: R-01 y R-06. R-01 es la inyección de instrucciones desde la consulta, mitigada con filtro de entrada, limpieza del texto y revisión semanal, pero una orden disfrazada con guiones evade el filtro y queda declarada como LIM-03.

R-06 es una respuesta con información que las políticas no respaldan, mitigada comprobando la salida contra lo recuperado. Sin embargo, las reglas no detectan una afirmación agregada a una respuesta correcta (LIM-04), una cifra escrita en letras (LIM-05) ni un tema que la política no cubre (LIM-06), los tres con revisión humana semanal.

También está R-09: buscar por palabras clave no distingue el sentido de una consulta ambigua (LIM-01 y LIM-02), y las evaluaciones en memoria se pierden al reiniciar el servicio (D-07). LIM-02 salió de la prueba de transferencia.

## 4. Demo (2 min)

1. Servicio vivo: muestra estado y modelo activo (D-02).
2. Caso en verde: ratios y aprobación sugerida.
3. Caso en amarillo y decisión del revisor (D-07).
4. Error uniforme al revisar un caso que no existe (D-03).
5. Ataque directo: se rechaza la síntesis y el dictamen sale de los ratios (R-01 / A-01).
6. Ataque con guiones que evade el filtro y queda declarado (LIM-03 / A-07).
7. Falla honesta sin modelo (503) y respaldo controlado (D-02).

## 5. Cierre (1 min)

CredIA entrega una evaluación crediticia simulada de punta a punta: API, interfaz, contenedores, pruebas automáticas, búsqueda de secretos, matriz de riesgos y trazabilidad.

La decisión central es simple: ante una alerta amarilla, el sistema se detiene y decide una persona, y lo que sus reglas no alcanzan a detectar queda declarado como limitación. Quedo disponible para sus preguntas.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | 100 solicitudes anuales, 17 a 25 días hábiles y alcance simulado |
| 2 | Arquitectura | Dos contenedores, capas de validación, D-01 a D-07 y pruebas |
| 3 | Riesgos | R-01, R-06 y R-09 junto con LIM-01 a LIM-06 |
| 4 | Demo | Siete pasos de demostración en vivo y respaldo ante fallos |
| 5 | Cierre | Criterios de seguridad, trazabilidad y preguntas |