from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        protected_namespaces=()
    )

    openai_api_key: str = ""
    model_name: str = "deepseek-chat"

    api_base_url: str = "https://api.deepseek.com"

    @property
    def deepseek_api_key(self) -> str:
        """DeepSeek API Key (与 openai_api_key 同源)"""
        return self.openai_api_key


settings = Settings()
