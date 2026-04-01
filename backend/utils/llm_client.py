"""
LLM Client
----------
Unified interface for LLM calls.
Prefers Anthropic Claude (claude-haiku-4-5) if ANTHROPIC_API_KEY is set,
falls back to Groq (llama-3.3-70b) if GROQ_API_KEY is set.
"""

import json
import os
import re

from dotenv import load_dotenv

load_dotenv()


def run_llm(prompt: str, max_tokens: int = 1024) -> str:
    """Call the LLM and return the response text."""
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    if anthropic_key:
        import anthropic
        client = anthropic.Anthropic(api_key=anthropic_key)
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text

    if groq_key:
        from groq import Groq
        client = Groq(api_key=groq_key)
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        return resp.choices[0].message.content

    raise RuntimeError(
        "No LLM API key found. Set ANTHROPIC_API_KEY or GROQ_API_KEY in backend/.env"
    )


def parse_json_from_llm(text: str):
    """Extract and parse the first JSON object or array from LLM response text."""
    # Try direct parse first
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass

    # JSON inside a markdown code block
    match = re.search(r"```(?:json)?\s*([\[{].*?[\]}])\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Greedy search for the largest JSON block
    match = re.search(r"([\[{].*[\]}])", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    raise ValueError(f"No valid JSON found in LLM output:\n{text[:300]}")
