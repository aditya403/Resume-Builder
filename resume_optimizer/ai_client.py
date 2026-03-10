import os
from openai import AsyncOpenAI, RateLimitError, APIStatusError
from dotenv import load_dotenv
import asyncio

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

MODELS = [
    "google/gemini-2.0-flash-001",
    "openai/gpt-4o-mini",
]

client = AsyncOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)


async def chat(prompt: str, max_tokens: int = 4096) -> str:
    """Call AI with fallback across models. Skips rate-limited or spend-limited models."""
    last_error = None
    for model in MODELS:
        try:
            response = await client.chat.completions.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.choices[0].message.content.strip()
        except (RateLimitError, APIStatusError) as e:
            last_error = e
            await asyncio.sleep(2)
            continue
    raise last_error
