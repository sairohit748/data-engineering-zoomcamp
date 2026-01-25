FROM python:3.13.11-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /app

ENV PATH="/app/.venv/bin:$PATH"


COPY pyproject.toml uv.lock pipeline_notebook.py .python-version ./

RUN uv sync --locked

ENTRYPOINT ["uv", "run", "python", "pipeline_notebook.py"]