from pydantic import BaseSettings, Field
from typing import Dict, List

class ProviderConfig(BaseSettings):
    name: str
    api_key: str = Field(..., env="{name_upper}_API_KEY")
    rate_limit_per_min: int = 5  # default, can be overridden per provider
    timeout_seconds: int = 10

    class Config:
        env_prefix = ""

class Settings(BaseSettings):
    # General service settings
    redis_url: str = Field(..., env="REDIS_URL")
    # Provider configurations – map provider name to its settings
    providers: Dict[str, ProviderConfig] = {}

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Helper to load provider configs from environment variables
def load_providers() -> Dict[str, ProviderConfig]:
    # Expected env vars: e.g. ALPHA_VANTAGE_API_KEY, COINGECKO_API_KEY, etc.
    # The caller can instantiate ProviderConfig with specific name.
    return {
        "alpha_vantage": ProviderConfig(name="alpha_vantage"),
        "coingecko": ProviderConfig(name="coingecko"),
    }

settings = Settings(providers=load_providers())
