#!/usr/bin/env bash

set -euo pipefail

MODEL_NAME="qwen2.5:0.5b"
OLLAMA_HOST_VALUE="0.0.0.0:11434"

export OLLAMA_HOST="${OLLAMA_HOST:-$OLLAMA_HOST_VALUE}"

wait_for_ollama() {
  local retries=60
  local delay_seconds=2

  for ((i=1; i<=retries; i++)); do
    if curl -sSf "http://127.0.0.1:11434/api/tags" >/dev/null 2>&1; then
      return 0
    fi
    sleep "$delay_seconds"
  done

  echo "Ollama did not become ready in time." >&2
  return 1
}

start_ollama() {
  ollama serve >/tmp/ollama.log 2>&1 &
  OLLAMA_PID=$!
  export OLLAMA_PID
}

pull_model_if_needed() {
  if ! ollama list | grep -q "$MODEL_NAME"; then
    echo "Pulling model $MODEL_NAME..."
    ollama pull "$MODEL_NAME"
  fi
}

start_fastapi() {
  exec uvicorn app.main:app --host 0.0.0.0 --port 8000
}

main() {
  start_ollama
  wait_for_ollama
  pull_model_if_needed
  start_fastapi
}

main
