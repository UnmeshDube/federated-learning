FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/ .
RUN npm ci && npm run build
FROM python:3.14-slim
WORKDIR /app
COPY pyproject.toml .
RUN python -c "import tomllib; print(*tomllib.load(open('pyproject.toml','rb'))['project']['dependencies'],sep=chr(10))" > /tmp/deps && pip install --no-cache-dir -r /tmp/deps
COPY analytics analytics
COPY backend backend
COPY hospital hospital
COPY federation federation
COPY ml ml
COPY --from=web /web/dist frontend/dist
ENV DEMO_CONTAINER=1
CMD ["python","-m","backend.main"]
