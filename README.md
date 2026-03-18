# LiteLLM Proxy

A unified proxy for 100+ LLM APIs (OpenAI, Anthropic, Ollama, etc.) with a single OpenAI-compatible interface. Includes **Prisma AIRS** guardrails for request/response scanning.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Prisma AIRS Guardrails

Configure Prisma AIRS credentials for request/response scanning:

```bash
cp cursor.env.example cursor.env
# Edit cursor.env with your PANW_PRISMA_AIRS_API_KEY and PANW_PRISMA_AIRS_PROFILE_NAME
```

Get credentials from [Strata Cloud Manager](https://apps.paloaltonetworks.com/).

## Run the Proxy

### With Ollama (local, no API key)

Uses your local Ollama installation. Ensure [Ollama](https://ollama.ai) is running and you have a model (e.g. `ollama pull gemma3:1b`).

```bash
source venv/bin/activate
NO_DOCS=True litellm --config config.yaml --port 4000
```

Or use the run script: `./run.sh`

**Note:** `NO_DOCS=True` disables the Swagger UI to avoid a known openapi.json 500 error. The API works normally; visit http://localhost:4000 to see "LiteLLM: RUNNING".

The `config.yaml` routes the `gemma3` model to `ollama/gemma3:1b` at `http://localhost:11434`. Prisma AIRS guardrails scan every request (pre_call) and response (post_call) when `cursor.env` is configured.

### With OpenAI

```bash
litellm --model openai/gpt-3.5-turbo --port 4000
```

**Note:** Set your API key: `export OPENAI_API_KEY=your-key`

For other providers (Anthropic, etc.), see [LiteLLM docs](https://docs.litellm.ai/docs/proxy/quick_start).

## Web UI

A web UI to try prompts and view Prisma AIRS responses:

```bash
# 1. Start the proxy (in one terminal)
./run.sh

# 2. Start the web UI (in another terminal)
./run_ui.sh
```

Open http://localhost:5001 in your browser.

Shutdown both servers:

```bash
./shutdown.sh
```

## Test

Run the test script (requires proxy to be running):

```bash
python test_proxy.py
```

Or use LiteLLM's built-in test:

```bash
litellm --test
```

Or with curl:

```bash
curl http://localhost:4000/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gemma3", "messages": [{"role": "user", "content": "Hello!"}]}'
```

## Endpoints

- **GET** `/models` - List available models
- **POST** `/chat/completions` - Chat completions (OpenAI format)
- **POST** `/completions` - Text completions

Proxy runs at **http://localhost:4000** by default.
