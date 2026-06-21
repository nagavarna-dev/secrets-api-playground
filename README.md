# secrets-api-playground

A minimal, deliberately-no-SDK project that calls the Groq LLM API using raw
`requests`, loading the API key from a `.env` file with `python-dotenv` and
handling auth/rate-limit errors cleanly.

## Why this project exists

It is project **1 of 7** warm-ups leading to an **AI Kubernetes Troubleshooting
Copilot** (LLM agent + RAG). Before building agents or retrieval, you have to be
fluent in the layer underneath all of it: **HTTP, REST, JSON, and secrets
management**. Every LLM and vector-DB service is an authenticated API call. Get
this wrong and every later project either leaks keys or dies on a 401.

This project isolates that one skill so it's fully understood — and visible,
since it uses `requests` directly instead of hiding the mechanics behind an SDK.

Maps to the project tracker: **Skill #4 (APIs, JSON & Secrets)** and
**Phase 0 / T4 (Provision API keys)**.

## What it demonstrates

- Loading secrets from `.env` (never hardcoded, never committed)
- A raw REST POST to an LLM chat-completions endpoint
- Parsing a nested JSON response (`choices[0].message.content`)
- Graceful handling of missing key, `401` (bad key), `429` (rate limit), and network errors
- Reading token-usage metadata from the response

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
```

Get a free key at https://console.groq.com/keys (keys start with `gsk_`).

## Run

```bash
python src/main.py
python src/main.py "Explain REST in one sentence."
```

## Security notes

- `.env` is in `.gitignore` — only `.env.example` (a placeholder) is committed.
- If a key is ever pushed by accident, rotate it immediately in the Groq
  console; scrubbing it from a later commit does not undo the exposure.

## What's next

Project 2 — `groq-llm-basics`: control raw model behaviour (temperature,
max_tokens, system prompts) before adding retrieval or agents.
