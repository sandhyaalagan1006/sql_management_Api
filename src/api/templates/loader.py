from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from sql_management import setup_db_interface


@dataclass(frozen=True)
class TemplatesConfig:
    templates_dir: str


def resolve_templates_dir() -> str | None:
    templates_dir = os.getenv("TEMPLATES_DIR")
    if templates_dir:
        return templates_dir

    repo_root = Path(__file__).resolve().parents[3]
    candidate = repo_root.parent / "sql_template_scripts"
    if candidate.exists() and candidate.is_dir():
        return str(candidate)

    return None


def get_sql_manager_for_cli(*, return_df: bool = True):
    templates_dir = resolve_templates_dir()
    if not templates_dir:
        raise RuntimeError("TEMPLATES_DIR is not set and sibling sql_template_scripts directory was not found")

    return setup_db_interface(
        templates_dir=str(templates_dir),
        return_df=return_df,
    )
