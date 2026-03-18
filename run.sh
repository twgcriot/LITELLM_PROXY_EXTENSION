#!/bin/bash
# Run LiteLLM proxy with Swagger disabled (avoids openapi.json 500 error)
# Loads Prisma AIRS credentials from cursor.env
cd "$(dirname "$0")"
if [ -f cursor.env ]; then
  set -a
  source cursor.env
  set +a
fi
source venv/bin/activate
NO_DOCS=True litellm --config config.yaml --port 4000
