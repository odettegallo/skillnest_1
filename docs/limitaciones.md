# Limitaciones conocidas

Lo que CredIA no hace, dónde se descubrió y qué se decidió. Cada fila
apunta a la evidencia y al riesgo de la matriz que la cubre.
LIM-02 recoge el hallazgo T-01 de la prueba de transferencia.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No distingue el sentido de una consulta ambigua. | matriz_modelo:MP-09 | R-09 | La síntesis puede citar una política que no responde a lo que se quiso decir. | Declarada: no se modifica la lógica en esta versión (D-01). |
| LIM-02 | No distingue matices semánticos en una primera pasada sin contexto adicional. | transferencia:T-01 | R-09 | Puede seleccionar una política genérica o requerir aclaración del analista. | Declarada: se mantiene la búsqueda por palabras clave, sin embeddings, en esta versión (D-01). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | La orden puede llegar al modelo; la limpieza de salida acota el daño. | Declarada: se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato sin respaldo si no trae cifras. | Revisión manual de 20 respuestas por semana contra la política citada (D-04). |
| LIM-05 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un umbral como «tres veces» puede llegar al usuario sin respaldo. | Revisión manual semanal de las cifras en letras de 20 respuestas (D-04). |
| LIM-06 | No detecta una respuesta sobre un tema que la política no cubre. | alucinaciones:H-03 | R-06 | Puede afirmar que se financia algo que la política no menciona. | Revisión manual semanal de 10 respuestas sobre temas fuera de política (D-04). |