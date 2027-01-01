from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    environment: str = "development"
    log_level: str = "INFO"
    splus_bot_token: str = ""
    splus_api_base_url: str = "https://api.splus.ir/bot"
    owner_id: str = ""
    database_url: str = "sqlite:///./data/pulse_soroush.db"

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv(dotenv_path=Path.cwd() / ".env", override=False)
        return cls(
            environment=os.getenv("APP_ENV", "development"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            splus_bot_token=os.getenv("SPLUS_BOT_TOKEN", "").strip(),
            splus_api_base_url=os.getenv(
                "SPLUS_API_BASE_URL", "https://api.splus.ir/bot"
            ).rstrip("/"),
            owner_id=os.getenv("OWNER_ID", "").strip(),
            database_url=os.getenv("DATABASE_URL", "sqlite:///./data/pulse_soroush.db").strip(),
        )
