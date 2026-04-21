from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    default_scrape_url: str
    request_timeout_seconds: float = 20.0


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        default_scrape_url=os.getenv("DEFAULT_SCRAPE_URL", "https://bulletins.nyu.edu/courses/"),
    )

