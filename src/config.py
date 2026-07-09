import os
from functools import lru_cache


class Settings:
    def __init__(self) -> None:
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")
        self.api_title = os.getenv(
            "API_TITLE",
            "Data Ingestion and Feature Engineering Service",
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
