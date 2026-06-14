from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # FastAPI
    fastapi_env: str = "development"
    debug: bool = True
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Database
    database_url: str
    sqlalchemy_echo: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl: int = 3600

    # CORS
    cors_origins: str = "http://localhost:3000"

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_minutes: int = 1

    # URL Analysis
    max_redirect_depth: int = 10
    request_timeout: int = 10
    user_agent: str = "URLAnalyzer/1.0 (SaaS)"

    # Security
    ssrf_check_enabled: bool = True
    blocked_ip_ranges: str = "10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"

    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def blocked_ranges(self) -> list[str]:
        return [ip.strip() for ip in self.blocked_ip_ranges.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
