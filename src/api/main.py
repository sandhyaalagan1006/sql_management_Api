from __future__ import annotations

from importlib.resources import files

from dotenv import load_dotenv
from fastapi import FastAPI

from .db.gateway_db import init_gateway_db
from .routes.health import router as health_router
from .routes.rag import router as rag_router
from .routes.imports import router as imports_router
from .settings import get_settings


def create_app() -> FastAPI:
    load_dotenv()

    app = FastAPI(title="SQL Gateway API", version="0.1.0")

    settings = get_settings()

    # -----------------------------
    # CHANGE START
    # -----------------------------
    # Before:
    # The app only created sql_manager if settings.templates_dir existed.
    # In cloud this variable is usually empty, so sql_manager became None.
    #
    # Fix:
    # If templates_dir is not provided, we fallback to loading SQL templates
    # from the installed sql_template_scripts package.

    templates_dir = None

    # Case 1: templates_dir provided via settings / environment
    if settings.templates_dir:
        templates_dir = settings.templates_dir

    # Case 2: fallback to packaged SQL templates
    else:
        try:
            # NEW: Load templates from installed package
            # sql_template_scripts/templates
            templates_dir = str(
                files("sql_template_scripts").joinpath("templates")
            )
        except Exception:
            templates_dir = None

    try:
        # Create SQL manager with template directory
        app.state.sql_manager = init_gateway_db(
            templates_dir=templates_dir,
            return_df=settings.return_df,
        )

        # DEBUG LOGS (useful to confirm in cloud logs)
        print("✅ sql_manager loaded:", type(app.state.sql_manager))
        print("✅ templates_dir used:", templates_dir)
        print("SQL MANAGER DICT:")
        print(app.state.sql_manager.__dict__.keys())
        print("REGISTRY DIR:", [x for x in dir(app.state.sql_manager.registry) if "query" in x.lower() or "template" in x.lower() or "name" in x.lower()])
        print("REGISTRY DICT KEYS:", getattr(app.state.sql_manager.registry, "__dict__", {}).keys())
        print("TEMPLATE NAMES:", app.state.sql_manager.registry._templates.keys())
    except Exception as e:
        import traceback
        print("sql_manager init failed:", repr(e))
        traceback.print_exc()
        app.state.sql_manager = None

    # -----------------------------
    # CHANGE END
    # -----------------------------

    # Routers
    app.include_router(health_router)
    app.include_router(rag_router)
    app.include_router(imports_router)

    return app


app = create_app()