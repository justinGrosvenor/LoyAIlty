from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    core_llm_model_name: str = "deepseek-R1-Distill-Qwen-7B"
    embeddings_model_name: str = "all-MiniLM-L6-v2"
    browser: bool = True

    TEMPERATURE: float = 0.69
    MAX_TOKENS: int = 4096
    TOP_K: int = 6

    model_config = SettingsConfigDict(
        env_file='.env'
    )


settings = Config()
