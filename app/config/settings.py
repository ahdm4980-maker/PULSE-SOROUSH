from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    log_level: str = "INFO"
    splus_bot_token: str = ""
    splus_api_base_url: str = "https://api.splus.ir/bot"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            environment=os.getenv("APP_ENV", "development"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            splus_bot_token=os.getenv("SPLUS_BOT_TOKEN", "").strip(),
            splus_api_base_url=os.getenv("SPLUS_API_BASE_URL", "https://api.splus.ir/bot").rstrip("/"),
        )
