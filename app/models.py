from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class ExtractionRequest(BaseModel):
    document_type: str = Field(
        min_length=3,
        max_length=50,
        examples=["bank_statement"],
    )
    text: str = Field(
        min_length=20,
        max_length=50_000,
        description="OCR text. Do not send secrets or unnecessary personal data.",
    )

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("text cannot be blank")
        return cleaned


class ValidationResult(BaseModel):
    valid_schema: bool
    business_rules_passed: bool


class ExtractionResponse(BaseModel):
    request_id: str
    status: Literal["success"]
    prompt_version: str
    data: dict[str, Any]
    validation: ValidationResult


class HealthResponse(BaseModel):
    status: Literal["healthy"]
    version: str
