FROM python:3.11.15-slim

COPY --from=ghcr.io/astral-sh/uv:0.9.16 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./

RUN uv sync --locked --no-default-groups --no-cache

ENV PATH="/app/.venv/bin:$PATH"

COPY app/ app/

COPY alembic/ alembic/
COPY alembic.ini .

COPY artifacts/model.joblib artifacts/model.joblib

RUN useradd --create-home appuser

USER appuser

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]