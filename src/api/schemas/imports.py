from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class ImportStatusResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pending_imports_total: int
    validated_imports_total: int
    validated_with_errors: int
    ready_to_import: int
    already_imported: int


class FinaliseRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    batch_size: int = 100


class FinaliseResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_processed: int
    total_success: int
    total_errors: int
    batch_count: int


class ValidatedImportsSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    outcomes_inserted: int
    diseases_inserted: int
    suboutcomes_inserted: int


class SummariesSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summaries_reused: int
    summaries_created: int
    total_processed: int


class ExcelImportResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    outcomes_processed: int
    validated_imports: ValidatedImportsSummary
    summaries: SummariesSummary
    entity_results: dict[str, Any]


ImportStatusResponse.model_rebuild()
FinaliseRequest.model_rebuild()
FinaliseResponse.model_rebuild()
ValidatedImportsSummary.model_rebuild()
SummariesSummary.model_rebuild()
ExcelImportResponse.model_rebuild()
