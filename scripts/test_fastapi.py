"""Simple external test for FastAPI proxy endpoint."""

from __future__ import annotations

import argparse
import json

import requests


def build_parser() -> argparse.ArgumentParser:
    """Create and return a CLI argument parser."""

    parser = argparse.ArgumentParser(description="Test FastAPI proxy endpoint")
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000/generate",
        help="FastAPI generate endpoint URL",
    )
    parser.add_argument("--model", default="qwen2.5:0.5b", help="Model name")
    parser.add_argument(
        "--prompt",
        default="Классифицируй СМС как spam или ham: 'Срочно оплатите долг по ссылке'.",
        help="Prompt sent via FastAPI",
    )
    return parser


def send_fastapi_request(url: str, model: str, prompt: str) -> dict:
    """Send one request to FastAPI and return parsed JSON response."""

    response = requests.post(
        url,
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    """Parse arguments, perform HTTP request, and print formatted JSON."""

    args = build_parser().parse_args()
    result = send_fastapi_request(args.url, args.model, args.prompt)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
