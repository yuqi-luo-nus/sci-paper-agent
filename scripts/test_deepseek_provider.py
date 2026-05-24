#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke test for the DeepSeek provider.

This script intentionally prints only key load status, never the API key value.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_providers import DEEPSEEK_SYSTEM_PROMPT, call_deepseek_chat, get_deepseek_config  # noqa: E402


def main() -> int:
    cfg = get_deepseek_config(require_key=True)
    print(".env loaded: yes")
    print(f"DEEPSEEK_API_KEY loaded: {'yes' if cfg['api_key'] else 'no'}")
    print(f"DEEPSEEK_BASE_URL loaded: {'yes' if cfg['base_url'] else 'no'}")
    print(f"DEEPSEEK_MODEL_INTRO loaded: {'yes' if cfg['model_intro'] else 'no'}")
    print(f"DEEPSEEK_MODEL_REVIEW loaded: {'yes' if cfg['model_review'] else 'no'}")
    print("provider = deepseek")
    print("execution_mode = real_api")
    content = call_deepseek_chat(
        [
            {"role": "system", "content": DEEPSEEK_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": "请用 80 words 简述 tendon-to-bone healing 的 SCI 写作背景。不要编造引用。",
            },
        ],
        model=cfg["model_intro"],
        temperature=0.2,
        max_tokens=300,
        timeout=120,
    )
    if not content.strip():
        raise RuntimeError("DeepSeek returned empty text.")
    if cfg["api_key"] and cfg["api_key"] in content:
        raise RuntimeError("Provider response unexpectedly contained the API key.")
    forbidden = ["mock", "fake response", "ollama fallback", "local template"]
    if any(term in content.lower() for term in forbidden):
        raise RuntimeError("DeepSeek provider test detected fallback-like text.")
    print("DeepSeek call returned non-empty text: yes")
    print("fallback used: no")
    print("API key printed: no")
    print("--- response preview ---")
    print(content[:600])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
