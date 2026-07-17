import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.models import (
    ExtractionRequest,
    ExtractionResponse,
    HealthResponse,
    ValidationResult,
)
from app.services.extractor import ExtractionService, ExtractionServiceError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("document_extraction_api")

app = FastAPI(
    title="Document Extraction API",
    version="1.0.0",
    description="Interview project: validated and observable document extraction service.",
)

extractor = ExtractionService()


@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    started_at = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "unhandled_request_error request_id=%s method=%s path=%s",
            request_id,
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Unexpected internal error",
                "request_id": request_id,
            },
        )

    duration_ms = round((time.perf_counter() - started_at) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time-MS"] = str(duration_ms)

    logger.info(
        "request_completed request_id=%s method=%s path=%s status=%s duration_ms=%s",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.get("/health", response_model=HealthResponse, tags=["operations"])
async def health() -> HealthResponse:
    return HealthResponse(status="healthy", version=app.version)


@app.post(
    "/v1/extractions",
    response_model=ExtractionResponse,
    status_code=200,
    tags=["extractions"],
)
async def create_extraction(
    payload: ExtractionRequest,
    request: Request,
) -> ExtractionResponse:
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    try:
        result = await extractor.extract(payload)
    except ExtractionServiceError as exc:
        logger.warning(
            "extraction_failed request_id=%s error_type=%s",
            request_id,
            type(exc).__name__,
        )
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return ExtractionResponse(
        request_id=request_id,
        status="success",
        prompt_version=extractor.prompt_version,
        data=result,
        validation=ValidationResult(
            valid_schema=True,
            business_rules_passed=True,
        ),
    )
