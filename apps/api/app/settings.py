from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "dev"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://mat:mat@db:5432/mat"
    redis_url: str = "redis://redis:6379/0"

    sec_user_agent: str = "market-attention-tracker/1.0 ([email protected])"

    default_lookback_days: int = 365
    gdelt_maxrecords: int = 250
    gdelt_format: str = "json"
    gdelt_timespan: str = "1y"

    spike_weight_wiki: float = 0.6
    spike_weight_news: float = 0.4
    spike_weight_sec: float = 0.8


settings = Settings()
