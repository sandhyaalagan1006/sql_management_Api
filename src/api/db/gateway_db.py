from __future__ import annotations

from pathlib import Path

from ..services.sql_manager import create_sql_manager


def init_gateway_db(
    *,
    templates_dir: str,
    return_df: bool = True,
):
    """
    Initialise SQL Gateway manager.

    This creates the sql_manager instance used by:
        app.state.sql_manager

    Parameters
    ----------
    templates_dir : str
        Path to sql_template_scripts directory.
    return_df : bool
        Whether sql_management should return dataframe.

    Returns
    -------
    SQLManager
    """

    path = Path(templates_dir)

    if not path.exists():
        raise RuntimeError(f"TEMPLATES_DIR does not exist: {templates_dir}")

    return create_sql_manager(
        templates_dir=str(path),
        return_df=return_df,
    )
