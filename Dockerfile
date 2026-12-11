FROM ghcr.io/astral-sh/uv:0.13.13 AS uv
FROM python:3.15.2-slim

WORKDIR /app
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml uv.lock ./
RUN --mount=type=bind,from=uv,source=/uv,target=/usr/local/bin/uv \
    uv sync --locked --no-dev --python /usr/local/bin/python

COPY app/ ./app/
RUN mkdir -p /data && chown 10001:10001 /data
ENV ASKCV_DB_PATH=/data/askcv.sqlite3
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
