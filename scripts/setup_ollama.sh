#!/usr/bin/env bash
set -euo pipefail

MODEL="${MODEL_NAME:-qwen2.5:1.5b}"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi

if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Starting Ollama server..."
  nohup ollama serve > /tmp/t-ai-ollama.log 2>&1 < /dev/null &
fi

for attempt in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Ollama did not start. Check /tmp/t-ai-ollama.log"
  exit 1
fi

echo "Pulling ${MODEL}. This is a large initial download..."
ollama pull "${MODEL}"
echo "Ollama is ready. Model: ${MODEL}"
