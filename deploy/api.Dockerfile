FROM python:3.12-alpine@sha256:3ed2b2d6f92e4b4fce1ae0ea0e6759f05799626387ec288962e947565ab7d3dc
RUN apk upgrade --no-cache busybox busybox-binsh ssl_client sqlite-libs
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements-backend.txt .
RUN python -m pip install --only-binary=:all: --no-cache-dir -r requirements-backend.txt && python -m pip check
COPY backend backend
COPY alembic.ini .
USER 10001:10001
HEALTHCHECK --interval=30s --timeout=4s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live',timeout=2)"]
CMD ["python","-m","uvicorn","backend.main:create_app","--factory","--host","127.0.0.1","--no-access-log","--no-proxy-headers"]
