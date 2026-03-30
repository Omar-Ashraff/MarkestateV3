"""
llm_client.py
─────────────
Shared Groq + Instructor client used by every agent.
All agents import `run_llm()` from here — one place to swap the model later.
"""

import os
import instructor
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ── Raw Groq client (kept in case you need plain completions) ──────────────
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ── Instructor-patched client (structured outputs via Pydantic) ────────────
client = instructor.from_provider("groq/llama-3.3-70b-versatile")

MODEL = "llama-3.3-70b-versatile"


def run_llm(prompt: str, response_model, system: str | None = None):
    """
    Call the LLM and return a validated Pydantic object.

    Args:
        prompt:         The user-facing prompt text.
        response_model: A Pydantic BaseModel class describing the desired output shape.
        system:         Optional system prompt for role/context setting.

    Returns:
        An instance of `response_model` populated with the model's output.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    return client.create(
        messages=messages,
        response_model=response_model,
    )
