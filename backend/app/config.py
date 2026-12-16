from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Document Intelligence API"
    environment: str = "dev"
    api_prefix: str = "/api/v1"
    data_dir: str = "./var"
    database_url: str = "sqlite:///./var/docintel.db"
    llm_base_url: str = "http://localhost:1234/v1"
    llm_api_key: str = "lm-studio"
    llm_model: str = "qwen3-0.6b"

    llm_extraction_system_prompt: str = (
        "You are an AI assistant that extracts data from documents. "
        "You MUST reply with ONLY valid JSON. Do not include markdown formatting, "
        "do not include explanations. "
        "Extract these fields if present: invoice_number, invoice_date, supplier_name, "
        "customer_name, subtotal, tax, total, currency, line_items (list of objects). "
        "If a field is missing, use null."
    )



@lru_cache
def get_settings() -> Settings:
    return Settings()