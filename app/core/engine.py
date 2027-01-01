from dataclasses import dataclass
from app.config.settings import Settings


@dataclass
class Application:
    settings: Settings

    def start(self) -> None:
        # اتصال شبکه‌ای تا زمان تأیید API رسمی فعال نمی‌شود.
        print(f"PULSE SOROUSH foundation ready ({self.settings.environment})")
