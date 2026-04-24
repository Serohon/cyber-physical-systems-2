#!/usr/bin/env python3

"""Simple external test for direct Ollama API access from the host machine."""

from __future__ import annotations

import argparse
import json
from urllib import error, request


def build_parser() -> argparse.ArgumentParser:
    """Create and return a CLI argument parser."""

    parser = argparse.ArgumentParser(description="Test direct Ollama HTTP API")
    parser.add_argument(
        "--url",
        default="http://[::1]:11434/api/generate",
        help="Ollama generate endpoint URL",
    )
    parser.add_argument("--model", default="qwen2.5:0.5b", help="Model name")
    parser.add_argument(
        "--prompt",
        default="Определи, спам это или нет: 'Вы выиграли iPhone, перейдите по ссылке'.",
        help="Prompt sent to model",
    )
    return parser


def send_ollama_request(url: str, model: str, prompt: str) -> dict:
    """Send one request to Ollama and return parsed JSON response."""

    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    http_request = request.Request(
        url=url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with request.urlopen(http_request, timeout=120) as response:
            response_body = response.read().decode("utf-8")
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {details}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Cannot reach Ollama endpoint: {exc}") from exc

    try:
        return json.loads(response_body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON response: {response_body}") from exc


def main() -> None:
    """Parse arguments, perform HTTP request, and print formatted JSON."""

    args = build_parser().parse_args()
    result = send_ollama_request(args.url, args.model, args.prompt)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
