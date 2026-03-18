#!/bin/bash
# Shutdown LiteLLM proxy and web UI servers

echo "Shutting down servers..."

# Kill LiteLLM proxy (port 4000)
if pkill -f "litellm --config config.yaml" 2>/dev/null || pkill -f "litellm" 2>/dev/null; then
  echo "  LiteLLM proxy stopped"
else
  echo "  LiteLLM proxy was not running"
fi

# Kill web UI (Flask app on port 5001)
if pkill -f "python app.py" 2>/dev/null || pkill -f "flask" 2>/dev/null; then
  echo "  Web UI stopped"
else
  echo "  Web UI was not running"
fi

echo "Done."
