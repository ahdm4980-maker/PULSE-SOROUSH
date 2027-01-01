from app.config.settings import Settings
from app.core.engine import Application


def main() -> None:
    settings = Settings.from_env()
    app = Application(settings=settings)
    app.start()
