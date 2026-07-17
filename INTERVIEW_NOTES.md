# Interview notes

## Two-minute explanation

I built a small document extraction API because it is close to the problems I solve as a Prompt Engineer. A client sends OCR text through a POST endpoint. Pydantic validates the input before it reaches the service layer, and FastAPI documents the contract automatically through OpenAPI.

I separated the HTTP layer from the extraction logic so the implementation can change without breaking the API contract. The project runs in a deterministic local mode for reproducible tests, but it also includes an isolated REST client for an external LLM or extraction service. That client uses environment variables for credentials, a timeout, limited exponential retries and different handling for transient and permanent errors.

For quality, I added endpoint tests and a small golden dataset. The evaluation measures exact match by field and fails below an acceptance threshold, which gives me a basic regression gate. GitHub Actions runs both the software tests and the extraction evaluation on pushes and pull requests.

For production, I would add Azure Monitor/Application Insights using OpenTelemetry, dashboards and alerts for request volume, error rate, p95 latency, dependency failures, token usage, cost and quality drift. I would also protect sensitive data by avoiding raw OCR text and credentials in logs.

## Honest limitation statement

This is a deliberately small interview project, not a production platform. It does not include authentication, persistent storage, a real OCR service or a full LLM evaluation framework. I prioritized a clear API contract, failure handling, tests, regression control and observability concepts because those are the foundations I would extend with the team.

## Questions and answer anchors

### Why POST instead of GET?
The operation receives a potentially large document body and triggers processing. GET should be safe and is not normally used to send a request body.

### Why Pydantic?
It creates an explicit contract, validates input before business logic and helps FastAPI generate OpenAPI documentation.

### Why a service layer?
It separates HTTP concerns from domain logic, improves testability and allows the extraction implementation to change independently.

### What is CI?
An automated process triggered by a push or pull request that installs dependencies and runs validation such as tests and regression evaluation.

### What is CD?
Automation that publishes a validated version to an environment. It begins only after the required quality gates pass.

### What would you monitor?
Request volume, success/error rate, p50/p95 latency, timeouts, external dependency failures, retries, tokens, cost, schema validity, field accuracy, hallucination rate and human-review rate.

### How are secrets protected?
Environment variables or a managed secret store; never source code, logs or repository files.

### What does retry logic solve?
Transient errors such as timeouts, HTTP 429 and selected 5xx responses. Permanent client errors should not be retried blindly.

### How would you roll back?
Deploy the last known-good application version and restore the previous prompt/configuration version, then analyze the failed cases before trying again.

### What would you improve next?
Real Azure OpenAI integration, authentication, Application Insights instrumentation, persistent evaluation results and a larger representative golden dataset.
