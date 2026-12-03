FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py interfaz/main.py

# Usuario sin privilegios (mismo UID que la imagen de la API)
RUN useradd --system --uid 10001 --no-create-home app
USER app

# La imagen slim no trae curl: se consulta GET /salud con la libreria estandar.
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/salud', timeout=2)"]

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8080"]