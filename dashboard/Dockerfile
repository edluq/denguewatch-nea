# ==========================================
# DengueWatch NEA - Dashboard (Streamlit)
# ==========================================
# Se construye desde la raíz del repo:
#   docker compose --profile dashboard up -d --build
#
# Los datos (data/) y el .env NO se copian a la imagen:
# los datos se montan como volumen de solo lectura y las variables las pasa docker compose.

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 1) Dependencias primero: si solo cambia el código, Docker reutiliza esta capa y el build es rápido
COPY requirements/base.txt requirements/dashboard.txt requirements/
RUN pip install -r requirements/dashboard.txt

# 2) Código y configuración del dashboard (tipografías incluidas en dashboard/static)
COPY dashboard/ dashboard/
COPY .streamlit/ .streamlit/

# 3) Usuario sin privilegios: si alguien vulnerara la app, no tendría permisos de root en el contenedor
RUN useradd --create-home --uid 10001 dashboard
USER dashboard

EXPOSE 8501

# Docker marca el contenedor como "unhealthy" si Streamlit deja de responder
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4)" || exit 1

CMD ["streamlit", "run", "dashboard/app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
