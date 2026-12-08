# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
| --- | --- |
| Fecha (UTC) | 2026-12-08 00:21:13 |
| Commit del código | 94770ac (con cambios sin confirmar) |
| Python | 3.14.0 |
| Imágenes | credia/api:0.3 (healthy), credia/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
| --- | --- | --- |
| Interfaz web | real | contenedor interfaz (puerto 8080, consume API_URL) |
| API CredIA | real | contenedor api (FastAPI, puerto 8000) |
| Motor de reglas y ratios | simulado | cálculo determinista en memoria (servicio/logica.py) |
| Modelo generativo | simulado | evaluación simulada sin dependencia de red externa ni clave |
| Datos de evaluación | simulado | casos y finanzas en memoria (escenarios.py / logica.py) |

## Resultados

- Escenarios: 13 de 13 cumplidos (por la interfaz).
- Pruebas automáticas: 71 pasan, 0 fallan.
- Ajustes: 3 iteraciones, 2 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
| --- | --- | --- |
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Al levantar ambos contenedores (`credia/api:0.3` y `credia/interfaz:0.1`) y esperar a que superaran sus comprobaciones de salud (`healthy`), la integración entre la interfaz web y la API respondió de forma estable de punta a punta: los 13 escenarios de validación y las 71 pruebas automáticas pasaron sin errores, manteniendo el flujo esperado tanto en casos válidos como en pausas por revisión humana y validaciones de entrada (422). Además, el filtro de seguridad confirmó que la salida generada no expone secretos ni credenciales.

## Qué no se probó

No se probó la generación de respuestas con un modelo generativo real ni con recuperación activa sobre un `vectorstore` externo con clave API, ya que la corrida operó con el motor determinista y el modelo simulado en memoria; tampoco se evaluó concurrencia alta ni persistencia tras reiniciar o eliminar los contenedores.

## Siguiente paso

Confirmar en Git los cambios pendientes del repositorio (`git status`) para dejar trazabilidad limpia del commit y ejecutar una corrida de verificación con `GEMINI_API_KEY` y el índice vectorial activo en un entorno controlado.