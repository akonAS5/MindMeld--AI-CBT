import os
import logging
import time
from pathlib import Path
from typing import Optional, Iterator
from dotenv import load_dotenv
from openai import OpenAI  # Llama is typically accessed via OpenAI-compatible SDKs

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

load_dotenv(override=True)

# You will need a Groq API Key (or change base_url for Ollama/Together)
API_KEY = os.getenv("GROQ_API_KEY")
DEFAULT_MODEL_NAME = os.getenv("LLAMA_MODEL", "llama-3.1-8b-instant")
SYSTEM_PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"

if not API_KEY:
    raise EnvironmentError("GROQ_API_KEY not found in environment variables.")

# Initialize client (Groq Example)
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=API_KEY
)

_CACHED_SYSTEM_PROMPT: Optional[str] = None

def load_system_prompt() -> str:
    global _CACHED_SYSTEM_PROMPT
    if _CACHED_SYSTEM_PROMPT is None:
        if not SYSTEM_PROMPT_PATH.exists():
            return "You are a helpful assistant."
        _CACHED_SYSTEM_PROMPT = SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
    return _CACHED_SYSTEM_PROMPT

def get_gemini_reply(user_text: str, model: Optional[str] = None, temperature: Optional[float] = None, max_retries: int = 3) -> str:
    # Kept function name 'get_gemini_reply' to avoid breaking app.py imports
    model_id = model or DEFAULT_MODEL_NAME
    sys_instruction = load_system_prompt()

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": sys_instruction},
                    {"role": "user", "content": user_text}
                ],
                temperature=temperature if temperature is not None else 0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                return f"⚠️ Llama Error: {str(e)}"

def stream_gemini_reply(user_text: str, model: Optional[str] = None, temperature: Optional[float] = None) -> Iterator[str]:
    model_id = model or DEFAULT_MODEL_NAME
    sys_instruction = load_system_prompt()

    try:
        response_stream = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "system", "content": sys_instruction},
                {"role": "user", "content": user_text}
            ],
            temperature=temperature if temperature is not None else 0.7,
            stream=True
        )
        for chunk in response_stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content
    except Exception as e:
        logger.exception("Streaming error")
        yield f"⚠️ [Llama Stream Error]: {str(e)}"