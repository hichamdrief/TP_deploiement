FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements-api.txt .
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r requirements-api.txt

FROM python:3.12-slim
WORKDIR /app
ENV MODEL_PATH=/models/sentiment.joblib
RUN useradd --create-home --uid 10001 appuser
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=builder /opt/venv /opt/venv
COPY api ./api
COPY sentiment_app ./sentiment_app
USER appuser
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=2).close()"]
CMD ["sh", "-c", "exec python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --log-level \"${LOG_LEVEL:-info}\""]
