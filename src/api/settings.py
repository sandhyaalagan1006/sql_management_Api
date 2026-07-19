from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    templates_dir: str | None
    return_df: bool


def get_settings() -> Settings:
    templates_dir = os.getenv("TEMPLATES_DIR")
    return_df = os.getenv("RETURN_DF", "true").lower() in {"1", "true", "yes"}
    return Settings(templates_dir=templates_dir, return_df=return_df)
