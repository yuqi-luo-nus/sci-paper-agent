#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DeepSeek provider for real SCI manuscript generation."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover
    load_dotenv = None

from openai import OpenAI

if load_dotenv is not None:
    load_dotenv()
else:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if env_path.exists():
        for raw in env_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


DEEPSEEK_SYSTEM_PROMPT = (
    "You are an expert SCI medical manuscript writer. Generate a source-grounded "
    "English SCI manuscript based only on the provided study materials and verified "
    "references. Do not fabricate data, sample sizes, P values, equipment parameters, "
    "statistical methods, or clinical claims. If a detail is not provided, write "
    "cautiously and do not invent it."
)


def _clean_env(value: Optional[str]) -> str:
    return (value or "").strip().strip("\"'")


def _sanitize_error(message: str, api_key: str = "") -> str:
    safe = str(message)
    if api_key:
        safe = safe.replace(api_key, "[REDACTED_DEEPSEEK_API_KEY]")
    return safe


def get_deepseek_config(require_key: bool = True) -> Dict[str, str]:
    api_key = _clean_env(os.getenv("DEEPSEEK_API_KEY"))
    if require_key and not api_key:
        raise RuntimeError("DEEPSEEK_API_KEY is missing. DeepSeek real_api generation is blocked.")
    return {
        "api_key": api_key,
        "base_url": _clean_env(os.getenv("DEEPSEEK_BASE_URL")) or "https://api.deepseek.com",
        "model_intro": _clean_env(os.getenv("DEEPSEEK_MODEL_INTRO")) or "deepseek-chat",
        "model_review": _clean_env(os.getenv("DEEPSEEK_MODEL_REVIEW")) or "deepseek-chat",
    }


def deepseek_status_lines(execution_mode: str = "real_api") -> List[str]:
    cfg = get_deepseek_config(require_key=False)
    return [
        "LLM provider: deepseek",
        f"Model intro: {cfg['model_intro']}",
        f"Model review: {cfg['model_review']}",
        f"Execution mode: {execution_mode}",
        f"DEEPSEEK_API_KEY loaded: {'yes' if cfg['api_key'] else 'no'}",
    ]


def call_deepseek_chat(
    messages: list,
    model: str | None = None,
    temperature: float = 0.3,
    max_tokens: int = 8192,
    timeout: int = 120,
) -> str:
    cfg = get_deepseek_config(require_key=True)
    selected_model = model or cfg["model_intro"]
    client = OpenAI(api_key=cfg["api_key"], base_url=cfg["base_url"])
    try:
        response = client.chat.completions.create(
            model=selected_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
    except Exception as exc:
        raise RuntimeError(f"DeepSeek API call failed: {_sanitize_error(str(exc), cfg['api_key'])}") from exc
    try:
        content = response.choices[0].message.content
    except Exception as exc:
        raise RuntimeError(f"DeepSeek API response parsing failed: {_sanitize_error(str(exc), cfg['api_key'])}") from exc
    if not content or not str(content).strip():
        raise RuntimeError("DeepSeek API returned empty assistant content.")
    return str(content).strip()


def rewrite_section_with_deepseek(
    section_name: str,
    current_text: str,
    rewrite_instruction: str,
    source_materials: str,
    references_text: str = "",
) -> str:
    cfg = get_deepseek_config(require_key=True)
    messages = [
        {
            "role": "system",
            "content": (
                DEEPSEEK_SYSTEM_PROMPT
                + " You are performing section-level rewrite only. Return pure section text with no explanation."
            ),
        },
        {
            "role": "user",
            "content": f"""Section to rewrite: {section_name}

Rewrite instruction:
{rewrite_instruction}

Rules:
- Rewrite only the specified section.
- Do not modify or discuss any other manuscript section.
- Preserve real P values, group names, outcomes, and time points.
- Do not add mean +/- SD, sample size, equipment parameters, statistical models, references, or endpoints absent from the source materials.
- Do not generate placeholder phrases.
- Return pure section text only.

Current section text:
{current_text}

Source materials:
{source_materials[:18000]}

Verified references:
{references_text[:8000]}
""",
        },
    ]
    return call_deepseek_chat(
        messages,
        model=cfg["model_review"],
        temperature=0.2,
        max_tokens=8192,
        timeout=120,
    )
