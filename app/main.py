import logging
from app.config.settings import Settings
from app.core.engine import Application

def main() -> None:
    settings = Settings.from_env()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    Application(settings=settings).start()

if __name__ == "__main__":
    main()
