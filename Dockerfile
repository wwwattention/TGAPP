# API, bot and background jobs share one image: they differ only in the command.
FROM python:3.13-slim AS server
RUN pip install --no-cache-dir "uv>=0.11,<0.12"
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache
COPY backend backend
COPY bot bot
RUN DJANGO_DEBUG=1 python backend/manage.py collectstatic --noinput
RUN useradd -m app && install -d -o app /data
USER app
WORKDIR /app/backend

FROM node:24-slim AS frontend
WORKDIR /app
COPY frontend/package.json frontend/yarn.lock ./
RUN yarn install --frozen-lockfile
COPY frontend .

FROM frontend AS build
RUN yarn build

FROM caddy:2-alpine AS web
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist /srv
