# Diario de friccion

Proyecto seguido: plantilla-repositorio-base (CredIA) en clon limpio.
Cada fila registra un punto de friccion al intentar instalar, arrancar o comprobar el proyecto sin adivinar.

| Nº | Qué pasó | Qué faltaba | Sección |
|---|---|---|---|
| 1 | Al abrir la carpeta se ven decenas de archivos y carpetas sin saber cuáles son el núcleo del servicio o las pruebas | Resumen claro de qué hace el servicio y cuáles son sus rutas principales | Descripción |
| 2 | No quedaba claro qué endpoints expone la API ni cómo opera la evaluación con revisión humana | Detalle breve de las operaciones del servicio y qué cubre cada flujo | Descripción |
| 3 | No era evidente qué versión de Python, Docker o puertos se requerían antes de empezar | Prerrequisitos de entorno, versión de Python y puertos libres | Requisitos |
| 4 | Al crear un entorno nuevo y correr pytest falló por falta de dependencias de desarrollo | Indicación explícita de instalar requirements-dev.txt para pruebas y desarrollo | Instalación |
| 5 | Había varios archivos requirements y no estaba claro cuál usar para ejecutar el servicio vs pruebas | Diferencia clara entre requirements.txt y requirements-dev.txt y el orden de comandos | Instalación |
| 6 | El archivo .env.example estaba oculto en el listado normal y no se detallaba cada variable | Lista de variables de entorno, si son secreto o configuración y su valor por omisión | Configuración |
| 7 | Se dudaba sobre cómo levantar el servicio rápido sin Docker vs con Docker Compose y en qué URLs queda | Comandos exactos de arranque desde la raíz y direcciones de la API, docs e interfaz | Cómo arrancar |
| 8 | Al consultar /salud o revisar la salida no estaba claro qué respuesta indicaba un estado sano | Resultado concreto esperado al comprobar /salud y el estado del stack | Cómo comprobar |
| 9 | Había varios scripts verificar_*.py y matrices sin saber cuál correr para validar el servicio | Comando principal de pruebas y qué verifica cada suite | Pruebas |
| 10 | Tras probar contenedores no quedaba claro cómo apagarlos y limpiar el entorno | Comando para detener y limpiar contenedores o el stack | Cómo detener |
| 11 | Con el puerto 8000 ocupado por otro proceso uvicorn falló con address already in use | Síntoma, causa probable y cómo liberar o cambiar el puerto | Problemas frecuentes |
| 12 | No quedaba claro por qué se usa recuperación por palabras clave ni qué implica el modo simulado | Decisión técnica en tres líneas (qué se decidió, por qué y qué cuesta) | Decisiones |
| 13 | El modo simulado o la revisión humana en AMARILLO podían parecer fallos si no se advertían de entrada | Declaración explícita de limitaciones conocidas y dónde se documentan | Limitaciones |
| 14 | Costaba ubicar dónde vive cada pieza (servicio, src, tests, docs, interfaz) | Mapa breve de carpetas y archivos clave del repositorio | Estructura |