# PII Privacy Filter — LLM Proxy

A Python library and web demo that intercepts LLM prompts, redacts personal identifiers using
[`openai/privacy-filter`](https://huggingface.co/openai/privacy-filter) (run locally), forwards
the sanitized prompt to an LLM, and restores real values in the response before returning it.

## Overview

```
User message  ──►  PIIProxy.sanitize()  ──►  LLM backend  ──►  PIIProxy.restore()  ──►  Caller
                        │                                              ▲
                        └──── [PRIVATE_PERSON_1] etc. ────────────────┘
```

Detected entity types: `private_person`, `private_email`, `private_phone`, `private_address`,
`private_url`, `private_date`, `account_number`, `secret`.

## Hardware note

The `openai/privacy-filter` model weights are ~2.8 GB. A GPU is recommended for throughput;
CPU works fine for low-volume / demo use.

## Install

```bash
pip install -r requirements.txt
cp .env.example .env
# edit .env with your API keys
```

## Model download

On first run, `transformers` will automatically download `openai/privacy-filter` from HuggingFace
(~2.8 GB, cached in `~/.cache/huggingface`). Subsequent runs use the cache.

## Usage

### Web demo

```bash
python web_app.py
# open http://localhost:5000
```

Paste any text into the textarea, click **Analyze & Redact**, and see:
- Highlighted detected spans with entity-type badges
- Clean redacted output with `[LABEL_N]` placeholders
- Entity counts by type

### CLI — Anthropic (Claude)

```bash
python cli.py --backend anthropic --model claude-sonnet-4-5
```

### CLI — OpenAI

```bash
python cli.py --backend openai --model gpt-4o-mini
```

### CLI — Ollama (local)

```bash
python cli.py --backend ollama --model llama3 --base-url http://localhost:11434
```

### CLI commands

| Input      | Action                                   |
|------------|------------------------------------------|
| `mapping`  | Print current placeholder ↔ real-value map |
| `clear`    | Reset session (new placeholders start)   |
| `exit`     | Quit                                     |

### Library usage

```python
from pii_proxy.backends.anthropic import AnthropicBackend
from pii_proxy.proxy import PIIProxy

proxy = PIIProxy(backend=AnthropicBackend())
reply = proxy.chat("My name is Jane Doe, email jane@example.com. Summarise GDPR.")
print(reply)  # real name/email restored in the response
```

## Running tests

```bash
pip install pytest
pytest tests/ -v
```

## Limitations

- The model may miss uncommon or obfuscated identifiers.
- Detection quality depends on context; short fragments may produce false negatives.
- This is **not** a compliance guarantee — treat it as one layer among several in a
  defence-in-depth privacy strategy.
- Async and streaming are not supported; the proxy is synchronous only.
