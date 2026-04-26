FROM node:22-alpine AS frontend-builder

WORKDIR /frontend

COPY front/package*.json ./
RUN npm ci

COPY front/ ./
RUN npm run build

FROM nginx:alpine AS frontend

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=frontend-builder /frontend/dist /usr/share/nginx/html

FROM python:3.11-slim AS backend

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.7.13 /uv /uvx /bin/

COPY app/pyproject.toml app/uv.lock ./
RUN uv sync --locked --no-dev

COPY app/ ./app/
COPY data/ ./data/

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
