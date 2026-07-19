FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN pip install uv

RUN --mount=type=secret,id=github_token \
    TOKEN="$(cat /run/secrets/github_token)" && \
    git config --global url."https://fmcintyrehta:${TOKEN}@github.com/".insteadOf "https://github.com/" && \
    uv sync && \
    git config --global --unset-all url."https://fmcintyrehta:${TOKEN}@github.com/".insteadOf

ENV PORT=8500
ENV TEMPLATES_DIR=/app/src/api/templates

EXPOSE 8500 8501

CMD ["sh", "-c", "exec /app/.venv/bin/uvicorn src.api.main:app --port ${PORT:-8500} --host 0.0.0.0" ] 
# CMD ["sh", "-c", "exec /app/.venv/bin/fastapi run app.py --port ${PORT:-8080} --host 0.0.0.0"]