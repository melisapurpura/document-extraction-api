# Document Extraction API

Small interview project demonstrating:

- REST API design with FastAPI
- Input and output validation with Pydantic
- External API integration with timeout, retries and error handling
- Structured operational logging and request correlation
- Automated API tests with pytest
- A small golden dataset and regression threshold
- Continuous Integration with GitHub Actions
- Containerization with Docker

## Architecture

```text
HTTP client
    |
    v
FastAPI endpoint
    |
    v
Pydantic validation
    |
    v
Extraction service
    |---- local deterministic mode
    |---- external REST API mode
    |
    v
Validated JSON response + logs
```

The local mode makes the repository executable without credentials. The external API client demonstrates the integration pattern used for an LLM or another service.

## Windows PowerShell setup

```powershell
cd document-extraction-api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run locally

```powershell
uvicorn app.main:app --reload
```

Open:

- Swagger UI: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

Example request in Swagger:

```json
{
  "document_type": "bank_statement",
  "text": "Estado de cuenta Santander. Cuenta número: 1234567890. Periodo mensual."
}
```

## Run tests and regression evaluation

```powershell
pytest -q
python scripts/evaluate.py
```

## External REST API mode

Copy `.env.example` to `.env`, configure environment variables and load them in your terminal or deployment environment. Never commit `.env`.

```powershell
$env:USE_EXTERNAL_API="true"
$env:EXTERNAL_API_URL="https://example.com/v1/extract"
$env:EXTERNAL_API_KEY="your-secret"
uvicorn app.main:app --reload
```

The generic client sends a POST request with JSON, a Bearer token when configured, a timeout and limited retries for HTTP 429 and 5xx errors.

## Docker

```powershell
docker build -t document-extraction-api .
docker run --rm -p 8000:8000 document-extraction-api
```

## Interview explanation

> I designed a small REST API that exposes document extraction as a service. FastAPI and Pydantic validate the request and response contracts. The service can operate locally without credentials or call an external LLM/API through an isolated HTTP client with timeouts, limited retries, authentication headers and controlled error handling. I added request correlation and latency logs, API tests, a golden regression dataset and a GitHub Actions workflow that rejects changes when tests or the quality threshold fail.
