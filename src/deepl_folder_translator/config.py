from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    deepl_auth_key: str
    source_lang: str = "DE"
    target_lang: str = "EN"


def load_config() -> AppConfig:
    load_dotenv()
    auth_key = os.getenv("DEEPL_AUTH_KEY", "").strip()
    if not auth_key:
        raise RuntimeError(
            "DEEPL_AUTH_KEY is not configured. Set it as an environment variable or in a .env file."
        )
    return AppConfig(deepl_auth_key=auth_key)
