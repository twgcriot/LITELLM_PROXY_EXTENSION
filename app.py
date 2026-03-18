#!/usr/bin/env python3
"""Web UI for LiteLLM proxy with Prisma AIRS guardrails."""

import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
PROXY_URL = "http://localhost:4000"


def chat_request(prompt: str, max_tokens: int = 256):
    """Send chat completion request to LiteLLM proxy. Returns (data, error, headers, status)."""
    payload = json.dumps({
        "model": "gemma3",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
    }).encode()
    req = Request(
        f"{PROXY_URL}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=60) as resp:
            body = json.loads(resp.read().decode())
            headers = dict(resp.headers) if hasattr(resp, "headers") else {}
            return body, None, headers, resp.status
    except HTTPError as e:
        body = e.read().decode()
        headers = dict(e.headers) if e.headers else {}
        try:
            err_data = json.loads(body)
            return None, err_data, headers, e.code
        except json.JSONDecodeError:
            return None, {"error": {"message": body}}, headers, e.code


def extract_prisma_details(obj: dict) -> dict:
    """Extract Prisma AIRS fields from response."""
    error = obj.get("error", obj) if isinstance(obj.get("error"), dict) else obj
    if not isinstance(error, dict):
        return {}
    fields = ["scan_id", "report_id", "profile_name", "profile_id", "tr_id",
              "prompt_detected", "category", "guardrail", "code", "type", "message"]
    return {k: v for k, v in error.items() if k in fields and v is not None}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    prompt = data.get("prompt", "").strip()
    max_tokens = int(data.get("max_tokens", 256))

    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    try:
        body, err, headers, status = chat_request(prompt, max_tokens)
    except URLError as e:
        return jsonify({
            "error": {"message": f"Proxy unreachable: {e.reason}"},
            "status": 503,
        }), 503

    applied = headers.get("x-litellm-applied-guardrails") or headers.get("X-LiteLLM-Applied-Guardrails", "")

    result = {
        "prompt": prompt,
        "status": status,
        "applied_guardrails": applied,
        "blocked": err is not None,
    }

    if err:
        result["error"] = err
        result["prisma_details"] = extract_prisma_details(err)
        return jsonify(result), 200  # Return 200 so UI can display the block details

    content = body.get("choices", [{}])[0].get("message", {}).get("content", "")
    result["content"] = content
    result["usage"] = body.get("usage")
    result["model"] = body.get("model")
    result["id"] = body.get("id")
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
