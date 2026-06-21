"""
secrets-api-playground
Loads a Groq API key from a .env file, calls the Groq chat-completions
endpoint with raw `requests`, parses the JSON, and handles errors
(missing key, 401 auth, 429 rate limit) gracefully.

Deliberately uses `requests` instead of an SDK so the HTTP/REST/JSON
mechanics are fully visible — this is the foundation every later
LLM/vector service builds on.
"""

import os
import sys

import requests
from dotenv import load_dotenv

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.1-8b-instant"


def load_api_key() -> str:
    """Load GROQ_API_KEY from .env. Exit with a clear message if missing."""
    load_dotenv()
    key = os.getenv("GROQ_API_KEY")
    if not key:
        sys.exit(
            "ERROR: GROQ_API_KEY not found.\n"
            "Copy .env.example to .env and paste your key.\n"
            "Get a free key at https://console.groq.com/keys"
        )
    if not key.startswith("gsk_"):
        print("WARNING: Groq keys usually start with 'gsk_'. Double-check yours.")
    return key


def call_groq(api_key: str, prompt: str) -> dict:
    """POST one chat completion. Returns parsed JSON or raises for status."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
        "max_tokens": 256,
    }
    resp = requests.post(GROQ_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    api_key = load_api_key()
    prompt = sys.argv[1] if len(sys.argv) > 1 else "In one sentence, what is an API key?"

    try:
        data = call_groq(api_key, prompt)
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code
        if status == 401:
            sys.exit("ERROR 401: Invalid or revoked API key. Rotate it in the Groq console.")
        if status == 429:
            sys.exit("ERROR 429: Rate limited. Wait and retry, or check your usage tier.")
        sys.exit(f"ERROR {status}: {e.response.text}")
    except requests.exceptions.RequestException as e:
        sys.exit(f"NETWORK ERROR: {e}")

    try:
        answer = data["choices"][0]["message"]["content"].strip()
        usage = data.get("usage", {})
    except (KeyError, IndexError):
        sys.exit(f"Unexpected response shape:\n{data}")

    print(f"\nPrompt : {prompt}")
    print(f"Answer : {answer}")
    print(f"Tokens : {usage.get('total_tokens', '?')} "
          f"(prompt {usage.get('prompt_tokens', '?')}, "
          f"completion {usage.get('completion_tokens', '?')})")


if __name__ == "__main__":
    main()
