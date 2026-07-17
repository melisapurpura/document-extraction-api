import asyncio
import os
from dataclasses import dataclass
from typing import Any

import httpx


class ExternalAPIError(RuntimeError):
    """Raised when the external API cannot provide a valid response."""


@dataclass
class ExternalAPIClient:
    endpoint: str | None
    api_key: str | None
    timeout_seconds: float = 20.0
    max_retries: int = 2

    @classmethod
    def from_environment(cls) -> "ExternalAPIClient":
        return cls(
            endpoint=os.getenv("EXTERNAL_API_URL"),
            api_key=os.getenv("EXTERNAL_API_KEY"),
            timeout_seconds=float(os.getenv("EXTERNAL_API_TIMEOUT", "20")),
            max_retries=int(os.getenv("EXTERNAL_API_MAX_RETRIES", "2")),
        )

    async def post_json(self, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.endpoint:
            raise ExternalAPIError("EXTERNAL_API_URL is not configured")

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        last_error: Exception | None = None

        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            for attempt in range(self.max_retries + 1):
                try:
                    response = await client.post(
                        self.endpoint,
                        json=payload,
                        headers=headers,
                    )
                    response.raise_for_status()
                    data = response.json()
                    if not isinstance(data, dict):
                        raise ExternalAPIError(
                            "External API response must be a JSON object"
                        )
                    return data

                except (httpx.TimeoutException, httpx.NetworkError) as exc:
                    last_error = exc
                    if attempt < self.max_retries:
                        await asyncio.sleep(2**attempt)
                        continue

                except httpx.HTTPStatusError as exc:
                    # Retry only transient server errors and rate limiting.
                    last_error = exc
                    if (
                        exc.response.status_code == 429
                        or exc.response.status_code >= 500
                    ) and attempt < self.max_retries:
                        await asyncio.sleep(2**attempt)
                        continue
                    break

                except (ValueError, ExternalAPIError) as exc:
                    last_error = exc
                    break

        raise ExternalAPIError("External API request failed") from last_error
