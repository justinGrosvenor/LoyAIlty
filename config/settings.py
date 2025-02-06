from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    core_llm_model_name: str = "deepseek-R1-Distill-Qwen-7B"
    embeddings_model_name: str = "all-MiniLM-L6-v2"
    browser: bool = False

    model_config = SettingsConfigDict(
        env_file=('.env.test', '.env', '.env.dev', '.env.stage', '.env.prod')
    )


settings = Config()
