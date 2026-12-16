from openai import OpenAI

from app.config import get_settings


def get_client() -> OpenAI:
    """LM Studio speaks the OpenAI API — we just point the SDK at localhost."""
    settings = get_settings()
    return OpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)


def chat(messages: list[dict], temperature: float = 0.1, client: OpenAI | None = None) -> str:
    """Send messages to the LLM and return the text reply."""
    if client is None:
        client = get_client()
    settings = get_settings()
    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content