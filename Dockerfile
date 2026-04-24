FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3 \
        python3-pip \
        curl \
        zstd \
        ca-certificates \
        gnupg \
    && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
        if curl -fsSL --retry 8 --retry-all-errors --retry-delay 2 https://ollama.com/install.sh | sh; then \
            break; \
        fi; \
        echo "Ollama install failed (attempt ${attempt}/5), retrying..."; \
        if [ "${attempt}" -eq 5 ]; then exit 1; fi; \
    done; \
    ollama --version

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN python3 -m pip install --no-cache-dir --upgrade pip \
    && python3 -m pip install --no-cache-dir -r /app/requirements.txt

COPY app /app/app
COPY docker/entrypoint.sh /app/docker/entrypoint.sh
RUN chmod +x /app/docker/entrypoint.sh

EXPOSE 8000 11434

ENTRYPOINT ["/app/docker/entrypoint.sh"]
