#!/usr/bin/env python3
"""Interactive REPL for testing the PII proxy."""
from __future__ import annotations

import argparse
import json
import sys

from dotenv import load_dotenv

load_dotenv()


def _build_backend(args):
    if args.backend == "anthropic":
        from pii_proxy.backends.anthropic import AnthropicBackend
        return AnthropicBackend(model=args.model or "claude-sonnet-4-5")
    elif args.backend == "openai":
        from pii_proxy.backends.openai_backend import OpenAIBackend
        return OpenAIBackend(
            model=args.model or "gpt-4o-mini",
            base_url=args.base_url,
        )
    elif args.backend == "ollama":
        from pii_proxy.backends.ollama import OllamaBackend
        return OllamaBackend(
            model=args.model or "llama3",
            base_url=args.base_url or "http://localhost:11434",
        )
    else:
        print(f"Unknown backend: {args.backend}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="PII Proxy CLI")
    parser.add_argument("--backend", default="anthropic", choices=["anthropic", "openai", "ollama"])
    parser.add_argument("--model", default=None)
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--no-restore", action="store_true", help="Show placeholders instead of restoring")
    args = parser.parse_args()

    backend = _build_backend(args)

    from pii_proxy.proxy import PIIProxy
    from pii_proxy.session import PIISession

    session = PIISession()
    proxy = PIIProxy(backend=backend, session=session)

    model_label = args.model or {"anthropic": "claude-sonnet-4-5", "openai": "gpt-4o-mini", "ollama": "llama3"}[args.backend]
    print(f"PII Proxy CLI (backend: {args.backend} | model: {model_label})")
    print("Type 'exit' to quit, 'mapping' to show session mapping, 'clear' to reset session.\n")

    history: list[dict] = []

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue
        if user_input.lower() == "exit":
            break
        if user_input.lower() == "mapping":
            print(json.dumps(proxy.session.export_mapping(), indent=2))
            continue
        if user_input.lower() == "clear":
            proxy.session.clear()
            history.clear()
            print("[session cleared]")
            continue

        sanitized_preview = proxy.session.sanitize.__func__ if False else None
        # Show sanitized version inline before sending
        from pii_proxy.session import PIISession as _S
        _tmp = _S()
        _tmp._mapping = dict(proxy.session._mapping)
        _tmp._reverse_mapping = dict(proxy.session._reverse_mapping)
        _tmp._counters = dict(proxy.session._counters)
        sanitized_preview = _tmp.sanitize(user_input)
        print(f"[sanitized → {sanitized_preview}]")

        response = proxy.chat(user_input, history=history)
        if args.no_restore:
            display = proxy.session.sanitize(response)
        else:
            display = response

        print(f"Assistant: {display}\n")

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()
