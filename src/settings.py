from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_file_encoding="utf-8")

    PROJECT_NAME : str = "Test name"

    HUGGING_FACE_API_KEY: str
    MISTRALAI_API_KEY: str
    GROQ_API_KEY: str
    ANTHROPIC_API_KEY: str

    HUGGING_FACE_BASE_URL : str = "https://router.huggingface.co/v1"
    GROQ_BASE_URL : str = "https://api.groq.com/openai/v1"

    # MAIN_LLM_NAME: str = "deepseek-ai/DeepSeek-V4-Flash"
    MAIN_LLM_NAME: str = "claude-haiku-4-5-20251001"
    # MAIN_LLM_NAME: str = "google/gemma-4-31B-it:deepinfra"

    WHATSAPP_PHONE_NUM_ID : str
    WHATSAPP_ACCESS_TOKEN : str
    WHATSAPP_VERIFY_TOKEN : str = ""
    WHATSAPP_SESSION_TTL : int = 300

settings = Settings()