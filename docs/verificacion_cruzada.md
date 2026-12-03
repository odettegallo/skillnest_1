# Verificación cruzada del despliegue

Revisor: Odette Gallo (autoevaluación; no hay un segundo revisor disponible)
Repositorio revisado: plantilla-repositorio-base (rama <rama>)
Fecha: <YYYY-MM-DD>
Se siguió únicamente: README.md

> **Limitación:** al ser una autoevaluación, el revisor conoce pasos implícitos que un tercero no conocería. Para compensarlo, la revisión se hace desde un clon limpio en una carpeta nueva, sin reutilizar `venv`, `.env` ni imágenes del proyecto de trabajo, y se anota como hallazgo cualquier paso que haya sido necesario y no esté escrito en el `README.md`.

## Preparación del entorno de revisión

1. Clonar el repositorio en una carpeta nueva, fuera del proyecto de trabajo.
2. No copiar `venv`, `.env` ni archivos locales; todo debe salir del repositorio.
3. Detener el stack del proyecto de trabajo (`docker compose down`) para evitar conflictos de puertos (`8000` y `8080`).
4. Opcional: eliminar las imágenes locales (`credia-servicio:0.3`, `credia/api:0.3`, `credia/interfaz:0.1`) para forzar una construcción desde cero.

## Resultado por criterio

* VC-1 (clon limpio): <PASA/FALLA> - <evidencia concreta>
* VC-2 (configuración documentada): <PASA/FALLA> - <evidencia concreta>
* VC-3 (arranque con un comando): <PASA/FALLA> - <evidencia concreta>
* VC-4 (servicios sanos y alcanzables): <PASA/FALLA> - <evidencia concreta>
* VC-5 (comportamiento verificable): <PASA/FALLA> - <evidencia concreta>
* VC-6 (sin secretos y apagado limpio): <PASA/FALLA> - <evidencia concreta>

### Comandos de referencia por criterio

Son los comandos que el `README.md` indica para cada criterio; la evidencia debe ser la salida real obtenida en el clon limpio.

| Criterio | Comando del README |
|---|---|
| VC-1 | `git clone <url-de-tu-repositorio>` y `cd plantilla-repositorio-base` |
| VC-2 | `cp .env.example .env` (o `Copy-Item` en PowerShell) y completar `GEMINI_API_KEY` |
| VC-3 | `docker compose up -d --build --wait` |
| VC-4 | `docker compose ps` (ambos `healthy`), `GET http://127.0.0.1:8000/salud` y `http://127.0.0.1:8080` |
| VC-5 | `python verificar_stack.py` (7 de 7) y 14 de 14 casos en la API |
| VC-6 | `python buscar_secretos.py credia-servicio:0.3` (5 de 5) y `docker compose down` sin contenedores restantes |

## Hallazgos

* Hallazgo 1 (<VC-X>): <descripción del atasco u omisión con comando y salida observada>.
  Decisión: <aceptado / rechazado / aplazado> - <motivo y acción tomada>.
