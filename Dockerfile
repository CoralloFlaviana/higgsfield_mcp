FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN useradd --create-home --shell /usr/sbin/nologin appuser

COPY pyproject.toml README.md requirements.txt ./
COPY src ./src

RUN pip install --upgrade pip \
    && pip install .

USER appuser

EXPOSE 8000

CMD ["higgsfield-mcp"]
