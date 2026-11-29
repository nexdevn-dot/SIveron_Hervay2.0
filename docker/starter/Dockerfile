# Build from the repository root using docker/starter/compose.yaml.
FROM node:22-bookworm-slim AS codex
RUN npm install --prefix /opt/codex --no-audit --no-fund --save-exact @openai/codex@0.159.3

FROM python:3.12.15-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PATH=/app/.venv/bin:/opt/codex/node_modules/.bin:/usr/local/bin:/usr/bin:/bin \
    HOME=/state/home PYTHONPATH=/app
WORKDIR /app
COPY requirements-dev.lock /app/requirements-dev.lock
RUN python -m venv /app/.venv \
    && /app/.venv/bin/pip install -r /app/requirements-dev.lock \
    && /app/.venv/bin/python -m playwright install --with-deps chromium \
    && rm -rf /var/lib/apt/lists/*
COPY --from=codex /usr/local/bin/node /usr/local/bin/node
COPY --from=codex /opt/codex /opt/codex
RUN codex --version | grep -Fx 'codex-cli 0.159.3' \
    && useradd --create-home --uid 1000 siveron \
    && mkdir -p /state/home /state/data \
    && chown -R siveron:siveron /state /app /ms-playwright
COPY --chown=siveron:siveron harvey /app/harvey
COPY --chown=siveron:siveron prompts /app/prompts
COPY --chown=siveron:siveron skills /app/default-skills
COPY --chown=siveron:siveron config/development.yaml /app/config/development.yaml
COPY --chown=siveron:siveron docker/starter/bootstrap.py /app/container-bootstrap.py
USER siveron
EXPOSE 5555
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD ["/app/.venv/bin/python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5555/', timeout=3).close()"]
ENTRYPOINT ["/app/.venv/bin/python", "/app/container-bootstrap.py"]
CMD ["dashboard", "--host", "0.0.0.0", "--port", "5555"]
