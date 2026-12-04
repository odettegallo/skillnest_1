# Verificación cruzada del despliegue

Revisor: Odette Gallo (autoevaluación; no hay un segundo revisor disponible)
Repositorio revisado: credia (rama main)
Fecha: 2026-12-03
Se siguió únicamente: README.md

> **Limitación:** al ser una autoevaluación, el revisor conoce pasos implícitos que un tercero no conocería. Para compensarlo, la revisión se hace desde un clon limpio en una carpeta nueva, sin reutilizar `venv`, `.env` ni imágenes del proyecto de trabajo, y se anota como hallazgo cualquier paso que haya sido necesario y no esté escrito en el `README.md`.

## Preparación del entorno de revisión

1. Clonar el repositorio en una carpeta nueva, fuera del proyecto de trabajo.
2. No copiar `venv`, `.env` ni archivos locales; todo debe salir del repositorio.
3. Detener el stack del proyecto de trabajo (`docker compose down`) para evitar conflictos de puertos (`8000` y `8080`).
4. Opcional: eliminar las imágenes locales (`credia/api:0.3`, `credia/interfaz:0.1`) para forzar una construcción desde cero.

## Resultado por criterio

- VC-1 (clon limpio): PASA - clonado desde cero en una carpeta nueva limpia (`git clone` y entrada al directorio del proyecto) sin arrastrar archivos ni contenedores previos
- VC-2 (configuración documentada): PASA - `.env.example` documenta `GEMINI_API_KEY` y `ENTORNO`; se copió a `.env` siguiendo el `README.md` y el stack cargó las variables correctamente
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build --wait` levantó los servicios `api` e `interfaz` desde cero sin errores
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró `api` e `interfaz` en `healthy`; `GET http://127.0.0.1:8000/salud` respondió `ok` (`modelo: configurado`) y la interfaz respondió en `http://127.0.0.1:8080`
- VC-5 (comportamiento verificable): PASA - `python verificar_stack.py` cumplió `7 de 7 comprobaciones cumplidas` y `14 de 14 casos en la API`
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py credia/api:0.3` cumplió `5 de 5 comprobaciones cumplidas` y `docker compose down` apagó el stack sin dejar contenedores del proyecto

## Hallazgos

Sin hallazgos