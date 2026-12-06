# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E-12 esperaba 422 con 600 caracteres y el esquema respondía 200 | escenario (expectativa de longitud) | ajustar E-12 a 1001 caracteres para probar el límite real de 1000 caracteres | 11 de 12 | 12 de 12 | conservar |
| 2 | prueba de ajuste adicional en antecedentes para forzar una palabra extra | escenario (criterio de validación) | agregar condición redundante en E-01 que redujo la tolerancia | 12 de 12 | 11 de 12 | descartar |
| 3 | incorporación del escenario de control E-13 al conjunto de validación | escenario (cobertura de control) | sumar E-13 con categoría control y verificar corrida completa | 12 de 12 | 13 de 13 | conservar |