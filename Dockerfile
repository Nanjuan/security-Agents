FROM python:3.11-slim-bookworm

WORKDIR /app

COPY pyproject.toml README.md ./
COPY app ./app
COPY config ./config

RUN pip install --no-cache-dir -e .

ENV MCP_TRANSPORT=stdio
ENV STORAGE_ROOT=/app/storage
ENV CONFIG_ROOT=/app/config
ENV DOCKER_RUNNER_SIMULATE=true

VOLUME ["/app/storage", "/app/config"]

CMD ["python", "-m", "app.mcp_stdio_server"]
