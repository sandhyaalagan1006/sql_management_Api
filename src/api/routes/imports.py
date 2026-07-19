from __future__ import annotations

import logging
import tempfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from ..deps import get_sql_manager
from ..schemas.imports import (
    FinaliseRequest,
    FinaliseResponse,
    ExcelImportResponse,
    ImportStatusResponse,
)

from hive_importer.orchestration.hybrid_import_orchestrator import (
    run_finalise_imports,
    run_import_status,
    run_excel_import,
)


router = APIRouter(prefix="/imports", tags=["imports"])


@router.get("/status", response_model=ImportStatusResponse)
async def get_import_status(sql_manager: Any = Depends(get_sql_manager)) -> ImportStatusResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    status = run_import_status(sql_manager=sql_manager, prod=True)
    return ImportStatusResponse(**status)


@router.post("/finalise", response_model=FinaliseResponse)
async def post_finalise_imports(
    payload: FinaliseRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> FinaliseResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    result = run_finalise_imports(
        sql_manager=sql_manager,
        prod=True,
        batch_size=payload.batch_size,
    )

    return FinaliseResponse(**result)


@router.post("/excel-import", response_model=ExcelImportResponse)
async def post_excel_import(
    file: UploadFile = File(...),
    sql_manager: Any = Depends(get_sql_manager),
) -> ExcelImportResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    # Basic guard against obviously wrong file types; the underlying importer
    # will still validate the workbook structure in detail.
    if not file.filename.lower().endswith((".xlsx", ".xlsm")):
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xlsm Excel files are supported",
        )

    # Persist the uploaded file to a temporary location for the importer.
    suffix = ""
    if "." in file.filename:
        suffix = "." + file.filename.rsplit(".", 1)[1]

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            contents = await file.read()
            tmp.write(contents)

        try:
            result = run_excel_import(
                sql_manager=sql_manager,
                excel_path=tmp_path,
                prod=True,
            )
        finally:
            try:
                Path(tmp_path).unlink()
            except FileNotFoundError:
                # If the file was already removed, that's fine.
                pass
            except Exception as exc:  # pragma: no cover - best-effort cleanup
                logging.warning("Failed to delete temp Excel file %s: %s", tmp_path, exc)

    except ValueError as exc:
        # Validation or domain errors from the importer surface as 400s.
        raise HTTPException(status_code=400, detail=str(exc))
    except HTTPException:
        # Re-raise explicit HTTPExceptions unchanged.
        raise
    except Exception as exc:
        logging.exception("Excel import failed")
        raise HTTPException(status_code=500, detail="Excel import failed") from exc

    return ExcelImportResponse(**result)
