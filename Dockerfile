FROM python:3.12-slim

LABEL authors="mathieu"
LABEL vendor="mpp"
LABEL lang="python"
LABEL name="web-scrapping-fp"
LABEL version="0.1.0"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium chromium-driver \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY pyproject.toml README.md ./
COPY src/ src/

RUN uv pip install --system --no-cache .

COPY bin/entrypoint.sh .
RUN chmod +x entrypoint.sh

ENTRYPOINT ["./entrypoint.sh"]