import os
import re
from typing import Any

from app.models import ExtractionRequest
from app.services.llm_client import ExternalAPIClient, ExternalAPIError


class ExtractionServiceError(RuntimeError):
    """Error exposed by the extraction service layer."""


class ExtractionService:
    prompt_version = "1.0.0"

    def __init__(self) -> None:
        self.use_external_api = os.getenv("USE_EXTERNAL_API", "false").lower() == "true"
        self.external_client = ExternalAPIClient.from_environment()

    async def extract(self, payload: ExtractionRequest) -> dict[str, Any]:
        if self.use_external_api:
            return await self._extract_with_external_api(payload)
        return self._extract_locally(payload)

    async def _extract_with_external_api(
        self,
        payload: ExtractionRequest,
    ) -> dict[str, Any]:
        try:
            response = await self.external_client.post_json(
                {
                    "document_type": payload.document_type,
                    "text": payload.text,
                    "prompt_version": self.prompt_version,
                }
            )
        except ExternalAPIError as exc:
            raise ExtractionServiceError(
                "The external extraction service is unavailable"
            ) from exc

        if not isinstance(response, dict):
            raise ExtractionServiceError(
                "The external service returned an invalid response"
            )

        return response

    def _extract_locally(self, payload: ExtractionRequest) -> dict[str, Any]:
        """
        Deterministic local mode for interviews and tests.

        It proves the API contract without requiring cloud credentials.
        Replace this function with a real LLM call in production.
        """
        normalized = payload.text.lower()

        bank = "unknown"
        for candidate in ("santander", "bbva", "banorte", "banamex", "banco azteca"):
            if candidate in normalized:
                bank = candidate.title()
                break

        account_match = re.search(
            r"(?:cuenta|account)\s*(?:n[uú]mero|no\.?|number)?\s*[:#-]?\s*(\d{6,20})",
            normalized,
            flags=re.IGNORECASE,
        )

        return {
            "document_type": payload.document_type,
            "bank": bank,
            "account_number": account_match.group(1) if account_match else None,
            "characters_received": len(payload.text),
        }
