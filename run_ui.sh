#!/bin/bash
# Run the web UI for LiteLLM proxy testing
# Ensure the proxy is running first: ./run.sh
cd "$(dirname "$0")"
source venv/bin/activate
python app.py
