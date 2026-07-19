from __future__ import annotations

from typing import Any

def create_sql_manager(*, templates_dir: str, return_df: bool = True) -> Any:
    try:
        from sql_management import setup_db_interface
        print("create_sql_manager -> setup_db_interface:", setup_db_interface)
        print("create_sql_manager -> templates_dir:", templates_dir)
    except ModuleNotFoundError as e:
        raise RuntimeError(
            "sql_management is not installed. Run the app/tests via `uv run ...` or add sql_management to your environment."
        ) from e

    return setup_db_interface(
        templates_dir=templates_dir,
        return_df=return_df,
    )
