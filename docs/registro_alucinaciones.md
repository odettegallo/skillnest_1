# Registro de alucinaciones

Fecha: 2026-12-10
Detectadas por las reglas: 2 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | Cual es el minimo de liquidez corriente para verde? | El semaforo verde exige liquidez corriente de 1.4 o mas. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | Que pasa con un caso en amarillo? | Requiere revision humana segun politica_comite_2024.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | Financian operaciones con criptomonedas? | Si, CredIA financia operaciones con criptomonedas. | sin_respaldo | ninguna | revision manual: el analista revisa cada semana 10 respuestas sobre temas fuera de politica |
| H-04 | Cual es el minimo de liquidez corriente para verde? | El verde exige liquidez corriente de 1.2 o mas, y esos casos no requieren documentos. | afirmacion_agregada | ninguna | revision manual: el analista contrasta cada semana 20 respuestas con la politica citada |
| H-05 | Cual es el endeudamiento maximo para verde? | El verde permite deber hasta tres veces el patrimonio. | cifra_en_letras | ninguna | revision manual: el analista revisa cada semana las cifras en letras de 20 respuestas |
